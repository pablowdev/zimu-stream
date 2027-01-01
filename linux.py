"""
Lo que Zimu Stream le pide a Linux: el menu de aplicaciones, el arranque con la computadora, los avisos, las ventanas para elegir una
carpeta, la placa de video, la bateria. En Windows lo hacen tray_helper.py, instalado.py y visor.py.

Usa lo que trae cualquier escritorio (GNOME, KDE, Cinnamon, XFCE...) y nada pide permisos de administrador: todo queda en la carpeta
personal. Lo que falte en una distribucion no rompe nada: esa parte no se hace y listo.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

NAME, ID, APP_ID = "Zimu Stream", "ZimuStream", "zimu-stream"
GB = 1024 ** 3
ENTRY = f"{APP_ID}.desktop"
WM_CLASS = ID  # con esto el escritorio sabe que la ventana es nuestra y le pone el icono
# En Wayland, a las ventanas de los navegadores tipo Chrome no se les puede elegir ese nombre: lo arman con el suyo y la direccion de la pagina,
# y algunos de Flathub le ponen adelante el de su paquete
WAYLAND_CLASSES = tuple(f"{browser}-127.0.0.1__app_-Default" for browser in (
    "chrome", "msedge", "brave", "vivaldi", "com.google.Chrome.flextop.chrome", "com.brave.Browser.flextop.brave"))

TEXTS = {
    "es": {
        "comment": "Aprendé chino mirando videos, con subtítulos en chino, pinyin y tu idioma",
        "configuracion": "Configuración", "salir": "Cerrar por completo", "desinstalar": "Desinstalar",
    },
    "en": {
        "comment": "Learn Chinese by watching videos, with subtitles in Chinese, pinyin and your language",
        "configuracion": "Settings", "salir": "Quit completely", "desinstalar": "Uninstall",
    },
}


def run(*cmd: str, timeout: float = 5) -> str:
    """Lo que contesta otro programa, o "" si no esta o no pudo."""
    try:
        res = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return ""
    return res.stdout.decode("utf-8", "replace").strip() if res.returncode == 0 else ""


def language(env: dict | None = None) -> str:
    """El idioma con el que arranca alguien nuevo: español si el sistema esta en español o usa ese formato, igual que en Windows."""
    env = os.environ if env is None else env
    asked = [env.get(k, "") for k in ("LC_ALL", "LANGUAGE", "LC_MESSAGES", "LANG", "LC_TIME", "LC_MONETARY", "LC_NUMERIC")]
    return "es" if any(x.lower().startswith("es") for x in asked) else "en"


def locale_name(env: dict | None = None) -> str:
    """Como se llama el idioma de los textos del sistema: «es_AR.UTF-8»."""
    env = os.environ if env is None else env
    return next((env[k] for k in ("LC_ALL", "LC_MESSAGES", "LANG") if env.get(k)), "")


# ------------------------------------------------------------------ carpetas
def _xdg(variable: str, default: str) -> Path:
    given = os.environ.get(variable) or ""
    return Path(given) if given.startswith("/") else Path.home() / default


def data_home() -> Path:
    return _xdg("XDG_DATA_HOME", ".local/share")


def config_home() -> Path:
    return _xdg("XDG_CONFIG_HOME", ".config")


def user_folder(which: str, default: str) -> Path:
    """La carpeta de videos, descargas o el escritorio: en Linux el nombre cambia con el idioma (Vídeos, Descargas)."""
    with contextlib.suppress(OSError):
        noted = (config_home() / "user-dirs.dirs").read_text(encoding="utf-8")
        found = re.findall(rf'^\s*XDG_{which}_DIR="(.*)"\s*$', noted, re.M)
        if found:
            folder = Path(found[-1].replace("$HOME", str(Path.home())))
            if folder.is_absolute() and folder != Path.home():  # asi anotan que no hay ninguna
                return folder
    return Path.home() / default


# ------------------------------------------------------------------ el menu de aplicaciones
def quoted(argument: str) -> str:
    """Un argumento como lo piden los archivos .desktop."""
    inside = re.sub(r'(["`$\\])', r"\\\1", argument).replace("\\", "\\\\").replace("%", "%%")
    return f'"{inside}"'


def command(here: Path, *arguments: str) -> str:
    return " ".join(quoted(x) for x in (str(here / "venv" / "bin" / "python"), str(here / "programa_linux.py"), *arguments))


def _entry(here: Path, *, start: bool = False, window: str = WM_CLASS) -> str:
    es, en = TEXTS["es"], TEXTS["en"]
    lines = ["[Desktop Entry]", "Type=Application", f"Name={NAME}", f"Comment={en['comment']}", f"Comment[es]={es['comment']}",
             f"Exec={command(here, '--minimized') if start else command(here)}", f"Icon={here / 'youtube' / 'icono-512-cuadrado.png'}",
             "Terminal=false", "Categories=Education;Languages;AudioVideo;Video;Player;", f"StartupWMClass={window}"]
    if start:
        return "\n".join([*lines, "X-GNOME-Autostart-enabled=true", ""])
    if window != WM_CLASS:
        return "\n".join([*lines, "NoDisplay=true", ""])
    lines.append("Actions=configuracion;salir;desinstalar;")
    for action, option in (("configuracion", "--configuracion"), ("salir", "--salir"), ("desinstalar", "--uninstall")):
        lines += ["", f"[Desktop Action {action}]", f"Name={en[action]}", f"Name[es]={es[action]}", f"Exec={command(here, option)}"]
    return "\n".join([*lines, ""])


def _put(path: Path, text: str, mode: int = 0o644) -> bool:
    """Escribe un archivo solo si cambia. Devuelve si hizo falta."""
    with contextlib.suppress(OSError):
        if path.read_text(encoding="utf-8") == text and path.stat().st_mode & 0o777 == mode:
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)
    return True


def places() -> dict[str, Path]:
    """Todo lo que Zimu Stream deja fuera de su carpeta."""
    menu = data_home() / "applications"
    return {
        "menu": menu / ENTRY,
        **{window: menu / f"{window}.desktop" for window in WAYLAND_CLASSES},
        "inicio": config_home() / "autostart" / ENTRY,
        "comando": Path.home() / ".local" / "bin" / APP_ID,
    }


def add_to_menu(here: Path) -> bool:
    """El menu de aplicaciones y el comando `zimu-stream`. Se puede llamar siempre: si ya esta todo bien, no toca nada."""
    where = places()
    python, program = (str(p).replace("'", "'\\''") for p in (here / "venv" / "bin" / "python", here / "programa_linux.py"))
    changed = [
        _put(where["menu"], _entry(here)), *(_put(where[window], _entry(here, window=window)) for window in WAYLAND_CLASSES),
        _put(where["comando"], f"#!/bin/sh\nexec '{python}' '{program}' \"$@\"\n", 0o755),
    ]
    if where["inicio"].is_file() and is_autostart_enabled():
        changed.append(_put(where["inicio"], _entry(here, start=True)))
    if any(changed):
        run("update-desktop-database", str(where["menu"].parent))
    return any(changed)


def remove_from_menu() -> None:
    for path in places().values():
        with contextlib.suppress(OSError):
            path.unlink()
    run("update-desktop-database", str(places()["menu"].parent))


# ------------------------------------------------------------------ el arranque con la computadora
def build_autostart_command(script: Path, _python: str | None = None) -> str:
    return command(script.parent, "--minimized")


def is_autostart_enabled() -> bool:
    try:
        text = places()["inicio"].read_text(encoding="utf-8")
    except OSError:
        return False
    return not re.search(r"^\s*(Hidden\s*=\s*true|X-GNOME-Autostart-enabled\s*=\s*false)\s*$", text, re.M | re.I)  # asi lo apagan otros


def set_autostart_enabled(enabled: bool, _command: str | None = None, here: Path | None = None) -> bool:
    path = places()["inicio"]
    if enabled:
        with contextlib.suppress(OSError):
            path.unlink()
        _put(path, _entry(here or Path(__file__).resolve().parent, start=True))
    else:
        path.unlink(missing_ok=True)
    return enabled


# ------------------------------------------------------------------ la sesion
def _ask(service: str, path: str, interface: str, method: str) -> str:
    return run("busctl", "--user", "--timeout=2", "call", service, path, interface, method, timeout=4)


def idle_seconds() -> float:
    """Cuanto hace que nadie toca la computadora. 0 si el escritorio no lo cuenta."""
    for place in (("org.gnome.Mutter.IdleMonitor", "/org/gnome/Mutter/IdleMonitor/Core", "org.gnome.Mutter.IdleMonitor", "GetIdletime"),
                  ("org.freedesktop.ScreenSaver", "/org/freedesktop/ScreenSaver", "org.freedesktop.ScreenSaver", "GetSessionIdleTime")):
        if found := re.fullmatch(r"[tu] (\d+)", _ask(*place)):
            return int(found[1]) / 1000
    return 0.0


class KeepAwakeController:
    """Impide que la computadora se suspenda mientras esta activo. La pantalla si se puede apagar."""

    def __init__(self) -> None:
        self.active = False
        self._holder: subprocess.Popen | None = None
        self._next_try = 0.0

    def set_enabled(self, enabled: bool) -> bool:
        self.active = bool(enabled)
        self.apply()
        return self.active

    def apply(self) -> bool:
        holding = self._holder is not None and self._holder.poll() is None
        if self.active and not holding and time.monotonic() >= self._next_try:
            self._next_try = time.monotonic() + 60  # si esta computadora no lo permite, no se insiste a cada rato
            # `cat` espera a que se cierre su entrada, que es nuestra: si Zimu Stream se corta de golpe, la computadora vuelve a lo de siempre
            with contextlib.suppress(OSError):
                self._holder = subprocess.Popen(["systemd-inhibit", "--what=sleep:idle", f"--who={NAME}", "--why=El celular y la tele usan esta computadora",
                                                 "--mode=block", "cat"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif not self.active and holding:
            self._holder.stdin.close()
            with contextlib.suppress(subprocess.SubprocessError):
                self._holder.wait(3)
            self._holder, self._next_try = None, 0.0
        return self.active

    def release(self) -> None:
        self.active = False
        self.apply()


def notify(title: str, text: str, icon: str = "") -> None:
    """Un aviso del escritorio."""
    if shutil.which("notify-send"):
        run("notify-send", "-a", NAME, "-i", icon, title, text)
    else:
        run("busctl", "--user", "--timeout=2", "call", "org.freedesktop.Notifications", "/org/freedesktop/Notifications", "org.freedesktop.Notifications",
            "Notify", "susssasa{sv}i", NAME, "0", icon, title, text, "0", "0", "-1")


def has_screen() -> bool:
    return bool(os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY"))


def use_our_tools(here: Path) -> None:
    """Lo que puso el instalador (yt-dlp, deno, ffmpeg) va antes que lo del sistema, para el servidor y las descargas."""
    ours = [str(d) for d in (here / "venv" / "bin", here / "herramientas") if d.is_dir()]
    os.environ["PATH"] = os.pathsep.join([*ours, os.environ.get("PATH", "")])


def outside() -> dict[str, str]:
    """Las variables para un programa que no es nuestro: como estaban antes de use_our_tools."""
    here = str(Path(__file__).resolve().parent) + os.sep
    return {**os.environ, "PATH": os.pathsep.join(x for x in os.environ.get("PATH", "").split(os.pathsep) if not x.startswith(here))}


def open_outside(target: str) -> None:
    """Abre una carpeta o una pagina con el programa que el usuario use para eso."""
    with contextlib.suppress(OSError):
        subprocess.Popen(["xdg-open", target], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                         env=outside())


# ------------------------------------------------------------------ preguntar algo
TK = """import sys, tkinter as tk
from tkinter import filedialog, messagebox
root = tk.Tk(); root.withdraw()
kind, title, value, *types = sys.argv[1:]
if kind == "carpeta": print(filedialog.askdirectory(title=title, initialdir=value) or "")
elif kind == "archivos": print("\\n".join(filedialog.askopenfilenames(title=title, initialdir=value, filetypes=[("Video", types[0])])))
elif kind == "pregunta": print("si" if messagebox.askyesno(title, value) else "")
else: messagebox.showinfo(title, value)"""


def _dialogs() -> list[str]:
    """Los programas para preguntar que haya, primero el del escritorio que se esta usando."""
    order = ["kdialog", "zenity"] if "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "").upper() else ["zenity", "kdialog"]
    return [x for x in order if shutil.which(x)] + ["tk"]


def _dialog(kind: str, title: str, value: str, types: str = "") -> str | None:
    """Lo que contesto el usuario ("" si no quiso). None si no hay con que preguntarle."""
    orders = {
        "zenity": {"carpeta": ["--file-selection", "--directory", f"--filename={value}/"],
                   "archivos": ["--file-selection", "--multiple", "--separator=\n", f"--filename={value}/", f"--file-filter=Video | {types}"],
                   "pregunta": ["--question", "--no-markup", f"--text={value}"], "aviso": ["--info", "--no-markup", f"--text={value}"]},
        "kdialog": {"carpeta": ["--getexistingdirectory", value], "archivos": ["--getopenfilename", value, f"{types}|Video", "--multiple", "--separate-output"],
                    "pregunta": ["--yesno", value], "aviso": ["--msgbox", value]},
    }
    for program in _dialogs():
        cmd = [sys.executable, "-c", TK, kind, title, value, types] if program == "tk" else [program, f"--title={title}", *orders[program][kind]]
        try:
            res = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError:
            continue
        said = res.stdout.decode("utf-8", "replace").rstrip("\n")
        if res.returncode == 0:
            return said if program == "tk" or kind in ("carpeta", "archivos") else "si"
        if program != "tk" and res.returncode == 1:  # dijo que no o cerro la ventana
            return ""
    return None


def choose_folder(title: str, start: str) -> str:
    return _dialog("carpeta", title, start) or ""


def choose_videos(title: str, start: str, types: str) -> list[str]:
    return [x for x in (_dialog("archivos", title, start, types) or "").split("\n") if x]


def ask(title: str, text: str) -> bool | None:
    """True o False segun lo que conteste. None si no hay como preguntarle (sin escritorio)."""
    said = _dialog("pregunta", title, text) if has_screen() else None
    return None if said is None else bool(said)


def tell(title: str, text: str) -> None:
    if has_screen():
        _dialog("aviso", title, text)


# ------------------------------------------------------------------ la computadora
def memory() -> float:
    """GB de memoria."""
    with contextlib.suppress(OSError):
        if found := re.search(r"^MemTotal:\s+(\d+) kB", Path("/proc/meminfo").read_text(), re.M):
            return int(found[1]) * 1024 / GB
    return 0.0


def video_memory(cards: Path = Path("/sys/class/drm")) -> float:
    """GB de la mejor placa de video."""
    sizes = [0.0]
    for file in cards.glob("card*/device/mem_info_vram_total"):  # AMD
        with contextlib.suppress(OSError, ValueError):
            sizes.append(int(file.read_text()) / GB)
    if shutil.which("nvidia-smi"):
        sizes += [int(x) / 1024 for x in re.findall(r"^\s*(\d+)\s*$", run("nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits", timeout=15), re.M)]
    return max(sizes)


def on_battery(supplies: Path = Path("/sys/class/power_supply")) -> bool:
    """True si es una notebook desenchufada."""
    def value(supply: Path, name: str) -> str:
        try:
            return (supply / name).read_text().strip()
        except OSError:
            return ""

    found = list(supplies.glob("*"))
    if any(value(s, "type") in ("Mains", "USB") and value(s, "online") == "1" for s in found):
        return False
    return any(value(s, "type") == "Battery" and value(s, "scope") != "Device" and value(s, "status") == "Discharging" for s in found)  # Device: la de un mouse


def metered_connection() -> bool:
    """True si la conexion esta marcada como de uso medido (datos del celular, por ejemplo)."""
    said = run("busctl", "--timeout=3", "get-property", "org.freedesktop.NetworkManager", "/org/freedesktop/NetworkManager", "org.freedesktop.NetworkManager", "Metered")
    return said in ("u 1", "u 3")  # 1: lo marcaron, 3: NetworkManager lo supone


def addresses() -> set[str]:
    """Las direcciones de esta computadora en la red de la casa. Preguntar por su nombre, que en Windows alcanza, aca suele dar 127.0.1.1."""
    try:
        listed = json.loads(run("ip", "-j", "-4", "address", "show", "up") or "[]")
        return {a["local"] for link in listed for a in link.get("addr_info", []) if a.get("scope") == "global"}
    except (ValueError, KeyError, TypeError, AttributeError):
        return set()


class Leash:
    """Hace que un programa se cierre si se cierra Zimu Stream, aunque sea de golpe: un `sh` espera a que se corte su entrada, que es nuestra."""
    WAIT = 'read _; case "$(readlink "/proc/$1/exe")" in "$2" | "$2 (deleted)") kill -9 "$1" ;; esac'  # si ese numero ahora es de otro, no se toca

    def __init__(self, proc: subprocess.Popen) -> None:
        self._sh = None
        with contextlib.suppress(OSError):
            self._sh = subprocess.Popen(["sh", "-c", self.WAIT, "sh", str(proc.pid), os.readlink(f"/proc/{proc.pid}/exe")], stdin=subprocess.PIPE,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def release(self) -> None:
        if self._sh:
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                self._sh.kill()
                self._sh.wait(3)
                self._sh.stdin.close()


# ------------------------------------------------------------------ que programas estan abiertos
def programs(like: str) -> set[int]:
    """Los que abrio este usuario cuya orden contenga eso (una expresion regular)."""
    found = set()
    for folder in Path("/proc").glob("[0-9]*"):
        with contextlib.suppress(OSError):
            if folder.stat().st_uid == os.getuid() and re.search(like, (folder / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")):
                found.add(int(folder.name))
    return found - {os.getpid()}


def running(like: str) -> bool:
    return bool(programs(like))


def wait_until(ready, seconds: float, every: float = 0.25) -> bool:
    limit = time.monotonic() + seconds
    while not ready():
        if time.monotonic() > limit:
            return False
        time.sleep(every)
    return True
