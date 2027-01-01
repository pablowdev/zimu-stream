"""Lo que Zimu Stream deja en Windows fuera de su carpeta: los accesos directos, la lista de programas instalados, el arranque con la PC y
la carpeta de videos. El instalador lo llama al terminar (`python instalado.py`). En Linux, lo de afuera de la carpeta esta en linux.py.

Y la mudanza de los nombres: la app se llamo Chino TV hasta la 2.12.1 y Zimu Subtitler hasta la 2.16.0, y por adentro siguio diciendo lo
primero hasta la 2.18.0. En una PC que viene de antes, todo pasa solo a los nombres de ahora. Los de antes estan escritos nada mas que
aca, en Setup.cs (el instalador), en web/offline.js (lo que guarda la pagina), en web_app.py (como se presentan las apps viejas) y en
Mudanza.kt (la app de Android).
"""
from __future__ import annotations

import contextlib
import ctypes
import json
import locale
import os
import re
import shutil
import sys
import uuid
from pathlib import Path

import linux

WINDOWS = os.name == "nt"
NAME, ID, APP_ID = "Zimu Stream", "ZimuStream", "ZimuStream.App"
OLD_NAMES = ("Zimu Subtitler", "Chino TV")
OLD_ID, OLD_APP_ID = "ChinoTV", "ChinoTV.ControlPanel.App"
OLD_FILES = ("Chino-TV.bat", "Instalar-Chino-TV.bat", "Chino-TV-Setup.exe", "Zimu-Subtitler-Setup.exe", "instalador/Instalar-Chino-TV.bat",
             "instalador/Instalar-Chino-TV.ps1", "instalador/chino-tv.ico", "instalador/zimu-stream.ico")
ICON = "instalador\\zimu.ico"  # si cambia el dibujo, cambiarle el nombre: Windows recuerda el de cada archivo y seguiria mostrando el de antes
UNINSTALL = r"Microsoft\Windows\CurrentVersion\Uninstall"
RUN = r"Microsoft\Windows\CurrentVersion\Run"
APP_NAMES = r"Classes\AppUserModelId"
SPANISH = 0x0A
SHCNE_ASSOCCHANGED = 0x08000000


def language(ids: tuple = ()) -> str:
    """El idioma con el que arranca alguien nuevo. Es español si Windows esta en español o usa ese formato, igual que en el instalador."""
    if not WINDOWS:
        return linux.language()
    k = ctypes.windll.kernel32
    return "es" if any(i & 0x3FF == SPANISH for i in ids or (k.GetUserDefaultUILanguage(), k.GetUserDefaultLCID())) else "en"


def system_language() -> str:
    """El idioma del sistema: «es», «pt», «vi». Nada si no se sabe."""
    name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "") if WINDOWS else linux.locale_name()
    found = re.match(r"[a-z]{2,3}(?![a-zA-Z])", name)
    return found[0] if found else ""


# ------------------------------------------------------------------ la carpeta de videos
def videos_home() -> Path:
    """La carpeta de videos del usuario, donde va la de Zimu Stream."""
    return Path.home() / "Videos" if WINDOWS else linux.user_folder("VIDEOS", "Videos")


def videos_folder(videos: Path | None = None) -> Path:
    """La carpeta donde van los videos si el usuario no eligio otra. Mientras no se pueda mudar, sigue siendo la que ya tenia."""
    videos = videos or videos_home()
    return next((videos / n for n in (NAME, *OLD_NAMES) if (videos / n).is_dir()), videos / NAME)


def move_videos(videos: Path | None = None) -> None:
    """Pasa a la carpeta de ahora lo que haya en las de antes. Lo que este en uso o ya este alla queda donde estaba."""
    videos = videos or videos_home()
    new = videos / NAME
    for old in (videos / n for n in OLD_NAMES):
        with contextlib.suppress(OSError):
            if not old.is_dir():
                continue
            if not new.exists():
                try:
                    old.rename(new)
                    continue
                except OSError:  # el Explorador se queda mirando las carpetas de adentro, y asi Windows no deja: se pasan de a una
                    new.mkdir()
            for item in list(old.iterdir()):
                if not (new / item.name).exists():
                    with contextlib.suppress(OSError):
                        item.rename(new / item.name)
            old.rmdir()  # si quedo algo, no se borra


def moved_video(path: str, videos: Path | None = None) -> str:
    """Donde esta ahora un video que estaba en una carpeta de antes. Si no se mudo, el mismo lugar."""
    videos = videos or videos_home()
    for old in (videos / n for n in OLD_NAMES):
        if os.path.normcase(path).startswith(os.path.normcase(str(old)) + os.sep) and not os.path.exists(path):
            now = str(videos / NAME) + path[len(str(old)):]
            if os.path.exists(now):
                return now
    return path


# ------------------------------------------------------------------ accesos directos
CLSID_LINK, IID_LINK, IID_FILE = (uuid.UUID(f"{x}-0000-0000-c000-000000000046") for x in ("00021401", "000214f9", "0000010b"))
# Lugar de cada funcion en las tablas de IShellLinkW y de IPersistFile
GET_PATH, SET_TITLE, GET_FOLDER, SET_FOLDER, GET_ARGUMENTS, SET_ARGUMENTS, GET_ICON, SET_ICON, SET_PATH = 3, 7, 8, 9, 10, 11, 16, 17, 20
FILE_LOAD, FILE_SAVE = 5, 6


class Shortcut:
    """Un acceso directo de Windows: que abre (`path` y `arguments`), en que carpeta (`folder`) y con que icono."""

    def __init__(self, lnk: Path) -> None:
        import visor  # noqa: PLC0415  (de ahi salen las funciones para hablarle a Windows)

        self.lnk, self._method, ole32 = lnk, visor._method, ctypes.windll.ole32
        ole32.CoInitializeEx(None, 2)
        link, file = ctypes.c_void_p(), ctypes.c_void_p()
        ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_char_p, ctypes.c_void_p)(
            ("CoCreateInstance", ole32))(CLSID_LINK.bytes_le, None, 1, IID_LINK.bytes_le, ctypes.byref(link))
        self._method(link.value, 0, ctypes.c_char_p, ctypes.c_void_p)(IID_FILE.bytes_le, ctypes.byref(file))
        self._link, self._file = link.value, file.value
        self._release = lambda: [visor._reference(x, False) for x in (self._file, self._link)]
        if lnk.is_file():
            self._method(self._file, FILE_LOAD, ctypes.c_wchar_p, ctypes.c_ulong)(str(lnk), 0)
        text, number = ctypes.create_unicode_buffer(2048), ctypes.c_int()
        self._method(self._link, GET_PATH, ctypes.c_wchar_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong)(text, 2048, None, 4)  # tal cual esta escrito
        self.path = text.value
        self._method(self._link, GET_FOLDER, ctypes.c_wchar_p, ctypes.c_int)(text, 2048)
        self.folder = text.value
        self._method(self._link, GET_ARGUMENTS, ctypes.c_wchar_p, ctypes.c_int)(text, 2048)
        self.arguments = text.value
        self._method(self._link, GET_ICON, ctypes.c_wchar_p, ctypes.c_int, ctypes.c_void_p)(text, 2048, ctypes.byref(number))
        self.icon = text.value

    def save(self) -> None:
        for place, value in ((SET_PATH, self.path), (SET_FOLDER, self.folder), (SET_ARGUMENTS, self.arguments), (SET_TITLE, NAME)):
            self._method(self._link, place, ctypes.c_wchar_p)(value)
        self._method(self._link, SET_ICON, ctypes.c_wchar_p, ctypes.c_int)(self.icon, 0)
        self._method(self._file, FILE_SAVE, ctypes.c_wchar_p, ctypes.c_int)(str(self.lnk), 1)

    def close(self) -> None:
        self._release()


def shortcut_folders() -> list[Path]:
    """El Escritorio, el menu Inicio y lo que este anclado en la barra de tareas."""
    import winreg  # noqa: PLC0415

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as shell:
        found = [Path(os.path.expandvars(winreg.QueryValueEx(shell, n)[0])) for n in ("Desktop", "Programs")]
    pinned = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Internet Explorer" / "Quick Launch" / "User Pinned"
    return found + [pinned / "TaskBar", pinned / "StartMenu"]


def our_shortcuts(homes: list[Path], folders: list[Path]):
    """Los que abren Zimu Stream desde alguna de esas carpetas. Los demas no se tocan."""
    inside = [os.path.normcase(str(h)) + "\\" for h in homes]
    for folder in folders:
        for lnk in sorted(folder.glob("*.lnk")):
            try:
                link = Shortcut(lnk)
            except OSError:
                continue
            if any(h in os.path.normcase(f"{link.path} {link.arguments}") for h in inside):
                yield link
            link.close()


def fix_shortcuts(here: Path, before: Path, folders: list[Path]) -> None:
    new = lambda text: re.sub(re.escape(str(before)) + r"(?=\\|\"|$)", lambda _m: str(here), text, flags=re.I)
    for link in our_shortcuts([here, before], folders):
        link.path, link.folder, link.arguments = (new(x) for x in (link.path, link.folder, link.arguments))
        link.path = re.sub(r"\\Chino-TV\.bat$", r"\\Zimu-Stream.bat", link.path, flags=re.I)
        link.icon = str(here / ICON)
        link.save()
        if link.lnk.stem in OLD_NAMES and "User Pinned" not in link.lnk.parts:  # a los anclados, Windows los busca por ese nombre
            target = link.lnk.with_name(f"{NAME}.lnk")
            link.lnk.unlink() if target.exists() else link.lnk.rename(target)


# ------------------------------------------------------------------ lo que se anota en Windows
def _read(path: str) -> dict:
    import winreg  # noqa: PLC0415

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
            return {n: v for n, v, _kind in (winreg.EnumValue(key, i) for i in range(winreg.QueryInfoKey(key)[1]))}
    except OSError:
        return {}


def _write(path: str, values: dict) -> None:
    import winreg  # noqa: PLC0415

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, path) as key:
        for name, value in values.items():
            if value is None:
                with contextlib.suppress(OSError):
                    winreg.DeleteValue(key, name)
            else:
                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD if isinstance(value, int) else winreg.REG_SZ, value)


def _delete(path: str) -> None:
    import winreg  # noqa: PLC0415

    with contextlib.suppress(OSError):
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)


def programs_folder() -> Path:
    if not WINDOWS:
        return linux.data_home()
    return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")


def is_installed(here: Path, programs: Path | None = None) -> bool:
    """Si es la copia que puso el instalador: esa carpeta es toda nuestra. Una descomprimida a mano puede estar entre otras cosas."""
    return here.parent == (programs or programs_folder()) and here.name in (ID, OLD_ID) and not (here / ".git").exists()


def python_of(here: Path) -> str:
    return str(here / "venv" / "Scripts" / "pythonw.exe")


def command(here: Path, *arguments: str) -> str:
    return " ".join([f'"{python_of(here)}"', f'"{here / "panel_control.py"}"', *arguments])


def register_app_name(here: Path, app_id: str = APP_ID, hive: str = "Software") -> None:
    """Sin este nombre anotado, Windows encabeza las notificaciones con el identificador («ZimuStream.App»)."""
    _write(f"{hive}\\{APP_NAMES}\\{app_id}", {"DisplayName": NAME, "IconUri": str(here / ICON)})


def _list_program(here: Path, version: str, hive: str) -> None:
    _write(f"{hive}\\{UNINSTALL}\\{ID}", {
        "DisplayName": NAME, "Publisher": NAME, "DisplayVersion": version, "InstallLocation": str(here), "DisplayIcon": str(here / ICON),
        "UninstallString": command(here, "--uninstall"), "URLInfoAbout": "https://zimu.stream/", "NoModify": 1, "NoRepair": 1,
    })


def catch_up(here: Path, version: str, folders: list[Path] | None = None, hive: str = "Software") -> str:
    """Pasa a los nombres de ahora lo que esta instalacion haya anotado con los de antes, tambien si recien cambio de carpeta. Se puede
    llamar siempre: si ya esta todo bien, no toca nada. Devuelve como se llamaba, si recien toma el nombre nuevo."""
    if not WINDOWS:
        if is_installed(here):
            linux.add_to_menu(here)
        return ""
    for entry in (OLD_ID, ID):
        noted = _read(f"{hive}\\{UNINSTALL}\\{entry}")
        before = Path(noted.get("InstallLocation") or ".")
        moved = before.parent == here.parent and {before.name, here.name} == {OLD_ID, ID} and not before.exists()
        if noted and (before == here or moved):
            break
    else:
        return ""  # no es la copia instalada
    name = noted.get("DisplayName", "")
    if entry == ID and name == NAME and not moved and noted.get("DisplayIcon") == str(here / ICON):
        return ""
    with contextlib.suppress(OSError):
        fix_shortcuts(here, before, shortcut_folders() if folders is None else folders)
        if folders is None:
            ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, 0, None, None)  # que la barra de tareas y el Escritorio vuelvan a leer el icono
    run = _read(f"{hive}\\{RUN}")
    if run.get(ID) or run.get(OLD_ID):
        _write(f"{hive}\\{RUN}", {ID: command(here, "--minimized"), OLD_ID: None})
    with contextlib.suppress(OSError):
        venv = here / "venv" / "pyvenv.cfg"
        venv.write_text(venv.read_text(encoding="utf-8").replace(str(before), str(here)), encoding="utf-8")
    for file in OLD_FILES:
        with contextlib.suppress(OSError):
            (here / file).unlink(missing_ok=True)
    _list_program(here, version, hive)
    _delete(f"{hive}\\{UNINSTALL}\\{OLD_ID}")  # al final: mientras este, falta algo
    _delete(f"{hive}\\{APP_NAMES}\\{OLD_APP_ID}")
    return name if name in OLD_NAMES else ""


def install(here: Path, version: str, folders: list[Path] | None = None, hive: str = "Software", programs: Path | None = None) -> None:
    """Lo ultimo que hace el instalador."""
    if not WINDOWS:
        linux.add_to_menu(here)
        conf = {}
        with contextlib.suppress(OSError, ValueError):
            conf = json.loads((here / "config.json").read_text(encoding="utf-8"))
        if is_installed(here) and conf.get("inicio_automatico") is not False:
            linux.set_autostart_enabled(True, here=here)
        return
    catch_up(here, version, folders, hive)
    for folder in (shortcut_folders() if folders is None else folders)[:2]:
        folder.mkdir(parents=True, exist_ok=True)
        link = Shortcut(folder / f"{NAME}.lnk")
        link.path, link.arguments, link.folder, link.icon = python_of(here), f'"{here / "panel_control.py"}"', str(here), str(here / ICON)
        link.save()
        link.close()
    if not is_installed(here, programs):
        return
    _list_program(here, version, hive)
    conf = {}
    with contextlib.suppress(OSError, ValueError):
        conf = json.loads((here / "config.json").read_text(encoding="utf-8"))
    if conf.get("inicio_automatico") is not False:
        _write(f"{hive}\\{RUN}", {ID: command(here, "--minimized")})


def forget(here: Path, titles: dict[str, str], safe: Path, folders: list[Path] | None = None, hive: str = "Software") -> None:
    """Saca de la computadora todo lo de Zimu Stream y pone en `safe` los videos que haya adentro del programa. Su carpeta la borra quien llama."""
    inside = here / "youtube" / "videos"
    if inside.is_dir():
        for file in [f for f in inside.iterdir() if f.is_file()]:
            title = re.sub(r'[<>:"/\\|?*\x00-\x1f\s]+', " ", titles.get(file.stem) or file.stem).strip(" .")[:120] or file.stem
            target = safe / f"{title}{file.suffix}"
            safe.mkdir(parents=True, exist_ok=True)
            shutil.move(file, target if not target.exists() else safe / f"{title} ({file.stem}){file.suffix}")
    if not WINDOWS:
        linux.remove_from_menu()
        return
    for link in our_shortcuts([here], shortcut_folders()[:2] if folders is None else folders):
        link.lnk.unlink(missing_ok=True)
    _write(f"{hive}\\{RUN}", {ID: None})
    for key in (f"{UNINSTALL}\\{ID}", f"{APP_NAMES}\\{APP_ID}"):
        _delete(f"{hive}\\{key}")


if __name__ == "__main__":
    import actualizador

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    install(Path(__file__).resolve().parent, actualizador.installed_version(Path(__file__).resolve().parent))
    print(f"[OK] {NAME} quedó en el Escritorio y en el Menú Inicio.")
