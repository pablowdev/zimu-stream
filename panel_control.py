"""
Zimu Stream: la ventana del programa en Windows.

Muestra la misma pagina que ve el celular, adentro del programa (`visor.py`), y tiene andando lo que hace falta: el servidor, las
descargas y la conexion del celular. La configuracion tambien esta en la pagina (web/ajustes.js): ella pide y esta ventana hace.
En una PC sin el visor de Windows la pagina se abre en el navegador, y aca queda una ventana simple con lo de la PC.
"""
import argparse
import contextlib
import ctypes
import functools
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import actualizador  # noqa: E402
import enlaces  # noqa: E402
import instalado  # noqa: E402
import qr_simple  # noqa: E402
import tray_helper  # noqa: E402
import visor  # noqa: E402
import web_app  # noqa: E402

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

BG = "#262624"
CARD = "#30302e"
CARD_2 = "#3a3a37"
CARD_3 = "#474642"
FIELD = "#1f1e1d"
BORDER = "#454440"
TEXT = "#f5f3ec"
MUTED = "#b8b4a8"
ACCENT = "#c44e3c"
ACCENT_HOVER = "#cb5644"
LINK = "#f09a83"
APP_COLORS = {"oscuro": (BG, MUTED), "claro": ("#f0eee6", "#635f55")}  # lo que rodea a la pagina: el fondo y las letras (web/tema.js)

TRYCF_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com", re.I)
TUNNEL_CONTROL_RE = re.compile(r"metrics server on (127\.0\.0\.1:\d+)", re.I)
TUNNEL_CHECK_S = 30
TUNNEL_DEAD_CHECKS = 4  # revisiones seguidas sin conexion, con internet andando, para darlo por perdido
TUNNEL_RETRY_S = (10, 30, 60, 300)
UPDATE_FIRST_S = 60  # la primera busqueda de versiones nuevas espera a que termine de arrancar todo
UPDATE_EVERY_S = 15 * 60
UPDATE_RETRY_S = 5 * 60  # si no se pudo buscar: sin internet, por ejemplo
UPDATE_IDLE_S = 5 * 60  # con la ventana abierta, cuanto tiene que llevar la PC sin tocar para actualizar
ADDON_RETRY_MAX_S = 1800
FIXED_MAX_FAILURES = 3  # avisos fallidos a la direccion fija antes de ofrecer la del tunel, que cambia
WEB_RETRY_MS = 1500  # si la interfaz no carga: el servidor todavia esta arrancando
WEB_READY_MS = 8000  # lo que se espera a que la pagina diga que se armo entera
WEB_SLOW_S = 25
WEB_BROKEN_S = 120
WEB_ATTEND_MS = 40
WEB_MIN = (440, 520)
CLIPBOARD_MS = 700
PRIVATE_FORMATS = ("ExcludeClipboardContentFromMonitorProcessing", "Clipboard Viewer Ignore")  # asi marcan lo que copian los que guardan claves
VIDEO_TYPES = "*.mp4 *.m4v *.mov *.mkv *.webm *.avi *.ts *.m2ts *.wmv *.mpg *.mpeg *.flv"  # los mismos que VIDEOS, en propios.py
PHONE_TEXTS = {  # los de la pagina estan en web/ajustes.js
    "listo": "Listo · escaneá el código con Zimu Stream en tu celular",
    "temporal": "Listo · este código sirve hasta que se reinicie la PC",
    "preparando": "Preparando el código...",
    "reintentando": "Todavía no pude preparar el código · vuelvo a probar solo",
    "pausado": "La conexión está pausada",
    "falta": "Falta una parte del programa: volvé a pasar el instalador",
}
WM_CLOSE = 0x0010
SW_RESTORE = 9
NAME = instalado.NAME
SITE = urllib.parse.urlsplit(actualizador.SITE_URL).netloc
PANEL_MUTEX_NAME = "Local\\ZimuStream_SingleInstance"
_MUTEX_HANDLE = None


def set_app_user_model_id() -> None:
    """Le dice a Windows que esto es Zimu Stream: ícono propio en la barra de tareas y nombre en las notificaciones."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(instalado.APP_ID)
        instalado.register_app_name(HERE)
    except Exception:
        pass


def find_existing_panel_hwnds() -> list[int]:
    """Busca ventanas abiertas de Zimu Stream."""
    found: list[int] = []
    try:
        user32 = ctypes.windll.user32
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def _cb(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0 or length > 80:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if buf.value == NAME:
                cls = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls, 64)
                if cls.value == "TkTopLevel":
                    found.append(int(hwnd))
            return True

        user32.EnumWindows(WNDENUMPROC(_cb), 0)
    except Exception:
        pass
    return found


def close_existing_panels(timeout_s: float = 3.5) -> None:
    """Cierra limpiamente cualquier instancia previa del Panel (visible u oculta en el system tray)."""
    signaled_tray = tray_helper.signal_existing_tray_instance(quit_app=True)
    hwnds = find_existing_panel_hwnds()
    if not hwnds and not signaled_tray:
        return
    try:
        user32 = ctypes.windll.user32
        if not signaled_tray:
            for h in hwnds:
                user32.PostMessageW(h, WM_CLOSE, 0, 0)
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if not find_existing_panel_hwnds() and not tray_helper.signal_existing_tray_instance(quit_app=True):
                break
            time.sleep(0.12)
    except Exception:
        pass


def acquire_single_instance(replace: bool = False) -> bool:
    """Evita abrir dos paneles a la vez. Si replace=True cierra el anterior; si no, lo restaura (incluso desde el tray)."""
    global _MUTEX_HANDLE
    if replace:
        close_existing_panels(timeout_s=3.5)
    else:
        if tray_helper.signal_existing_tray_instance(quit_app=False):
            return False
        existing = find_existing_panel_hwnds()
        if existing:
            try:
                user32 = ctypes.windll.user32
                user32.ShowWindow(existing[0], SW_RESTORE)
                user32.SetForegroundWindow(existing[0])
            except Exception:
                pass
            return False

    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, PANEL_MUTEX_NAME)
        already = kernel32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
        if already and not replace:
            if not tray_helper.signal_existing_tray_instance(quit_app=False):
                hwnds = find_existing_panel_hwnds()
                if hwnds:
                    user32 = ctypes.windll.user32
                    user32.ShowWindow(hwnds[0], SW_RESTORE)
                    user32.SetForegroundWindow(hwnds[0])
            if handle:
                kernel32.CloseHandle(handle)
            return False
        _MUTEX_HANDLE = handle
    except Exception:
        pass
    return True


def enable_dpi() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def color_titlebar(win: tk.Tk | tk.Toplevel, color: str, dark: bool) -> None:
    """La barra de arriba, del color de la app. En Windows 10 solo se puede elegir entre oscura y clara."""
    try:
        win.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()

        def put(attribute: int, value: int) -> bool:
            val = ctypes.c_int(value)
            return ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(val), ctypes.sizeof(val)) == 0

        put(20, dark) or put(19, dark)
        red, green, blue = rgb(color)
        put(35, red | green << 8 | blue << 16)
    except Exception:
        pass


def rgb(color: str) -> tuple[int, int, int]:
    return tuple(bytes.fromhex(color[1:]))


def logo_image(master: tk.Misc, side: int) -> tk.PhotoImage:
    """El logo, del tamaño del .ico que mejor le va a la pantalla. Adentro del .ico son varios PNG."""
    data = (HERE / instalado.ICON).read_bytes()
    entries = (struct.unpack_from("<B7xII", data, 6 + 16 * i) for i in range(data[4]))
    _, size, start = min(entries, key=lambda e: abs((e[0] or 256) - side))
    return tk.PhotoImage(master=master, data=data[start:start + size])


def sharpen_icons(win: tk.Tk, ico: Path) -> None:
    """Para la ventana y la barra de tareas, tk agranda el dibujo mas chico del .ico y sale borroso: aca va el hecho para cada tamaño."""
    user32 = ctypes.windll.user32
    load, put = user32.LoadImageW, user32.SetClassLongPtrW
    load.restype, load.argtypes = ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
    put.restype, put.argtypes = ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
    hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
    for place, metric in ((-34, 49), (-14, 11)):  # el chico (GCLP_HICONSM, SM_CXSMICON) y el grande (GCLP_HICON, SM_CXICON)
        side = user32.GetSystemMetrics(metric)
        icon = load(None, str(ico), 1, side, side, 0x10)
        if icon:
            put(hwnd, place, icon)


def apply_window_icon(win: tk.Tk | tk.Toplevel) -> None:
    for cand in (HERE / instalado.ICON, DATOS / instalado.ICON):
        if cand.is_file():
            try:
                if isinstance(win, tk.Tk):
                    win.iconbitmap(default=str(cand))
                    win.update_idletasks()
                    sharpen_icons(win, cand)
                else:
                    win.iconbitmap(str(cand))
                return
            except Exception:
                pass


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
    for local_cand in (
        HERE / "herramientas" / "cloudflared.exe",
        DATOS / "herramientas" / "cloudflared.exe",
        instalado.programs_folder() / instalado.ID / "herramientas" / "cloudflared.exe",
    ):
        if local_cand.is_file():
            return str(local_cand)
    found = shutil.which("cloudflared")
    if found:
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


def announce_tunnel(fixed_url: str, key: str, tunnel_url: str) -> bool:
    """Le avisa a la direccion fija (nube/worker.js) por donde se entra ahora a esta PC."""
    req = urllib.request.Request(
        f"{fixed_url}/aca-estoy",
        data=json.dumps({"tunel": tunnel_url}).encode("utf-8"),
        # Cloudflare rechaza al cliente de Python si se presenta con su nombre
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "ZimuStream"},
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
    venv_py = HERE / "venv" / "Scripts" / "python.exe"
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


def draw_qr_on_canvas(canvas: tk.Canvas, url: str, pad: int = 12, side: int = 0) -> None:
    """El codigo QR en un cuadrado blanco de `side` puntos, en el medio del lugar que haya (sin `side`, lo ocupa todo)."""
    canvas.delete("all")
    w, h = (canvas.winfo_width(), canvas.winfo_height()) if side else (int(canvas["width"]), int(canvas["height"]))
    side = side or min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    if not url:
        return
    canvas.create_rectangle(left, top, left + side, top + side, fill="#ffffff", outline="")
    matrix = qr_matrix(url)
    n = len(matrix)
    cell = max(2, (side - pad * 2) // n)
    ox, oy = (w - cell * n) // 2, (h - cell * n) // 2
    for r, row in enumerate(matrix):
        y0 = oy + r * cell
        for c, dark in enumerate(row):
            if dark:
                x0 = ox + c * cell
                canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell, fill=FIELD, outline="")


def qr_rows(url: str) -> list[str] | None:
    """El codigo QR para que lo dibuje la pagina: un renglon de unos y ceros por fila."""
    return ["".join("01"[bool(dark)] for dark in row) for row in qr_matrix(url)] if url else None


class ZimuPanel:
    renamed = ""  # el nombre que tenia hasta ahora, si recien toma el nuevo
    web: visor.WebPane | None = None  # la interfaz, mientras la ventana esta abierta
    web_works = False  # si esta PC puede mostrarla adentro del programa
    web_ready = False  # si ya cargo
    web_playing = False  # si hay un video reproduciendose ahi
    plain: tk.Frame | None = None  # la ventana simple, donde no se puede mostrar la pagina
    updating = False
    _told = ""  # lo ultimo que se le conto a la pagina
    _want_settings = False  # la pagina tiene que abrirse en la configuracion
    _clipboard_seen = 0

    def __init__(
        self,
        root: tk.Tk,
        auto_open_browser: bool = False,
        auto_start_services: bool = True,
        start_minimized: bool = False,
    ) -> None:
        self.root = root
        self.root.title("Zimu Stream")
        apply_window_icon(self.root)

        try:
            self.dpi_scale = max(1.0, float(self.root.winfo_fpixels("1i")) / 96.0)
        except Exception:
            self.dpi_scale = 1.0

        self.addon_proc: subprocess.Popen | None = None
        self.dl_proc: subprocess.Popen | None = None
        self.tunnel_proc: subprocess.Popen | None = None
        self.tunnel_url: str | None = None
        self.tunnel_preparing: bool = False
        self.tunnel_wanted: bool = False  # False: sin activar, o la pausaron a mano
        self.tunnel_control: str = ""
        self._tunnel_failures: int = 0
        self._tunnel_dead_checks: int = 0
        self._tray_hint_shown: bool = False
        self._quitting: bool = False
        self._zoomed: bool = False
        self.phone_link: str = ""
        self.web_works = visor.runtime_dll() is not None

        conf = read_config()
        self.theme: str = "claro" if conf.get("tema") == "claro" else "oscuro"
        self.app_version: str = actualizador.installed_version(HERE)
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
        self.keep_awake = tray_helper.KeepAwakeController()
        self.keep_awake.set_enabled(bool(conf.get("mantener_despierta", False)))

        if auto_start_services and not conf.get("carpeta_videos") and not is_port_open(ADDON_PORT):
            instalado.move_videos()  # antes de abrir el servidor y el descargador: miran esa carpeta al arrancar
        self.cookie_mode: str = self._load_cookie_mode()
        self.splash_var = tk.StringVar(value="")

        self._build_app_page()
        if not self.web_works:
            self._build_plain_page()
        self._fit_window()
        self._paint_app()

        icon_file = self._find_icon_path()
        self.tray = tray_helper.WindowsTrayIcon(
            icon_path=icon_file,
            tooltip="Zimu Stream · Activo",
            on_open_panel=lambda: self.root.after(0, self._restore_from_tray),
            on_open_settings=lambda: self.root.after(0, self._restore_from_tray, True),
            on_open_browser=lambda: self.root.after(0, self._open_in_browser),
            on_toggle_awake=lambda: self.root.after(0, lambda: self._set_keep_awake(not self.keep_awake.active)),
            is_awake_fn=lambda: self.keep_awake.active,
            on_quit=lambda: self.root.after(0, self._quit_app),
        )
        self.tray_ready = self.tray.start()
        self._update_tray_tooltip()

        self._show_page(self.plain or self.app_page)
        if start_minimized and self.tray_ready:
            self.root.withdraw()
        elif self.web_works:
            self.root.after(50, self._show_app)

        if auto_start_services:
            self._ensure_services_running()
            self._start_tunnel()
        if auto_open_browser and not start_minimized and not self.web_works:
            threading.Thread(target=self._wait_and_open_browser, daemon=True).start()
        self._poll_status()
        self._watch_clipboard()
        self._check_tunnel()
        if auto_start_services and actualizador.enabled(HERE, conf):
            self._check_updates()
        self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)

    @property
    def folder(self) -> str:
        return default_videos_folder()

    def _find_icon_path(self) -> Path | None:
        for cand in (HERE / instalado.ICON, DATOS / instalado.ICON):
            if cand.is_file():
                return cand
        return None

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

    def _wait_and_open_browser(self, timeout_s: float = 15.0) -> None:
        deadline = time.monotonic() + timeout_s
        while time.monotonic() < deadline:
            if probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado", timeout=0.5):
                break
            time.sleep(0.25)
        webbrowser.open(f"http://127.0.0.1:{ADDON_PORT}/app/")

    def _s(self, px: int) -> int:
        return max(1, int(round(px * self.dpi_scale)))

    def _fit_window(self) -> None:
        """La pagina se acomoda sola a cualquier tamaño. La ventana simple no: no se puede achicar tanto como para cortarla y, en una
        pantalla donde no entraria, se achica todo un poco."""
        room_w = self.root.winfo_screenwidth() - self._s(16)
        room_h = self.root.winfo_screenheight() - self._s(84)  # la barra de Windows y el titulo de la ventana
        need_w, need_h = (self._s(n) for n in WEB_MIN)
        if self.plain:
            need_w, need_h = self._plain_size()
            shrink = min(room_w / need_w, room_h / need_h)
            if shrink < 0.99:
                self.dpi_scale *= shrink
                self.root.tk.call("tk", "scaling", self.dpi_scale * 96 / 72)
                self.plain.destroy()
                self._build_plain_page()
                need_w, need_h = self._plain_size()
        want_w, want_h = (need_w, need_h) if self.plain else (self._s(1180), self._s(780))
        w, h = max(need_w, min(want_w, room_w - self._s(40))), max(need_h, min(want_h, room_h - self._s(20)))
        x = max(0, (self.root.winfo_screenwidth() - w) // 2)
        y = max(0, (room_h - h) // 2)
        self.root.minsize(min(need_w, room_w), min(need_h, room_h))
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _load_cookie_mode(self) -> str:
        saved = (read_config().get("descargador") or {}).get("cookie_mode")
        return saved if saved in COOKIE_LABELS else COOKIE_LABELS[0]

    def _build_app_page(self) -> None:
        """La interfaz de Zimu Stream, que ocupa toda la ventana. Hasta que carga, la tapa un cartel."""
        self.app_page = tk.Frame(self.root)
        self.web_area = tk.Frame(self.app_page)
        self.web_area.place(relwidth=1, relheight=1)
        self.web_area.bind("<Configure>", lambda e: self.web and self.web.resize(e.width, e.height))
        self.splash = tk.Frame(self.app_page)
        self.splash.place(relwidth=1, relheight=1)
        middle = tk.Frame(self.splash)
        middle.place(relx=0.5, rely=0.46, anchor="center")
        self.logos = [logo_image(self.root, self._s(n)) for n in (64, 32)]  # tk no los guarda: sin esto desaparecen
        logo = tk.Label(middle, image=self.logos[0])
        logo.pack()
        self.splash_text = tk.Label(middle, textvariable=self.splash_var, font=("Segoe UI", 11), wraplength=self._s(400))
        self.splash_text.pack(pady=(self._s(16), 0))
        self.app_parts = (self.root, self.app_page, self.web_area, self.splash, middle, logo, self.splash_text)

    def _paint_app(self) -> None:
        """Lo que rodea a la pagina, con los colores que se eligieron ahi. La ventana simple es siempre oscura."""
        theme = "oscuro" if self.plain else self.theme
        back, letters = APP_COLORS[theme]
        for part in self.app_parts:
            part.configure(bg=back)
        self.splash_text.configure(fg=letters)
        color_titlebar(self.root, back, theme == "oscuro")
        if self.web:
            self.web.paint(rgb(back))

    def _set_theme(self, theme: str) -> None:
        if theme in APP_COLORS and theme != self.theme:
            self.theme = theme
            write_config({**read_config(), "tema": theme})
            self._paint_app()

    def _build_plain_page(self) -> None:
        """Lo de esta PC, donde la pagina se abre en el navegador. Lo que cambia de tamaño con la ventana es el QR."""
        s = self._s
        style = ttk.Style(self.root)
        with contextlib.suppress(tk.TclError):
            style.theme_use("clam")
        style.configure(
            "Dark.TCombobox", fieldbackground=FIELD, background=CARD_2, foreground=TEXT, arrowcolor=TEXT, bordercolor=BORDER,
            lightcolor=BORDER, darkcolor=BORDER, padding=4,
        )
        style.map("Dark.TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", FIELD)], selectforeground=[("readonly", TEXT)], background=[("active", CARD_3)])
        self.cookie_var = tk.StringVar(value=self.cookie_mode)
        self.folder_var = tk.StringVar()
        self.awake_var, self.start_var, self.dl_var = (tk.BooleanVar() for _ in range(3))
        self.qr_caption_var = tk.StringVar()
        self.plain_qr = ""

        wrap = self.plain = tk.Frame(self.root, bg=BG, padx=s(20), pady=s(16))
        head = tk.Frame(wrap, bg=BG)
        head.pack(fill=tk.X, pady=(0, s(12)))
        tk.Label(head, image=self.logos[1], bg=BG).pack(side=tk.LEFT, padx=(0, s(10)))
        tk.Label(head, text="Zimu Stream", bg=BG, fg=TEXT, font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)
        self.open_btn = self._btn(head, "▶  Abrir en el navegador", self._show_app, bg=ACCENT, fg="#ffffff", bold=True, pady=8, size=12)
        self.open_btn.pack(side=tk.RIGHT, padx=(s(24), 0))

        # Pie: va antes que las columnas para que no quede afuera en pantallas chicas
        foot = tk.Frame(wrap, bg=BG)
        foot.pack(side=tk.BOTTOM, fill=tk.X, pady=(s(10), 0))
        self.version_lbl = tk.Label(foot, bg=BG, fg=MUTED, font=("Segoe UI", 9))
        self.version_lbl.pack(side=tk.LEFT)
        self.update_btn = self._link(foot, "Actualizar ahora", self._install_update)
        self._link(foot, SITE, lambda: webbrowser.open(actualizador.SITE_URL)).pack(side=tk.RIGHT)

        body = tk.Frame(wrap, bg=BG)
        body.pack(fill=tk.BOTH, expand=True)
        body.rowconfigure(0, weight=1)
        left, right = (tk.Frame(body, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=s(16), pady=s(12)) for _ in range(2))
        for column, card in enumerate((left, right)):
            body.columnconfigure(column, weight=1, uniform="col")
            card.grid(row=0, column=column, sticky="nsew", padx=(0, s(10)) if column == 0 else (s(10), 0))

        tk.Label(left, text="Esta PC", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, s(6)))
        for text, var, act in (
            ("Mantener la PC despierta", self.awake_var, self._set_keep_awake),
            ("Abrir Zimu Stream al prender la PC", self.start_var, self._set_autostart),
            ("Descargas en alta calidad", self.dl_var, lambda _on: self._toggle_downloader()),
        ):
            tk.Checkbutton(
                left, text=text, variable=var, command=lambda act=act, var=var: act(var.get()), bg=CARD, fg=TEXT, selectcolor=BG,
                activebackground=CARD, activeforeground=TEXT, font=("Segoe UI", 9), padx=0, pady=s(2),
            ).pack(anchor="w")
        tk.Label(left, text="Navegador para YouTube", bg=CARD, fg=TEXT, font=("Segoe UI", 9)).pack(anchor="w", pady=(s(10), s(3)))
        cb = ttk.Combobox(left, textvariable=self.cookie_var, values=COOKIE_LABELS, state="readonly", style="Dark.TCombobox")
        cb.pack(fill=tk.X)
        cb.bind("<<ComboboxSelected>>", lambda _e: self._save_cookie_mode(self.cookie_var.get()))
        tk.Label(left, text="Carpeta de videos", bg=CARD, fg=TEXT, font=("Segoe UI", 9)).pack(anchor="w", pady=(s(10), s(3)))
        self._note(left, bg=CARD, textvariable=self.folder_var).pack(fill=tk.X)
        row = tk.Frame(left, bg=CARD)
        row.pack(fill=tk.X, pady=(s(6), 0))
        self._btn(row, "Abrir", self._open_folder).pack(side=tk.LEFT)
        self._btn(row, "Cambiar", self._choose_folder).pack(side=tk.LEFT, padx=s(6))

        tk.Label(right, text="Conectá tu celular", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, s(8)))
        self._btn(right, "Cambiar el código", self._change_access_code).pack(side=tk.BOTTOM, fill=tk.X)
        row = tk.Frame(right, bg=CARD)
        row.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, s(8)))
        self.copy_btn = self._btn(row, "Copiar enlace", self._copy_url, pady=6)
        self.copy_btn.pack(side=tk.RIGHT)
        self.tunnel_btn = self._btn(row, "Pausar conexión", self._toggle_tunnel, bold=True, pady=6)
        self.tunnel_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, s(6)))
        self._note(right, bg=CARD, size=9, justify="center", anchor="center", textvariable=self.qr_caption_var).pack(side=tk.BOTTOM, fill=tk.X, pady=s(7))
        self.qr_canvas = tk.Canvas(right, width=s(190), height=s(190), bg=CARD, highlightthickness=0)
        self.qr_canvas.pack(fill=tk.BOTH, expand=True)
        self.qr_canvas.bind("<Configure>", lambda _e: self._draw_qr())

    def _plain_size(self) -> tuple[int, int]:
        """Lo que necesita la ventana simple con los textos mas largos que puede llegar a mostrar."""
        self._show_plain({"celular": {"estado": "pausado"}, "despierta": False, "inicio": False, "descargador": "apagado",
                          "carpeta": "Una carpeta con un nombre largo\\" * 3, "version": "10.10.10", "nueva": "10.10.10"})
        self.qr_caption_var.set(max(PHONE_TEXTS.values(), key=len))
        self.root.update_idletasks()
        return self.plain.winfo_reqwidth(), self.plain.winfo_reqheight()

    def _show_plain(self, state: dict) -> None:
        phone = state["celular"]["estado"]
        self.awake_var.set(state["despierta"])
        self.start_var.set(state["inicio"])
        self.dl_var.set(state["descargador"] != "apagado")
        self.folder_var.set(state["carpeta"])
        self.qr_caption_var.set(PHONE_TEXTS[phone])
        self.copy_btn.configure(state=tk.NORMAL if self.phone_link else tk.DISABLED)
        self.tunnel_btn.configure(text="Activar conexión" if phone in ("pausado", "falta") else "Pausar conexión")
        if self.phone_link != self.plain_qr:
            self.plain_qr = self.phone_link
            self._draw_qr()
        new = state["nueva"]
        text = f"Versión {state['version']}"
        if new:
            text += f" · actualizando a la {new}..." if self.updating else f" · lista la {new}"
        self.version_lbl.configure(text=text)
        if new and not self.updating:
            self.update_btn.pack(side=tk.LEFT, padx=(self._s(10), 0))
        else:
            self.update_btn.pack_forget()

    def _draw_qr(self) -> None:
        c = self.qr_canvas
        draw_qr_on_canvas(c, self.plain_qr, side=max(1, min(c.winfo_width(), c.winfo_height(), self._s(300))))

    def _link(self, parent: tk.Widget, text: str, cmd) -> tk.Button:
        return tk.Button(
            parent, text=text, command=cmd, bg=BG, fg=LINK, activebackground=BG, activeforeground=TEXT, disabledforeground=MUTED,
            relief=tk.FLAT, bd=0, highlightthickness=0, cursor="hand2", font=("Segoe UI", 9, "underline"), padx=0, pady=0,
        )

    def _note(self, parent: tk.Widget, bg: str, size: int = 8, justify: str = "left", anchor: str = "nw", **text) -> tk.Label:
        """Una aclaracion que se acomoda al ancho que haya."""
        lbl = tk.Label(parent, bg=bg, fg=MUTED, font=("Segoe UI", size), wraplength=self._s(330), justify=justify, anchor=anchor, bd=0, padx=0, pady=0, **text)
        lbl.bind("<Configure>", lambda e: lbl.configure(wraplength=e.width))
        return lbl

    def _btn(self, parent: tk.Widget, text: str, cmd, bg=CARD_2, fg=TEXT, bold=False, pady=4, size=9) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=ACCENT_HOVER if bg == ACCENT else CARD_3,
            activeforeground="#ffffff",
            disabledforeground=MUTED,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            font=("Segoe UI", size, "bold" if bold else "normal"),
            padx=self._s(10),
            pady=self._s(pady),
        )

    def _save_cookie_mode(self, mode: str) -> None:
        if mode not in COOKIE_LABELS:
            return
        self.cookie_mode = mode
        conf = read_config()
        conf["descargador"] = {**(conf.get("descargador") or {}), "cookie_mode": mode}
        write_config(conf)

    def _choose_folder(self) -> None:
        chosen = filedialog.askdirectory(parent=self.root, title="Elegir la carpeta de videos", initialdir=self.folder)
        if chosen:
            write_config({**read_config(), "carpeta_videos": os.path.normpath(chosen)})
            self._refresh()

    def _open_folder(self) -> None:
        folder = self.folder
        os.makedirs(folder, exist_ok=True)
        os.startfile(folder)

    def _choose_videos(self) -> None:
        """Videos de cualquier lugar de la PC. La pagina se los pasa al servidor, que los usa desde donde estan."""
        chosen = filedialog.askopenfilenames(parent=self.root, title="Elegir videos", filetypes=[("Videos", VIDEO_TYPES)])
        if chosen and self.web:
            self.web.run(f"zimuArchivos({json.dumps([os.path.normpath(f) for f in chosen])})")

    def _update_tray_tooltip(self) -> None:
        self.tray.update_tooltip("Zimu Stream · Esta PC no se duerme" if self.keep_awake.active else "Zimu Stream")

    def _set_keep_awake(self, want: bool) -> None:
        self.keep_awake.set_enabled(want)
        write_config({**read_config(), "mantener_despierta": want})
        self._update_tray_tooltip()

    def _set_autostart(self, want: bool) -> None:
        try:
            tray_helper.set_autostart_enabled(want, tray_helper.build_autostart_command(Path(__file__), find_python()))
            write_config({**read_config(), "inicio_automatico": want})
        except OSError as exc:
            messagebox.showwarning("Zimu Stream", f"No pude cambiar si se abre al prender la PC.\n\n{exc}", parent=self.root)

    # ---------------------------------------------------------------- la pagina, adentro de la ventana
    def _show_page(self, page: tk.Frame) -> None:
        for other in (self.app_page, self.plain):
            if other and other is not page:
                other.pack_forget()
        page.pack(fill=tk.BOTH, expand=True)

    def _show_app(self) -> None:
        """La interfaz de Zimu Stream, adentro de la ventana. Si esta PC no puede, en el navegador."""
        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed()
        if not self.web_works:
            self._open_in_browser()
            return
        self._show_page(self.app_page)
        if self.web:
            self.web.focus()
        else:
            self._open_web()

    def _show_settings(self) -> None:
        """Desde el ícono al lado del reloj."""
        if self.web_works:
            self._want_settings = True
            self._show_app()
            self._go_to_settings()

    def _go_to_settings(self) -> None:
        if self._want_settings and self.web_ready:
            self._want_settings = False
            self.web.run("zimuConfig()")

    def _open_web(self) -> None:
        self.splash_var.set("Abriendo Zimu Stream...")
        self.splash.place(relwidth=1, relheight=1)
        self.root.update_idletasks()
        self.web_ready = self.web_playing = self._web_again = False
        started = time.monotonic()
        self.web = visor.WebPane(
            self.web_area.winfo_id(),
            str(DATOS / "visor-datos"),
            on_loaded=lambda ok: self._web_loaded(ok, started),
            on_fail=self._web_failed,
            on_message=self._web_message,
            on_link=webbrowser.open,
            on_fullscreen=self._web_fullscreen,
            background=rgb(APP_COLORS[self.theme][0]),
        )
        self.web.resize(self.web_area.winfo_width(), self.web_area.winfo_height())
        self.web.navigate(self._web_url())
        self._attend_web(self.web)

    def _attend_web(self, web: visor.WebPane) -> None:
        if web is self.web:
            web.attend()
            self.root.after(WEB_ATTEND_MS, self._attend_web, web)

    def _web_url(self) -> str:
        return f"http://127.0.0.1:{ADDON_PORT}/app/"

    def _web_loaded(self, ok: bool, started: float) -> None:
        if not self.web or self.web_ready:  # una descarga tambien avisa, como si fuera una pagina que no cargo
            return
        if ok:
            if self._web_again:
                self._web_shown()
            else:  # con la PC muy ocupada puede faltarle un pedazo: si no dice que esta lista, se carga otra vez
                self._web_again = True
                self.root.after(WEB_READY_MS, lambda: self.web and not self.web_ready and self.web.navigate(self._web_url()))
            return
        late = time.monotonic() - started
        if late > WEB_BROKEN_S:
            self.splash_var.set(f"Zimu Stream no arranca. Volvé a pasar el instalador de {SITE}: no perdés nada de lo que tenés.")
        elif late > WEB_SLOW_S:
            self.splash_var.set("Zimu Stream está tardando en arrancar. Sigo probando...")
        self.root.after(WEB_RETRY_MS, lambda: self.web and not self.web_ready and self.web.navigate(self._web_url()))

    def _web_shown(self) -> None:
        if self.web_ready:
            return
        self.web_ready, self._told, self._clipboard_seen = True, "", 0
        self.splash.place_forget()
        self.web.focus()
        self._go_to_settings()
        self._refresh()

    def _web_failed(self, _why: str) -> None:
        """Si se cayo mientras andaba, se abre de nuevo. Si nunca anduvo, esta PC sigue con el navegador, como antes."""
        crashed, visible = self.web_ready, self.web is not None and self.app_page.winfo_viewable()
        self._close_web()
        if crashed:
            if visible:
                self._open_web()
            return
        self.web_works = False
        self._build_plain_page()
        self._fit_window()
        self._paint_app()
        self._show_page(self.plain)
        self._refresh()
        if visible:
            self._open_in_browser()

    def _web_message(self, text: str) -> None:
        """Lo que pide la pagina (web/ajustes.js). Sale de este aviso antes de hacerlo: algunas cosas abren otra ventana y esperan."""
        ask = json.loads(text)
        what, value = ask["pedir"], ask.get("valor")
        if what in ("reproduce", "pausa"):
            self.web_playing = what == "reproduce"
            return
        act = self._actions(value).get(what)
        if act:
            self.root.after(1, lambda: (act(), self._refresh()))

    def _actions(self, value) -> dict:
        return {
            "lista": lambda: (setattr(self, "_told", ""), self._web_shown()),
            "tema": lambda: self._set_theme(value),
            "estado": lambda: setattr(self, "_told", ""),
            "celular": self._toggle_tunnel,
            "copiar_enlace": self._copy_url,
            "cambiar_codigo": self._renew_code,
            "abrir_carpeta": self._open_folder,
            "cambiar_carpeta": self._choose_folder,
            "elegir_videos": self._choose_videos,
            "descargador": self._toggle_downloader,
            "navegador": lambda: self._save_cookie_mode(value),
            "despierta": lambda: self._set_keep_awake(bool(value)),
            "inicio": lambda: self._set_autostart(bool(value)),
            "actualizar": self._install_update,
        }

    # ---------------------------------------------------------------- lo que se copia
    def _watch_clipboard(self) -> None:
        """Si copiaste el link de un video, la pagina te ofrece agregarlo. Se mira solo con la ventana a la vista, y no se guarda nada."""
        if self._quitting:
            return
        if self.web_ready and self.root.state() in ("normal", "zoomed"):
            now = ctypes.windll.user32.GetClipboardSequenceNumber()
            if now != self._clipboard_seen:
                self._clipboard_seen = now
                self._offer_copied()
        self.root.after(CLIPBOARD_MS, self._watch_clipboard)

    def _offer_copied(self) -> None:
        user32 = ctypes.windll.user32
        if any(user32.IsClipboardFormatAvailable(user32.RegisterClipboardFormatW(name)) for name in PRIVATE_FORMATS):
            return
        try:
            text = self.root.clipboard_get()[:20000]
        except tk.TclError:  # copiaron un archivo o una imagen
            return
        if any(not link.no for link in enlaces.buscar(text)):
            self.web.run(f"zimuCopiado({json.dumps(text)})")

    def _web_fullscreen(self, on: bool) -> None:
        self.root.attributes("-fullscreen", on)

    def _close_web(self) -> None:
        if self.web:
            self.web.close()
        self.web = None
        self.web_ready = self.web_playing = False
        self.root.attributes("-fullscreen", False)

    def _hide_to_tray(self) -> None:
        self._zoomed = self.root.state() == "zoomed"
        self._close_web()  # corta el video y libera la memoria
        self.root.withdraw()
        if not self._tray_hint_shown and self.tray_ready:
            self._tray_hint_shown = True
            self.tray.show_balloon(*{
                "es": ("Zimu Stream sigue activo", "Sigue andando en segundo plano. Tocá su ícono al lado del reloj para volver a abrirlo."),
                "en": ("Zimu Stream is still running", "It keeps working in the background. Click its icon next to the clock to open it again."),
            }[instalado.language()])

    def _restore_from_tray(self, settings: bool = False) -> None:
        if self._quitting:
            return
        hidden = not self.root.winfo_viewable()
        if hidden:
            self.root.deiconify()
            self.root.state("zoomed" if self._zoomed or self.root.state() == "zoomed" else "normal")
        self.root.lift()
        try:
            self.root.attributes("-topmost", True)
            self.root.after(150, lambda: self.root.attributes("-topmost", False))
            self.root.focus_force()
        except Exception:
            pass
        if settings:
            self._show_settings()
        elif hidden and self.web_works:
            self._show_app()

    def _on_window_close(self) -> None:
        if self.tray_ready:
            self._hide_to_tray()
        else:
            self._quit_app()

    def _start_addon_if_needed(self) -> None:
        if is_port_open(ADDON_PORT):
            return
        # Si a Zimu Stream lo mantiene andando una tarea de Windows, se le pide a ella. Abrir otra copia desde aca al prender
        # la PC, antes que la tarea, dejaba atendiendo a un servidor con otra clave y sin los videos.
        task = str(read_config().get("tarea_servidor") or "").strip()
        if task and run_server_task(task):
            return
        self.addon_proc = subprocess.Popen(
            [find_python(), str(HERE / "server.py")],
            cwd=str(HERE),
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    def _toggle_downloader(self) -> None:
        if self.dl_proc and self.dl_proc.poll() is None:
            kill_proc(self.dl_proc)
            self.dl_proc = None
        elif not is_port_open(DL_PORT):
            self._start_downloader()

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

    def _change_access_code(self) -> None:
        if messagebox.askyesno(
            "Cambiar el código",
            "Los celulares que ya conectaste quedan afuera hasta que escaneen el código nuevo. Tus videos no se tocan.\n\n¿Lo cambio?",
            parent=self.root,
        ):
            self._renew_code()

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
            messagebox.showerror("Cambiar el código", f"No pude cambiarlo. Sigue sirviendo el anterior.\n\n{exc}", parent=self.root)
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
        if announce_tunnel(base, key, url):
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

    # ---------------------------------------------------------------- como esta todo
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
            "inicio": tray_helper.is_autostart_enabled(),
            "navegador": self.cookie_mode,
            "navegadores": COOKIE_LABELS,
        }

    def _refresh(self) -> None:
        if not self.web_ready and not self.plain:
            return
        state = self._state()
        if self.plain:
            self._show_plain(state)
        elif (text := json.dumps(state)) != self._told:
            self._told = text
            self.web.run(f"window.zimuPC && zimuPC({text})")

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
        return not self.root.winfo_viewable() or tray_helper.idle_seconds() >= UPDATE_IDLE_S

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
            title = (f"{before} ahora se llama {NAME}" if es else f"{before} is now {NAME}") if before else f"{NAME} se actualizó" if es else f"{NAME} was updated"
            self.tray.show_balloon(title, f"Ya tenés la versión {self.app_version}." if es else f"You now have version {self.app_version}.")

    def _poll_status(self) -> None:
        if not self._start_reported and probe_http_json(f"http://127.0.0.1:{ADDON_PORT}/estado"):
            self._report_started()
        if self.keep_awake.active:
            self.keep_awake.apply()
        self._refresh()
        if not self._quitting:
            self.root.after(2000, self._poll_status)

    def _copy_url(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.phone_link)

    def _open_in_browser(self) -> None:
        if not is_port_open(ADDON_PORT):
            self._start_addon_if_needed()
        webbrowser.open(self._web_url())

    def _quit_app(self) -> None:
        if self._quitting:
            return
        self._quitting = True
        try:
            self.keep_awake.release()
        except Exception:
            pass
        try:
            if hasattr(self, "tray") and self.tray:
                self.tray.stop()
        except Exception:
            pass
        kill_proc(self.tunnel_proc)
        kill_proc(self.dl_proc)
        kill_proc(self.addon_proc)
        try:
            self._close_web()
            self.root.destroy()
        except Exception:
            pass


UNINSTALL_TEXTS = {
    "es": ("Desinstalar Zimu Stream", "¿Querés desinstalar Zimu Stream de esta PC?\n\nTus videos no se borran.",
           "Zimu Stream ya no está en esta PC.\n\nTus videos siguen en:\n{}"),
    "en": ("Uninstall Zimu Stream", "Do you want to uninstall Zimu Stream from this PC?\n\nYour videos will not be deleted.",
           "Zimu Stream has been uninstalled.\n\nYour videos are still in:\n{}"),
}


def uninstall() -> None:
    """La llama Windows desde su lista de programas instalados."""
    if not instalado.is_installed(HERE):
        return
    title, question, done = UNINSTALL_TEXTS[instalado.language()]
    root = tk.Tk()
    root.withdraw()
    if not messagebox.askyesno(title, question):
        return
    close_existing_panels()
    actualizador.close_programs(HERE)
    folder, titles = default_videos_folder(), {}
    with contextlib.suppress(OSError, ValueError):
        titles = {k: v.get("titulo") for k, v in json.loads((DATOS / "youtube" / "videos.json").read_text(encoding="utf-8")).items()}
    instalado.forget(HERE, titles, Path(folder))
    messagebox.showinfo(title, done.format(folder))
    # La carpeta se borra cuando este programa ya se cerro
    subprocess.Popen(f'cmd /c ping 127.0.0.1 -n 4 >nul & rmdir /s /q "{HERE}"', cwd=os.environ.get("SystemRoot"), creationflags=actualizador.NO_WINDOW)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--open-browser", action="store_true")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--minimized", action="store_true")
    parser.add_argument("--uninstall", action="store_true")
    args, _ = parser.parse_known_args(argv)

    enable_dpi()
    if args.uninstall:
        uninstall()
        return
    set_app_user_model_id()
    if not acquire_single_instance(replace=args.replace):
        if args.open_browser and not visor.runtime_dll():
            webbrowser.open(f"http://127.0.0.1:{ADDON_PORT}/app/")
        return

    root = tk.Tk()
    ZimuPanel(
        root,
        auto_open_browser=args.open_browser,
        auto_start_services=True,
        start_minimized=args.minimized,
    )
    root.mainloop()


if __name__ == "__main__":
    main()
