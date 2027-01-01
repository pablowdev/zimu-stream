"""
Lo que Zimu Stream tiene andando en la computadora: el servidor, las descargas, la conexion del celular y las versiones nuevas.

No dibuja nada. La ventana de Windows (panel_control.py) y el programa de Linux (programa_linux.py) heredan de `Programa` y le ponen lo
suyo: `root` (quien lleva los turnos: `after`), `tray` (el que muestra los avisos), `_refresh`, `_quit_app` y `_warn`.
"""
from __future__ import annotations

import contextlib
import functools
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import actualizador  # noqa: E402
import instalado  # noqa: E402
import qr_simple  # noqa: E402
import uso  # noqa: E402
import web_app  # noqa: E402

if os.name == "nt":
    import tray_helper as sistema  # noqa: E402
else:
    import linux as sistema  # noqa: E402

DATOS = Path(os.environ.get("ZIMU_DATOS") or str(HERE))
ADDON_PORT = int(os.environ.get("PORT", "7010"))
DL_PORT = int(os.environ.get("ZIMU_DL_PORT", "8766"))
COOKIE_LABELS = [
    "Firefox (sesión del navegador)",
    "Chrome (sesión del navegador)",
    "Edge (sesión del navegador)",
    "Brave (sesión del navegador)",
    "Ninguna (por defecto)",
]
TRYCF_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I)
TUNNEL_CONTROL_RE = re.compile(r"metrics server on (127\.0\.0\.1:\d+)", re.I)
TUNNEL_CHECK_S = 30
TUNNEL_DEAD_CHECKS = 4  # revisiones seguidas sin conexion, con internet andando, para darlo por perdido
TUNNEL_RETRY_S = (10, 30, 60, 300)
UPDATE_FIRST_S = 60  # la primera busqueda de versiones nuevas espera a que termine de arrancar todo
UPDATE_EVERY_S = 15 * 60
UPDATE_RETRY_S = 5 * 60  # si no se pudo buscar: sin internet, por ejemplo
UPDATE_IDLE_S = 5 * 60  # con la ventana abierta, cuanto tiene que llevar la PC sin tocar para actualizar
USE_CHECK_S = 60  # cada cuanto se mira si hay alguien viendo algo desde el celular, la tele o Stremio, mientras falte avisarlo (uso.py)
ADDON_RETRY_MAX_S = 1800
FIXED_MAX_FAILURES = 3  # avisos fallidos a la direccion fija antes de ofrecer la del tunel, que cambia


UNINSTALL_TEXTS = {
    "es": ("Desinstalar Zimu Stream", "¿Querés desinstalar Zimu Stream de esta PC?\n\nTus videos no se borran.",
           "Zimu Stream ya no está en esta PC.\n\nTus videos siguen en:\n{}"),
    "en": ("Uninstall Zimu Stream", "Do you want to uninstall Zimu Stream from this PC?\n\nYour videos will not be deleted.",
           "Zimu Stream has been uninstalled.\n\nYour videos are still in:\n{}"),
}


def read_config() -> dict:
    p = DATOS / "config.json"
    if not p.is_file():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_config(conf: dict) -> None:
    DATOS.mkdir(parents=True, exist_ok=True)
    p = DATOS / "config.json"
    tmp = DATOS / "config.json.tmp"
    tmp.write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def default_videos_folder() -> str:
    return read_config().get("carpeta_videos") or str(instalado.videos_folder())


def video_titles() -> dict[str, str]:
    """El titulo de cada video, para que al desinstalar los de adentro del programa queden con su nombre."""
    try:
        return {k: v.get("titulo") for k, v in json.loads((DATOS / "youtube" / "videos.json").read_text(encoding="utf-8")).items()}
    except (OSError, ValueError, AttributeError):
        return {}


def probe_http_json(url: str, timeout: float = 0.6) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            if r.status == 200:
                return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        pass
    return None


def stremio_link(fixed_url: str, tunnel_url: str | None, key: str) -> tuple[str, str]:
    """(enlace para instalar en Stremio, tipo de direccion). La fija sirve siempre; la del tunel cambia en cada arranque."""
    base, kind = (fixed_url, "fija") if fixed_url else (tunnel_url, "temporal")
    manifest = f"{base}/t/{key}/stremio/manifest.json" if base and key else f"http://127.0.0.1:{ADDON_PORT}/stremio/manifest.json"
    return "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(manifest, safe=""), kind if base and key else "esta_pc"


def is_port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            return True
    except OSError:
        return False


def find_cloudflared() -> str | None:
    exe = "cloudflared.exe" if os.name == "nt" else "cloudflared"
    for folder in (HERE, DATOS, instalado.programs_folder() / instalado.ID):
        local_cand = folder / "herramientas" / exe
        if local_cand.is_file():
            return str(local_cand)
    found = shutil.which("cloudflared")
    if found or os.name != "nt":
        return found
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        winget_links = Path(local_app) / "Microsoft" / "WinGet" / "Links" / "cloudflared.exe"
        if winget_links.is_file():
            return str(winget_links)
        winget_pkgs = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if winget_pkgs.is_dir():
            for match in winget_pkgs.glob("*cloudflared*"):
                for exe in match.rglob("cloudflared.exe"):
                    return str(exe)
    pf = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "cloudflared" / "cloudflared.exe"
    if pf.is_file():
        return str(pf)
    return None


def tunnel_connected(control: str) -> bool:
    """cloudflared cuenta en esta PC cuantas conexiones tiene: /ready contesta 503 cuando no le queda ninguna."""
    try:
        with urllib.request.urlopen(f"http://{control}/ready", timeout=3):
            return True
    except urllib.error.HTTPError as exc:
        return exc.code != 503
    except OSError:
        return True  # no se pudo preguntar: no es motivo para cortarlo


def announce_tunnel(fixed_url: str, key: str, tunnel_url: str, version: str = "") -> bool:
    """Le avisa a la direccion fija (nube/worker.js) por donde se entra ahora a esta PC."""
    req = urllib.request.Request(
        f"{fixed_url}/aca-estoy",
        data=json.dumps({"tunel": tunnel_url}).encode("utf-8"),
        # Cloudflare rechaza al cliente de Python si se presenta con su nombre
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": f"ZimuStream/{version}" if version else "ZimuStream"},
        method="PUT",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def internet_ok() -> bool:
    try:
        with socket.create_connection(("1.1.1.1", 443), timeout=3):
            return True
    except OSError:
        return False


def run_server_task(name: str) -> bool:
    """Le pide a Windows que arranque la tarea que mantiene andando el servidor. Si ya estaba corriendo, no pasa nada."""
    try:
        res = subprocess.run(
            ["schtasks", "/run", "/tn", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            timeout=10,
        )
        return res.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def find_python() -> str:
    """El Python de Zimu Stream, que trae todo lo que hace falta."""
    venv_py = actualizador.python_of(HERE)
    return str(venv_py) if venv_py.is_file() else sys.executable


def kill_proc(proc: subprocess.Popen | None) -> None:
    if not proc or proc.poll() is not None:
        return
    try:
        actualizador.close_tree(proc.pid)
    except Exception:
        try:
            proc.terminate()
        except Exception:
            pass


qr_matrix = functools.lru_cache(maxsize=4)(qr_simple.make_qr_matrix)  # se vuelve a dibujar cada vez que cambia el tamaño


def qr_rows(url: str) -> list[str] | None:
    """El codigo QR para que lo dibuje la pagina: un renglon de unos y ceros por fila."""
    return ["".join("01"[bool(dark)] for dark in row) for row in qr_matrix(url)] if url else None


class Programa:
    """El programa de esta computadora, sin su ventana."""
    renamed = ""  # el nombre que tenia hasta ahora, si recien toma el nuevo
    web_playing = False  # si hay un video reproduciendose en la pagina
    updating = False

    def _prepare(self) -> dict:
        """Como empieza todo, antes de abrir nada. Devuelve la configuracion."""
        self.addon_proc: subprocess.Popen | None = None
        self.dl_proc: subprocess.Popen | None = None
        self.tunnel_proc: subprocess.Popen | None = None
        self.tunnel_url: str | None = None
        self.tunnel_preparing: bool = False
        self.tunnel_wanted: bool = False  # False: sin activar, o la pausaron a mano
        self.tunnel_control: str = ""
        self._tunnel_failures: int = 0
        self._tunnel_dead_checks: int = 0
        self._quitting: bool = False
        self.phone_link: str = ""

        conf = read_config()
        self.app_version: str = actualizador.installed_version(HERE)
        who = {"que": "windows" if os.name == "nt" else "linux", "version": self.app_version, "idioma": instalado.system_language()}
        self.use = uso.Use(DATOS / "uso.json", uso.address(conf, HERE), who, new=not (DATOS / "config.json").is_file())
        self.use.on = conf.get("avisar_uso") is not False
        self._use_next: float = 0.0
        self.update_work: Path = DATOS / "actualizacion"
        self.update_version: str | None = None  # bajada, comprobada y lista para instalar
        self._update_busy: bool = False
        self._update_next: float = time.monotonic() + UPDATE_FIRST_S
        self._start_reported: bool = False
        with contextlib.suppress(OSError):
            self.renamed = instalado.catch_up(HERE, self.app_version)
        self.fixed_url: str = str(conf.get("direccion_fija") or "").rstrip("/")
        self.fixed_key: str = str(conf.get("clave_direccion_fija") or "")
        # Sin una propia, el addon de Stremio usa la de todos (nube/todos). Se anota recien cuando anda: hasta entonces se ofrece la del tunel
        self.addon_url: str = str(conf.get("direccion_addon") or "")
        self.fixed_target: str | None = None  # el tunel al que lleva ahora la direccion fija
        self._fixed_failures: int = 0
        self._fixed_next: float = 0.0
        self.keep_awake = sistema.KeepAwakeController()
        self.keep_awake.set_enabled(bool(conf.get("mantener_despierta", False)))
        self.cookie_mode: str = self._load_cookie_mode()
        return conf

    def _idle_seconds(self) -> float:
        """Cuanto hace que nadie toca la computadora."""
        return sistema.idle_seconds()

    @property
    def folder(self) -> str:
        return default_videos_folder()

    def _ensure_services_running(self) -> None:
        """Arranca Zimu Stream y el descargador HD automáticamente si todavía no están andando."""
        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed()
        if not is_port_open(DL_PORT):
            self._start_downloader()

    def _start_downloader(self) -> None:
        script = HERE / "descargador" / "servidor_movil.py"
        if not script.is_file() or (self.dl_proc and self.dl_proc.poll() is None):
            return
        env = {**os.environ, "ZIMU_DL_HOST": "127.0.0.1", "ZIMU_DL_PORT": str(DL_PORT), "ZIMU_DATOS": str(DATOS)}
        try:
            self.dl_proc = subprocess.Popen(
                [find_python(), str(script)],
                cwd=str(script.parent),
                env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except OSError:
            pass

    def _start_addon_if_needed(self) -> None:
        if is_port_open(ADDON_PORT) or (self.addon_proc and self.addon_proc.poll() is None):  # o esta arrancando
            return
        # Si a Zimu Stream lo mantiene andando una tarea de Windows, se le pide a ella. Abrir otra copia desde aca al prender
        # la PC, antes que la tarea, dejaba atendiendo a un servidor con otra clave y sin los videos.
        task = str(read_config().get("tarea_servidor") or "").strip()
        if task and run_server_task(task):
            return
        with open(os.devnull if os.name == "nt" else DATOS / "addon.log", "ab") as log:  # en Windows, como siempre: solo si lo abre la tarea
            self.addon_proc = subprocess.Popen(
                [find_python(), str(HERE / "server.py")],
                cwd=str(HERE),
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                **({} if os.name == "nt" else {"stdin": subprocess.DEVNULL, "stdout": log, "stderr": log}),
            )

    def _toggle_downloader(self) -> None:
        if self.dl_proc and self.dl_proc.poll() is None:
            kill_proc(self.dl_proc)
            self.dl_proc = None
        elif not is_port_open(DL_PORT):
            self._start_downloader()

    def _load_cookie_mode(self) -> str:
        saved = (read_config().get("descargador") or {}).get("cookie_mode")
        return saved if saved in COOKIE_LABELS else COOKIE_LABELS[0]

    def _save_cookie_mode(self, mode: str) -> None:
        if mode not in COOKIE_LABELS:
            return
        self.cookie_mode = mode
        conf = read_config()
        conf["descargador"] = {**(conf.get("descargador") or {}), "cookie_mode": mode}
        write_config(conf)

    def _set_keep_awake(self, want: bool) -> None:
        self.keep_awake.set_enabled(want)
        write_config({**read_config(), "mantener_despierta": want})
        self._update_tray_tooltip()

    def _set_autostart(self, want: bool) -> None:
        try:
            sistema.set_autostart_enabled(want, sistema.build_autostart_command(HERE / actualizador.PROGRAM, find_python()))
            write_config({**read_config(), "inicio_automatico": want})
        except OSError as exc:
            self._warn(instalado.NAME, f"No pude cambiar si se abre al prender la PC.\n\n{exc}")

    def _set_use(self, want: bool) -> None:
        self.use.on = want
        write_config({**read_config(), "avisar_uso": want})

    def _web_url(self) -> str:
        return f"http://127.0.0.1:{ADDON_PORT}/app/"

    def _keys(self) -> dict:
        """{"token": la del celular, "tele": la de Stremio, "addon": su direccion fija}, del servidor que esta atendiendo."""
        data = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/api/web/local/pairing-token", timeout=1.2)
        if data and data.get("token"):
            return data
        try:
            seg = web_app.ensure_auto_pairing_security(str(DATOS), active=True)
            return {"token": web_app.ensure_stremio_token(str(DATOS)), "tele": seg["clave_tele"], "addon": web_app.ensure_addon_address(str(DATOS))}
        except (OSError, ValueError):  # config.json ilegible: no pisarla ni frenar el panel
            return {}

    def _renew_code(self) -> None:
        """Genera otro codigo QR: con el anterior ya no se puede entrar desde afuera."""
        try:
            if is_port_open(ADDON_PORT):
                req = urllib.request.Request(
                    f"http://127.0.0.1:{ADDON_PORT}/api/web/local/renew-key",
                    data=b"{}", headers={"Content-Type": "application/json"}, method="POST",
                )
                with urllib.request.urlopen(req, timeout=5) as r:
                    r.read()
            else:  # Zimu Stream apagado: se cambia directo en su configuracion
                web_app.renew_access_keys(str(DATOS))
        except (OSError, ValueError) as exc:
            self._warn("Cambiar el código", f"No pude cambiarlo. Sigue sirviendo el anterior.\n\n{exc}")
            return
        self._refresh()

    def _start_tunnel(self) -> None:
        cf = find_cloudflared()
        if not cf or (self.tunnel_proc and self.tunnel_proc.poll() is None):
            return
        self._start_addon_if_needed()
        self._keys()  # desde ahora, de afuera se entra solo con la clave del QR

        self.tunnel_wanted = True
        self.tunnel_preparing = True
        self.tunnel_url = None
        self.tunnel_control = ""
        self._tunnel_dead_checks = 0
        cmd = [cf, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{ADDON_PORT}"]
        self.tunnel_proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        threading.Thread(target=self._watch_tunnel_output, args=(self.tunnel_proc,), daemon=True).start()

    def _toggle_tunnel(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is None:
            self.tunnel_wanted = False
            kill_proc(self.tunnel_proc)
            self.tunnel_proc = None
            self.tunnel_url = None
            self.tunnel_preparing = False
        else:
            self._start_tunnel()

    def _wait_dns_ready(self, url: str, proc: subprocess.Popen, max_s: float = 14.0) -> None:
        """Espera unos segundos a que el subdominio del tunel propague en DNS antes de mostrar el QR como listo."""
        host = urllib.parse.urlsplit(url).hostname or ""
        if not host:
            return
        deadline = time.monotonic() + max_s
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                req = urllib.request.Request(
                    f"https://1.1.1.1/dns-query?name={urllib.parse.quote(host)}&type=A",
                    headers={"Accept": "application/dns-json"},
                )
                with urllib.request.urlopen(req, timeout=3) as r:
                    data = json.loads(r.read().decode("utf-8", "replace"))
                    if any(a.get("type") == 1 for a in (data.get("Answer") or [])):
                        time.sleep(1.5)
                        return
            except Exception:
                pass
            time.sleep(1.0)

    def _watch_tunnel_output(self, proc: subprocess.Popen) -> None:
        assert proc.stdout is not None
        found_url = None
        for line in proc.stdout:
            control = TUNNEL_CONTROL_RE.search(line)
            if control and self.tunnel_proc is proc:
                self.tunnel_control = control.group(1)
            m = TRYCF_RE.search(line)
            if m and not found_url:
                found_url = m.group(0).rstrip("/")
                threading.Thread(
                    target=self._publish_tunnel_when_ready,
                    args=(found_url, proc),
                    daemon=True,
                ).start()
        proc.wait()  # la salida se cierra un instante antes que el programa
        self.root.after(0, self._on_tunnel_exit)

    def _publish_tunnel_when_ready(self, url: str, proc: subprocess.Popen) -> None:
        self._wait_dns_ready(url, proc)
        if proc.poll() is None and self.tunnel_proc is proc:
            self.tunnel_url = url
            self.tunnel_preparing = False
            self._tunnel_failures = 0
            self._announce_fixed(url)
            self.root.after(0, self._refresh)

    def _announce_fixed(self, url: str) -> None:
        """Hace que la direccion fija lleve a este tunel. Si el aviso no llega, _check_tunnel lo repite. La de todos es un servicio
        compartido: se le insiste cada vez menos."""
        if self.fixed_target == url or time.monotonic() < self._fixed_next:
            return
        addon = {} if self.fixed_url else self._keys().get("addon") or {}
        base, key = (self.fixed_url, self.fixed_key) if self.fixed_url else (addon.get("direccion"), addon.get("secreto"))
        if not (base and key):
            return
        if announce_tunnel(base, key, url, self.app_version):
            self.fixed_target, self._fixed_failures, self._fixed_next = url, 0, 0.0
            if addon and self.addon_url != base:
                self.addon_url = base
                with contextlib.suppress(OSError, ValueError):
                    web_app.save_settings(str(DATOS), {"direccion_addon": base})
        else:
            self._fixed_failures += 1
            if addon:
                self._fixed_next = time.monotonic() + min(ADDON_RETRY_MAX_S, TUNNEL_CHECK_S * 2 ** self._fixed_failures)

    def _on_tunnel_exit(self) -> None:
        if self.tunnel_proc and self.tunnel_proc.poll() is not None:
            self.tunnel_proc = None
            self.tunnel_url = None
            self.tunnel_preparing = False
            if self.tunnel_wanted and not self._quitting:  # al prender la PC puede no haber internet todavia
                wait_s = TUNNEL_RETRY_S[min(self._tunnel_failures, len(TUNNEL_RETRY_S) - 1)]
                self._tunnel_failures += 1
                self.root.after(wait_s * 1000, self._retry_tunnel)
            self._refresh()

    def _retry_tunnel(self) -> None:
        if self.tunnel_wanted and not self._quitting and self.tunnel_proc is None:
            self._start_tunnel()

    def _check_tunnel(self) -> None:
        """Si la PC duerme varias horas, cloudflared queda abierto pero esa direccion ya no existe: hay que abrir otra."""
        if self._quitting:
            return
        proc = self.tunnel_proc
        if proc and proc.poll() is not None:
            self._on_tunnel_exit()
        elif proc and self.tunnel_url and self.tunnel_control:
            threading.Thread(target=self._check_tunnel_alive, args=(proc, self.tunnel_control), daemon=True).start()
        self.root.after(TUNNEL_CHECK_S * 1000, self._check_tunnel)

    def _check_tunnel_alive(self, proc: subprocess.Popen, control: str) -> None:
        if tunnel_connected(control) or not internet_ok():  # sin internet se espera: al volver puede seguir la misma direccion
            self._tunnel_dead_checks = 0
            if self.tunnel_url and self.tunnel_proc is proc:
                self._announce_fixed(self.tunnel_url)
            return
        self._tunnel_dead_checks += 1
        if self._tunnel_dead_checks >= TUNNEL_DEAD_CHECKS:
            self.root.after(0, self._reopen_tunnel, proc)

    def _reopen_tunnel(self, proc: subprocess.Popen) -> None:
        if self._quitting or not self.tunnel_wanted or self.tunnel_proc is not proc:
            return
        kill_proc(proc)
        self.tunnel_proc = None
        self._start_tunnel()

    def _phone(self) -> tuple[str, str]:
        """(direccion por la que entra el celular, como esta la conexion)"""
        if self.tunnel_url:
            if self.fixed_url and self.fixed_target == self.tunnel_url:
                return self.fixed_url, "listo"
            if not self.fixed_url or self._fixed_failures >= FIXED_MAX_FAILURES:
                return self.tunnel_url, "temporal"
        if self.tunnel_url or self.tunnel_preparing:
            return "", "preparando"
        if self.tunnel_wanted:
            return "", "reintentando"
        return "", "pausado" if find_cloudflared() else "falta"

    def _state(self) -> dict:
        """Lo que muestra la configuracion."""
        base, phone = self._phone()
        keys = self._keys() if base else {}
        self.phone_link = f"{base}/pair?k={urllib.parse.quote(keys['token'], safe='')}" if keys.get("token") else ""
        link, kind = stremio_link(self.fixed_url or self.addon_url, self.tunnel_url, keys.get("tele") or "")
        mine = bool(self.dl_proc and self.dl_proc.poll() is None)
        return {
            "version": self.app_version,
            "nueva": self.update_version,
            "actualizando": self.updating,
            "celular": {"estado": phone, "qr": qr_rows(self.phone_link)},
            "stremio": {"enlace": link, "tipo": kind, "qr": qr_rows(link)},
            "descargador": "propio" if mine else "otro" if is_port_open(DL_PORT) else "apagado",
            "carpeta": self.folder,
            "despierta": self.keep_awake.active,
            "inicio": sistema.is_autostart_enabled(),
            "avisa": self.use.on and bool(self.use.to),
            "se_cuenta": bool(self.use.to),
            "navegador": self.cookie_mode,
            "navegadores": COOKIE_LABELS,
        }

    def _poll_status(self) -> None:
        if not self._start_reported and probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado"):
            self._report_started()
        if self.keep_awake.active:
            self.keep_awake.apply()
        self._refresh()
        self._report_use()
        if not self._quitting:
            self.root.after(2000, self._poll_status)

    def _someone(self) -> None:
        """La pagina cuenta que la abrieron o que tocaron algo. Si la PC esta sola, se abrio por su cuenta."""
        if self._idle_seconds() < UPDATE_IDLE_S:
            self.use.used()

    def _report_use(self) -> None:
        """Mirar algo en el celular, en la tele o en Stremio tambien es usarla, aunque en la PC no la haya abierto nadie."""
        if not self.use.due():
            return
        if time.monotonic() >= self._use_next:
            self._use_next = time.monotonic() + USE_CHECK_S
            if (probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado") or {}).get("usando"):
                self.use.used()
        self.use.report()

    def _check_updates(self) -> None:
        """Cada medio minuto: busca una version nueva si ya toca y, si hay una lista, la instala cuando nadie lo esta usando."""
        if self._quitting:
            return
        if not self._update_busy:
            home = None if self.update_version else actualizador.new_home(HERE, self.update_work)
            if (self.update_version or home) and self._is_quiet():
                self._install_update(home)
            elif time.monotonic() >= self._update_next:
                self._update_busy = True
                threading.Thread(target=self._look_for_update, daemon=True).start()
        self.root.after(30_000, self._check_updates)

    def _look_for_update(self) -> None:
        version, wait = self.update_version, UPDATE_EVERY_S
        try:
            version = actualizador.prepare_update(HERE, self.update_work)
        except Exception as exc:  # noqa: BLE001  (sin internet o con GitHub caido se prueba mas tarde)
            wait = UPDATE_RETRY_S
            if isinstance(exc, (ValueError, KeyError)):  # esto no es la conexion: lo publicado esta mal
                actualizador.note(self.update_work, f"no la instalo: {exc}")
        self.root.after(0, self._update_checked, version, wait)

    def _update_checked(self, version: str | None, wait: float) -> None:
        self._update_busy = False
        self._update_next = time.monotonic() + wait
        self.update_version = version
        self.updating = False
        self._refresh()

    def _is_quiet(self) -> bool:
        """Nadie lo esta usando: ningun video abierto ni en camino, y la ventana escondida o la PC sin tocar hace un rato."""
        server = probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado") or {}
        downloads = probe_http_json(f"http://127.0.0.1:{DL_PORT}/api/status") or {}
        if any(server.get(k) for k in ("viendo", "procesando", "en_cola")) or downloads.get("current") or downloads.get("queue"):
            return False
        if self.web_playing:
            return False
        return not self.root.winfo_viewable() or self._idle_seconds() >= UPDATE_IDLE_S

    def _install_update(self, home: Path | None = None) -> None:
        """Deja trabajando al que cambia los programas (o, con `home`, el nombre de su carpeta) y se cierra: el vuelve a abrir Zimu Stream
        en unos segundos."""
        if self._update_busy or self._quitting or not (self.update_version or home):
            return
        self._update_busy = self.updating = True
        self._refresh()
        hidden = not self.root.winfo_viewable()

        def start() -> None:
            if actualizador.launch(HERE, self.update_work, hidden, home):
                self.root.after(0, self._quit_app)
            else:
                self.root.after(0, self._update_checked, None, UPDATE_EVERY_S)

        threading.Thread(target=start, daemon=True).start()

    def _report_started(self) -> None:
        """Si se acaba de actualizar, avisa que esta version anda: sin ese aviso se vuelve a la anterior."""
        self._start_reported = True
        if actualizador.report_started(self.update_work, self.app_version) and self.tray_ready:
            es, before = instalado.language() == "es", self.renamed
            title = (f"{before} ahora se llama {instalado.NAME}" if es else f"{before} is now {instalado.NAME}") if before else f"{instalado.NAME} se actualizó" if es else f"{instalado.NAME} was updated"
            self.tray.show_balloon(title, f"Ya tenés la versión {self.app_version}." if es else f"You now have version {self.app_version}.")
