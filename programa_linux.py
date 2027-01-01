"""
Zimu Stream: el programa de Linux.

Hace lo mismo que panel_control.py en Windows, con lo que comparten en servicios.py. La diferencia es la ventana: aca la pone un navegador
que ya este instalado, sin barras ni pestañas y con sus propios datos, aparte de los del usuario. La pagina y este programa se hablan por el
servidor (puente.py). Al cerrar la ventana queda andando de fondo para el celular y la tele, igual que en Windows.

    programa_linux.py [--minimized | --configuracion | --salir | --uninstall]
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import heapq
import itertools
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import actualizador  # noqa: E402
import instalado  # noqa: E402
import linux  # noqa: E402
import servicios  # noqa: E402
from servicios import ADDON_PORT, DATOS, UNINSTALL_TEXTS, kill_proc, probe_http_json, read_config, video_titles, write_config  # noqa: E402

BRIDGE = f"http://127.0.0.1:{ADDON_PORT}/api/web/local/programa"
VIDEO_TYPES = "*.mp4 *.m4v *.mov *.mkv *.webm *.avi *.ts *.m2ts *.wmv *.mpg *.mpeg *.flv"  # los mismos que VIDEOS, en propios.py
SIZE = (1180, 820)
SERVER_WAIT_S = 60  # la primera vez arma sus indices
WINDOW_TRY_S = 12  # lo que se espera a que la ventana muestre algo antes de darla por abierta
CLOSE_WAIT_S = 8  # lo que se le espera a una ventana para que se cierre sola

TEXTS = {
    "es": {"background": ("Zimu Stream sigue andando", "Así el celular y la tele pueden ver tus videos. Para cerrarlo del todo: Configuración > Esta PC."),
           "folder": "Elegir la carpeta de videos", "videos": "Elegir videos", "slow": "Zimu Stream no pudo arrancar",
           "slow_text": "Reiniciá la computadora y probá de nuevo. Si sigue igual, volvé a pasar el instalador: tus videos no se borran.",
           "terminal": "Zimu Stream está andando. Abrilo en {}"},
    "en": {"background": ("Zimu Stream is still running", "So your phone and TV can play your videos. To close it completely: Settings > This PC."),
           "folder": "Choose the videos folder", "videos": "Choose videos", "slow": "Zimu Stream could not start",
           "slow_text": "Restart the computer and try again. If it keeps happening, run the installer again: your videos will not be deleted.",
           "terminal": "Zimu Stream is running. Open it at {}"},
}


# ------------------------------------------------------------------ los turnos
class Turns:
    """Lleva los turnos, como la ventana en Windows: todo lo del programa pasa en un solo hilo, de a una cosa por vez."""

    def __init__(self) -> None:
        self._queue: list = []
        self._order = itertools.count()
        self._change = threading.Condition()
        self._end = False
        self.viewable = lambda: False

    def after(self, ms: int, fn, *args) -> None:
        with self._change:
            heapq.heappush(self._queue, (time.monotonic() + ms / 1000, next(self._order), fn, args))
            self._change.notify()

    def winfo_viewable(self) -> bool:
        return self.viewable()

    def finish(self) -> None:
        with self._change:
            self._end = True
            self._change.notify()

    def run(self) -> None:
        while True:
            with self._change:
                if self._end:
                    return
                wait = self._queue[0][0] - time.monotonic() if self._queue else 1.0
                if wait > 0:
                    self._change.wait(min(wait, 1.0))  # de a poco, para que tambien se atienda una señal del sistema
                    continue
                _when, _n, fn, args = heapq.heappop(self._queue)
            try:
                fn(*args)
            except Exception as exc:  # noqa: BLE001  (una cosa que salga mal no tiene que frenar las demas)
                print("programa:", repr(exc), file=sys.stderr, flush=True)


class Notices:
    """Los avisos del escritorio, con la forma que tiene el icono de al lado del reloj en Windows."""

    def show_balloon(self, title: str, text: str) -> None:
        threading.Thread(target=linux.notify, args=(title, text, str(HERE / "youtube" / "icono-192.png")), daemon=True).start()


# ------------------------------------------------------------------ uno solo abierto
class OnlyOne:
    """Que haya un solo Zimu Stream abierto. El que llega despues le pasa el recado al primero y se va. La direccion no es un archivo: es del
    sistema, y desaparece sola cuando el programa se cierra, aunque sea de golpe."""

    def __init__(self, place: Path = DATOS) -> None:
        self._address = f"\0zimu-stream-{os.getuid()}-{hashlib.sha256(str(place).encode()).hexdigest()[:12]}"
        self._ear: socket.socket | None = None

    def take(self) -> bool:
        ear = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            ear.bind(self._address)
        except OSError:
            ear.close()
            return False
        ear.listen(8)
        self._ear = ear
        return True

    def tell(self, order: str) -> bool:
        with contextlib.suppress(OSError), socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(3)
            s.connect(self._address)
            s.sendall(order.encode())
            return True
        return False

    def alive(self) -> bool:
        return self.tell("nada")

    def listen(self, attend) -> None:
        while True:
            try:
                who, _ = self._ear.accept()
            except OSError:  # se cerro
                return
            with contextlib.suppress(OSError), who:
                _pid, user, _group = struct.unpack("3i", who.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
                if user == os.getuid():
                    who.settimeout(3)
                    attend(who.recv(40).decode("utf-8", "replace"))

    def release(self) -> None:
        if self._ear:
            self._ear.close()


# ------------------------------------------------------------------ la ventana
CHROMES = ("google-chrome-stable", "google-chrome", "microsoft-edge-stable", "microsoft-edge", "brave-browser", "brave", "vivaldi-stable", "vivaldi",
           "chromium", "chromium-browser", "ungoogled-chromium", "thorium-browser")
FLATPAKS = {"com.google.Chrome": "chrome", "com.microsoft.Edge": "chrome", "com.brave.Browser": "chrome", "com.vivaldi.Vivaldi": "chrome",
            "org.chromium.Chromium": "chrome", "org.mozilla.firefox": "firefox"}
CHROME_OPTIONS = ("--no-first-run", "--no-default-browser-check", "--disable-background-mode", "--hide-crash-restore-bubble",
                  "--disable-features=Translate", "--password-store=basic")  # basic: no pide la clave del llavero para guardar nada
FIREFOX_PREFS = {
    "toolkit.legacyUserProfileCustomizations.stylesheets": True, "browser.tabs.inTitlebar": 0, "browser.shell.checkDefaultBrowser": False,
    "browser.startup.homepage_override.mstone": "ignore", "browser.aboutwelcome.enabled": False, "datareporting.policy.dataSubmissionEnabled": False,
    "browser.sessionstore.resume_from_crash": False, "browser.translations.automaticallyPopup": False, "browser.tabs.warnOnClose": False,
    "media.autoplay.default": 0, "sidebar.revamp": False,
    "toolkit.startup.max_resumed_crashes": -1,  # si la PC se apaga de golpe unas veces, preguntaba si abrirlo en modo seguro
}
FIREFOX_CSS = "/* la ventana de Zimu Stream: sin barras ni pestañas */\n#navigator-toolbox, #sidebar-main { visibility: collapse !important; }\n"


def snap_name(program: str) -> str:
    """Si ese programa es un snap, como se llama. Los snaps no pueden escribir en cualquier carpeta."""
    path = shutil.which(program) or ""
    real = os.path.realpath(path) if path else ""
    if "/snap/bin/" in path or os.path.basename(real) == "snap":
        return os.path.basename(path)
    with contextlib.suppress(OSError), open(real, "rb") as f:
        head = f.read(4096)
        if head.startswith(b"#!") and (found := re.search(rb"/snap/bin/([\w.-]+)", head)):  # asi es el de Ubuntu
            return found[1].decode()
    return ""


class Browser:
    """Un navegador que puede mostrar la ventana."""

    def __init__(self, kind: str, command: list[str], profile: Path) -> None:
        self.kind, self.command, self.profile = kind, command, profile

    def prepare(self) -> None:
        self.profile.mkdir(parents=True, exist_ok=True)
        if self.kind == "firefox":
            (self.profile / "chrome").mkdir(exist_ok=True)
            (self.profile / "chrome" / "userChrome.css").write_text(FIREFOX_CSS, encoding="utf-8")
            (self.profile / "user.js").write_text("".join(f"user_pref({json.dumps(k)}, {json.dumps(v)});\n" for k, v in FIREFOX_PREFS.items()), encoding="utf-8")

    def order(self, url: str) -> list[str]:
        if self.kind == "firefox":
            return [*self.command, "--profile", str(self.profile), "--class", linux.WM_CLASS, "--name", linux.WM_CLASS, "--new-window", url]
        return [*self.command, f"--app={url}", f"--user-data-dir={self.profile}", f"--class={linux.WM_CLASS}", f"--window-size={SIZE[0]},{SIZE[1]}",
                *CHROME_OPTIONS]


def browsers() -> list[Browser]:
    """Los que hay en esta computadora, del que mejor anda para esto al que menos."""
    found, seen = [], set()
    for name in (*CHROMES, "firefox", "firefox-esr", "librewolf"):
        path = shutil.which(name)
        if not path or os.path.realpath(path) in seen and not snap_name(name):
            continue
        seen.add(os.path.realpath(path))
        kind = "chrome" if name in CHROMES else "firefox"
        snap = snap_name(name)
        if snap in seen:
            continue
        seen.add(snap or path)
        home = Path.home() / "snap" / snap / "common" / linux.APP_ID if snap else DATOS / "ventana" / name
        found.append(Browser(kind, [path], home))
    if shutil.which("flatpak"):
        there = linux.run("flatpak", "list", "--app", "--columns=application", timeout=10).split()
        found += [Browser(kind, ["flatpak", "run", app], Path.home() / ".var" / "app" / app / "data" / linux.APP_ID) for app, kind in FLATPAKS.items() if app in there]
    return sorted(found, key=lambda b: b.kind != "chrome")


def close_windows() -> None:
    """Cierra nuestras ventanas, tambien la que recien esta abriendo y la que haya quedado de un Zimu Stream que se corto de golpe. Se reconocen
    por la carpeta de sus datos: el navegador del usuario no se toca."""
    home = re.escape(str(Path.home()))
    ours = rf"(--user-data-dir=|--profile )({re.escape(str(DATOS / 'ventana'))}/|{home}/(snap/[^/]+/common|\.var/app/[^/]+/data)/{re.escape(linux.APP_ID)})"
    asked = set()

    def closed() -> bool:
        # Un Flatpak corre envuelto en otros programas que no escuchan el pedido: se le hace al navegador, que puede tardar en aparecer
        everything = linux.programs(ours)
        windows, parents = everything - linux.programs(r"^\S*(bwrap|flatpak) "), actualizador._parents()
        for pid in windows - asked:
            if parents.get(pid) not in windows:  # los demas son partes de ese
                asked.add(pid)
                with contextlib.suppress(OSError):
                    os.kill(pid, signal.SIGTERM)  # le da tiempo a guardar lo suyo
        return not everything

    if not linux.wait_until(closed, CLOSE_WAIT_S):
        for pid in linux.programs(ours):
            with contextlib.suppress(OSError):
                os.kill(pid, signal.SIGKILL)


# ------------------------------------------------------------------ el programa
class LinuxProgram(servicios.Programa):
    def __init__(self, order: str = "abrir", start_services: bool = True) -> None:
        self.root = Turns()
        self.root.viewable = self._visible
        self.tray, self.tray_ready = Notices(), True
        self.window: subprocess.Popen | None = None
        self.window_kind = ""  # "propia", "navegador" o nada, si nunca se abrio
        self.page_alive = False
        self._told = ""
        self._page_ready = False
        self._choices: list[Browser] | None = None
        self._opening = False
        conf = self._prepare()
        self._hint_shown = bool(conf.get("aviso_de_fondo"))
        if start_services:
            self._ensure_services_running()
            self._start_tunnel()
        threading.Thread(target=self._listen, daemon=True).start()
        self._attend_order(order)
        self._poll_status()
        self._check_tunnel()
        if start_services and actualizador.enabled(HERE, conf):
            self._check_updates()

    @property
    def text(self) -> dict:
        return TEXTS[instalado.language()]

    # ---------------------------------------------------------------- la ventana
    def _visible(self) -> bool:
        return bool(self.window and self.window.poll() is None) or self.page_alive

    def _attend_order(self, order: str) -> None:
        """Lo que pide otro Zimu Stream que se quiso abrir, o el menu de aplicaciones."""
        if order == "salir":
            self._quit_app()
        elif order in ("abrir", "configuracion"):
            self._open(order == "configuracion")

    def _open(self, settings: bool = False) -> None:
        if settings and self._visible() and self._page_ready:
            self._show_settings()
            return
        if self._opening:
            return
        if not linux.has_screen():
            print(self.text["terminal"].format(self._web_url()), flush=True)
            return
        self._opening = True
        if not servicios.is_port_open(ADDON_PORT):
            self._start_addon_if_needed()
        threading.Thread(target=self._open_when_ready, args=(settings,), daemon=True).start()

    def _open_when_ready(self, settings: bool) -> None:
        try:
            if linux.wait_until(lambda: self._quitting or probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado"), SERVER_WAIT_S):
                if not self._quitting:
                    self._show(self._web_url())
                    if settings and linux.wait_until(lambda: self._page_ready or self._quitting, WINDOW_TRY_S):
                        self._show_settings()
            else:
                linux.tell(self.text["slow"], self.text["slow_text"])
        finally:
            self._opening = False

    def _show_settings(self) -> None:
        self._tell(mensaje={"llama": "zimuConfig", "con": "pc"})

    def _show(self, url: str) -> None:
        """Prueba con cada navegador hasta que uno muestre la pagina."""
        if self._choices is None:
            self._choices = browsers()
        while self._choices and not self._quitting:
            browser, self._page_ready = self._choices[0], False
            try:
                browser.prepare()
                proc = subprocess.Popen(browser.order(url + "?ventana=1"), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                        start_new_session=True, env=linux.outside())
            except OSError:
                self._choices.pop(0)
                continue
            if self.window and self.window.poll() is None:  # ya habia una abierta: esta orden le pide otra a ella y se va
                return
            self.window = proc
            linux.wait_until(lambda: self._page_ready or proc.poll() is not None, WINDOW_TRY_S)
            if self._page_ready or proc.poll() in (None, 0):
                self.window_kind = "propia"
                self.root.after(0, self._refresh)
                threading.Thread(target=self._wait_closed, args=(proc,), daemon=True).start()
                return
            self._choices.pop(0)  # no pudo abrir: el siguiente
        if not self._quitting:  # ninguno puede: en el navegador de siempre, con sus barras
            self.window, self.window_kind = None, "navegador"
            linux.open_outside(url)

    def _wait_closed(self, proc: subprocess.Popen) -> None:
        proc.wait()
        self.root.after(0, self._window_closed, proc)

    def _window_closed(self, proc: subprocess.Popen) -> None:
        if self.window is not proc or self._quitting:
            return
        self.window, self.web_playing, self.page_alive = None, False, False
        if proc.returncode and not self._page_ready:  # no era que tardaba: se corto sin mostrar nada. Que pruebe el siguiente
            self._choices.pop(0)
            self._open()
            return
        if not self._hint_shown:
            self._hint_shown = True
            write_config({**read_config(), "aviso_de_fondo": True})
            self.tray.show_balloon(*self.text["background"])

    # ---------------------------------------------------------------- hablar con la pagina
    def _tell(self, **what) -> bool:
        try:
            req = urllib.request.Request(BRIDGE + "/estado", data=json.dumps(what).encode(), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=3) as r:
                return r.status == 200
        except (OSError, ValueError):
            return False

    def _refresh(self) -> None:
        if self._quitting:
            return
        state = {**self._state(), "sistema": "linux", "ventana": self.window_kind}
        text = json.dumps(state, sort_keys=True)
        if text != self._told and self._tell(estado=state):
            self._told = text

    def _listen(self) -> None:
        """Espera lo que pida la pagina."""
        while not self._quitting:
            try:
                with urllib.request.urlopen(BRIDGE + "/pedidos", timeout=40) as r:
                    data = json.loads(r.read().decode("utf-8"))
            except (OSError, ValueError):  # el servidor esta arrancando
                self.page_alive = False
                time.sleep(0.5)
                continue
            self.page_alive = bool(data.get("pagina"))
            if not data.get("conozco"):  # arranco de nuevo: no sabe nada
                self._told = ""
                self.root.after(0, self._refresh)
            for ask in data.get("pedidos") or []:
                self.root.after(0, self._attend, str(ask.get("pedir")), ask.get("valor"))

    def _attend(self, what: str, value) -> None:
        if what in ("reproduce", "pausa"):
            self.web_playing = what == "reproduce"
        elif act := self._actions(value).get(what):
            act()
            self._refresh()

    def _actions(self, value) -> dict:
        return {
            "lista": self._ready,
            "tema": lambda: None,  # el borde de la ventana lo pinta el navegador, con el color que le dice la pagina
            "estado": lambda: setattr(self, "_told", ""),
            "celular": self._toggle_tunnel,
            "copiar_enlace": lambda: self._tell(mensaje={"llama": "copiar", "con": self.phone_link}),
            "cambiar_codigo": self._renew_code,
            "abrir_carpeta": self._open_folder,
            "cambiar_carpeta": self._choose_folder,
            "elegir_videos": self._choose_videos,
            "descargador": self._toggle_downloader,
            "navegador": lambda: self._save_cookie_mode(value),
            "despierta": lambda: self._set_keep_awake(bool(value)),
            "inicio": lambda: self._set_autostart(bool(value)),
            "avisa": lambda: self._set_use(bool(value)),
            "uso": self._someone,
            "actualizar": self._install_update,
            "abrir": lambda: self._open_link(str(value)),
            "salir": self._quit_app,
        }

    def _ready(self) -> None:
        self._page_ready, self._told = True, ""

    def _open_link(self, url: str) -> None:
        """Las paginas de afuera van al navegador de siempre, donde el usuario tiene sus cuentas."""
        if urllib.parse.urlsplit(url).scheme in ("http", "https"):
            linux.open_outside(url)

    def _open_folder(self) -> None:
        os.makedirs(self.folder, exist_ok=True)
        linux.open_outside(self.folder)

    def _choose_folder(self) -> None:
        def ask() -> None:
            if chosen := linux.choose_folder(self.text["folder"], self.folder):
                self.root.after(0, self._folder_chosen, chosen)

        threading.Thread(target=ask, daemon=True).start()

    def _folder_chosen(self, chosen: str) -> None:
        write_config({**read_config(), "carpeta_videos": os.path.normpath(chosen)})
        self._refresh()

    def _choose_videos(self) -> None:
        def ask() -> None:
            if chosen := linux.choose_videos(self.text["videos"], str(instalado.videos_home()), VIDEO_TYPES):
                self._tell(mensaje={"llama": "zimuArchivos", "con": [os.path.normpath(f) for f in chosen]})

        threading.Thread(target=ask, daemon=True).start()

    def _update_tray_tooltip(self) -> None:
        pass  # no hay icono al lado del reloj

    def _warn(self, title: str, text: str) -> None:
        threading.Thread(target=linux.tell, args=(title, text), daemon=True).start()

    # ---------------------------------------------------------------- cerrar
    def _quit_app(self) -> None:
        if self._quitting:
            return
        self._quitting = True
        self._tell(me_voy=True)
        self.keep_awake.release()
        close_windows()
        for proc in (self.tunnel_proc, self.dl_proc, self.addon_proc):
            kill_proc(proc)
        self.root.finish()


# ------------------------------------------------------------------ desinstalar
def uninstall(sure: bool = False) -> bool:
    if not instalado.is_installed(HERE):
        return False
    title, question, done = UNINSTALL_TEXTS[instalado.language()]
    answer = sure or linux.ask(title, question)
    if answer is None and sys.stdin and sys.stdin.isatty():
        answer = input(f"{question}\n[s/N] ").strip().lower() in ("s", "si", "sí", "y", "yes")
    if not answer:
        return False
    other = OnlyOne()
    if other.tell("salir"):
        linux.wait_until(lambda: not other.alive(), 10)
    close_windows()
    actualizador.close_programs(HERE)
    folder = servicios.default_videos_folder()
    instalado.forget(HERE, video_titles(), Path(folder))
    for profile in {b.profile for b in browsers()} - {HERE}:
        if profile.name == linux.APP_ID:  # las de los snaps y los flatpaks estan fuera de nuestra carpeta
            shutil.rmtree(profile, ignore_errors=True)
    os.chdir("/")
    shutil.rmtree(HERE, ignore_errors=True)
    print(done.format(folder), flush=True)
    linux.tell(title, done.format(folder))
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=linux.APP_ID)
    parser.add_argument("--minimized", action="store_true", help="arranca sin abrir la ventana")
    parser.add_argument("--configuracion", action="store_true", help="abre la configuracion")
    parser.add_argument("--salir", action="store_true", help="cierra Zimu Stream por completo")
    parser.add_argument("--uninstall", action="store_true", help="desinstala Zimu Stream; los videos quedan")
    parser.add_argument("--si", action="store_true", help=argparse.SUPPRESS)  # con --uninstall: ya contesto que si
    args = parser.parse_args(argv)
    if args.uninstall:
        return 0 if uninstall(args.si) else 1
    order = "salir" if args.salir else "configuracion" if args.configuracion else "nada" if args.minimized else "abrir"
    only = OnlyOne()
    if not only.take():
        only.tell(order)
        return 0
    if args.salir:
        close_windows()
        return 0
    linux.use_our_tools(HERE)
    program = LinuxProgram(order)
    threading.Thread(target=only.listen, args=(lambda said: program.root.after(0, program._attend_order, said),), daemon=True).start()
    for sign in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):  # al cerrar la sesion
        signal.signal(sign, lambda *_: program.root.after(0, program._quit_app))
    program.root.run()
    only.release()
    return 0


if __name__ == "__main__":
    sys.exit(main())
