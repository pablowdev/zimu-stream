"""
Actualizacion automatica de Zimu Stream en la computadora (Windows y Linux: el paquete es el mismo).

La ventana mira cada tanto cual es la ultima version publicada, la baja y comprueba que sea autentica. Cuando nadie la esta
usando se cierra y deja trabajando una copia de este archivo, que cambia los programas y la vuelve a abrir. Si la version
nueva no arranca, pone de vuelta la anterior. No toca config.json ni los videos.

Del mismo modo le cambia el nombre a la carpeta del programa en las PC que lo instalaron cuando se llamaba de otra manera.

Cada version va firmada con una clave que no esta en GitHub: con entrar a esa cuenta no alcanza para mandarle un programa a
las PC de los demas. Las versiones las arma instalador/publicar_version.py.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import ctypes
import hashlib
import hmac
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import zipfile
from ctypes import wintypes
from pathlib import Path

SITE_URL = "https://zimu.stream/"  # la pagina de descarga. Si cambia, test_distribucion dice donde mas esta
MANIFEST_URL = "https://github.com/pablowdev/zimu-stream/releases/latest/download/version.json"
PUBLIC_KEY = int(  # RSA de 3072 bits, exponente 65537
    "B8D5D1CFEF0FCE24F873808069E014C01BD102D37E009F6C48658493A94A0132D00D94BDE6647185C0CD417B7EDB61FC"
    "00B63E63B90B2BA932FC467066852A31C7392B5EE122CFDC97E55CFC867E694D080A8FDE0C9B68F41BF7E64545467557"
    "C3979B8300222062A057B826649407F9E74CAD33F85FA49B0462B907A0B6377E8952A7946CCCCC7DF42A783BB3E4C677"
    "1FF6C86203B7F7DAFC991F2ED1E879E9758B1B9AAD6B64C9789F754FE1175FEBA5101CB062D6F8742970DC60004AF7AD"
    "7AF9173CADF389D51F6C30F01CC57C0622DB5E3CD8079ED0CBF0734BCB16AE8E61F545B2E195168B3678707079251429"
    "CF8FC454178B9B5A6D5BFB32C0F52FDC8F5E2DC7EAF467650864BC619F76AC7FFD2B391137AE1AC755159E8EC5CD8C53"
    "05E8FD843F96B63F6F1DF9F50CCF8F1561D36EE08B852623FFFA6853E0824F28B210692A53347150A71E8B86442D6C6B"
    "5470BF632A38A2AAD9A9F9FBA4E0F49B36FE1692C72AF624BBABBC91CF53C77358F60DEE74DE4FA31B24D015D44889ED",
    16,
)
NEVER_TOUCH = {"config.json", "LEEME-PRIMERO.txt"}  # lo mismo que saltea el instalador
MAX_TRIES = 2
RETRY_WAIT_S = 6 * 3600  # entre un intento que fallo y el siguiente
START_WAIT_S = 180  # con la PC recien prendida el servidor puede tardar en contestar
MOVE_RETRY_S = 24 * 3600  # si la carpeta del programa estaba en uso y no se le pudo cambiar el nombre
CLOSED_WAIT_S = 20  # si la que se abrio se cerro enseguida: puede que el usuario haya abierto otra justo antes
REG_UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\ZimuStream"
WINDOWS = os.name == "nt"
PROGRAM = "panel_control.py" if WINDOWS else "programa_linux.py"  # lo que se abre
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
# Para lo que tiene que seguir andando cuando se cierra quien lo abrio
APART = {"creationflags": NO_WINDOW} if WINDOWS else {"start_new_session": True, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
                                                      "stderr": subprocess.DEVNULL}


def python_of(folder: Path, window: bool = False) -> Path:
    """El Python que trae una instalacion. En Windows, el de las ventanas es otro: el comun abre tambien una negra."""
    if WINDOWS:
        return folder / "venv" / "Scripts" / ("pythonw.exe" if window else "python.exe")
    return folder / "venv" / "bin" / "python"


# ------------------------------------------------------------------ que version hay y cual es autentica
def version_key(text: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", text or ""))


def installed_version(folder: Path) -> str:
    try:
        m = re.search(r'^VERSION = "([\d.]+)"', (folder / "server.py").read_text(encoding="utf-8"), re.M)
    except OSError:
        return ""
    return m.group(1) if m else ""


def signature_ok(data: bytes, signature: bytes, key: int | None = None) -> bool:
    """RSA PKCS#1 v1.5 con SHA-256: arma lo que tendria que dar y lo compara entero, sin interpretar nada de lo que llega."""
    key = key or PUBLIC_KEY
    size = (key.bit_length() + 7) // 8
    if len(signature) != size:
        return False
    info = bytes.fromhex("3031300d060960864801650304020105000420") + hashlib.sha256(data).digest()
    expected = b"\0\1" + b"\xff" * (size - len(info) - 3) + b"\0" + info
    return hmac.compare_digest(pow(int.from_bytes(signature, "big"), 65537, key).to_bytes(size, "big"), expected)


def read_manifest(raw: bytes) -> dict:
    """Lo publicado es {"datos": "<json>", "firma": "<base64>"}: se firma el texto tal cual, asi no importa como se escriba."""
    envelope = json.loads(raw)
    data = envelope["datos"].encode("utf-8")
    if not signature_ok(data, base64.b64decode(envelope["firma"])):
        raise ValueError("la firma de la version publicada no es la de Zimu Stream")
    return json.loads(data)


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_json(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def note(work: Path, text: str) -> None:
    try:
        work.mkdir(parents=True, exist_ok=True)
        with open(work / "actualizacion.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}\n")
    except OSError:
        pass


# ------------------------------------------------------------------ buscar, bajar y dejar lista
def enabled(folder: Path, conf: dict) -> bool:
    """En una carpeta de trabajo (git) no: ahi los cambios los pasa equipo.cmd."""
    return conf.get("actualizaciones") is not False and not (folder / ".git").exists()


def ready_version(folder: Path, work: Path) -> str | None:
    """La version que ya esta bajada y comprobada, si todavia hace falta y no fallo antes."""
    version = str(_read_json(work / "lista.json").get("version") or "")
    if not version or version_key(version) <= version_key(installed_version(folder)) or _gave_up(work, version):
        return None
    return version if installed_version(work / "nueva") == version else None


def _gave_up(work: Path, version: str) -> bool:
    failed = _read_json(work / "fallo.json")
    if failed.get("version") != version:
        return False
    return int(failed.get("veces") or 0) >= MAX_TRIES or time.time() - float(failed.get("cuando") or 0) < RETRY_WAIT_S


def _download(url: str, limit: int, sha256: str = "") -> bytes:
    import requests  # noqa: PLC0415  (trae sus propios certificados: los de Windows pueden faltar en una PC nueva)

    with requests.get(url, headers={"User-Agent": "ZimuStream"}, timeout=30, stream=True) as r:
        r.raise_for_status()
        data = bytearray()
        for chunk in r.iter_content(65536):
            data += chunk
            if len(data) > limit:
                raise ValueError("lo que se bajo es mas grande de lo que tendria que ser")
    if sha256 and hashlib.sha256(data).hexdigest() != sha256:
        raise ValueError("lo que se bajo no es lo que se publico")
    return bytes(data)


def unpack(package: Path, target: Path, version: str) -> None:
    """Descomprime en una carpeta aparte y comprueba que este completa, antes de tocar nada de lo instalado."""
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    root = target.resolve()
    with zipfile.ZipFile(package) as z:
        for item in z.infolist():
            name = item.filename.replace("\\", "/")
            if not name or name.endswith("/") or name in NEVER_TOUCH:
                continue
            dest = (root / name).resolve()
            if not dest.is_relative_to(root):
                raise ValueError(f"nombre invalido en el paquete: {name}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(item))
    if installed_version(target) != version or not (target / PROGRAM).is_file():
        raise ValueError("el paquete no es de la version que dice")
    for f in target.rglob("*.py"):
        compile(f.read_bytes(), str(f), "exec")


def prepare_update(folder: Path, work: Path) -> str | None:
    """Si hay una version mas nueva la deja lista para instalar y dice cual es. Sin internet, tira el error de requests."""
    info = read_manifest(_download(MANIFEST_URL, 100_000))
    version, package = str(info["version"]), info["pc"]
    if ready_version(folder, work) == version:
        return version
    (work / "lista.json").unlink(missing_ok=True)  # la que estaba lista ya no es la ultima: pudo haberse retirado
    if version_key(version) <= version_key(installed_version(folder)) or _gave_up(work, version):
        return None
    work.mkdir(parents=True, exist_ok=True)
    zip_path = work / "paquete.zip"
    zip_path.write_bytes(_download(package["url"], int(package["bytes"]), package["sha256"]))
    unpack(zip_path, work / "nueva", version)
    zip_path.unlink()
    _write_json(work / "lista.json", {"version": version})
    note(work, f"lista para instalar: {version}")
    return version


# ------------------------------------------------------------------ cerrar programas
# taskkill /T hace lo mismo, pero en algunas PC tarda 8 segundos cada vez
class _Entry(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD), ("heap", ctypes.c_size_t),
                ("module", wintypes.DWORD), ("threads", wintypes.DWORD), ("parent", wintypes.DWORD), ("priority", wintypes.LONG),
                ("flags", wintypes.DWORD), ("exe", wintypes.WCHAR * 260)]


def _kernel32() -> ctypes.WinDLL:
    k = ctypes.WinDLL("kernel32")
    k.OpenProcess.restype = k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    for f in (k.CloseHandle, k.TerminateProcess, k.WaitForSingleObject, k.GetProcessTimes, k.QueryFullProcessImageNameW,
              k.Process32FirstW, k.Process32NextW):
        f.argtypes = [wintypes.HANDLE] + {"TerminateProcess": [wintypes.UINT], "WaitForSingleObject": [wintypes.DWORD],
                                          "GetProcessTimes": [ctypes.c_void_p] * 4, "Process32FirstW": [ctypes.c_void_p],
                                          "Process32NextW": [ctypes.c_void_p],
                                          "QueryFullProcessImageNameW": [wintypes.DWORD, wintypes.LPWSTR, ctypes.c_void_p]}.get(f.__name__, [])
    return k


def _look(pid: int) -> tuple[str, int, int] | None:
    """En Linux: como esta un programa, quien lo abrio y cuando. None si ya no existe."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text(errors="replace").rpartition(")")[2].split()
    except OSError:
        return None
    return fields[0], int(fields[1]), int(fields[19])


def _wait_exit(pid: int, timeout_s: float) -> bool:
    if not WINDOWS:
        limit = time.monotonic() + timeout_s
        while (seen := _look(pid)) and seen[0] not in "ZX":  # Z: ya termino, falta que lo sepa quien lo abrio
            if time.monotonic() > limit:
                return False
            time.sleep(0.05)
        return True
    k = _kernel32()
    handle = k.OpenProcess(0x100000, False, pid)  # SYNCHRONIZE
    if not handle:
        return True
    try:
        return k.WaitForSingleObject(handle, int(timeout_s * 1000)) == 0
    finally:
        k.CloseHandle(handle)


def _parents() -> dict[int, int]:
    """El numero de cada programa abierto y el del que lo abrio."""
    if not WINDOWS:
        return {pid: seen[1] for pid in (int(p.name) for p in Path("/proc").iterdir() if p.name.isdigit()) if (seen := _look(pid))}
    k, entry, found = _kernel32(), _Entry(size=ctypes.sizeof(_Entry)), {}
    snapshot = k.CreateToolhelp32Snapshot(2, 0)
    more = k.Process32FirstW(snapshot, ctypes.byref(entry))
    while more:
        found[entry.pid] = entry.parent
        more = k.Process32NextW(snapshot, ctypes.byref(entry))
    k.CloseHandle(snapshot)
    return found


def close_tree(pid: int) -> None:
    """Cierra un programa y todos los que haya abierto."""
    parents, pending = _parents(), [(pid, 0)]
    while pending and not WINDOWS:
        current, opener_born = pending.pop()
        seen = _look(current)
        if seen and seen[2] >= opener_born:  # los numeros se reusan: uno mas viejo que quien lo habria abierto es otro programa
            with contextlib.suppress(OSError):
                os.kill(current, signal.SIGKILL)
            _wait_exit(current, 3)
            pending += [(child, seen[2]) for child, parent in parents.items() if parent == current and child != current]
    k = _kernel32() if WINDOWS else None
    while pending:
        current, opener_born = pending.pop()
        handle = k.OpenProcess(0x101001, False, current)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION | TERMINATE
        if not handle:
            continue
        times = (ctypes.c_ulonglong * 4)()
        k.GetProcessTimes(handle, *(ctypes.byref(times, 8 * i) for i in range(4)))
        if times[0] >= opener_born:  # Windows reusa los numeros: uno mas viejo que quien lo habria abierto es otro programa
            k.TerminateProcess(handle, 1)
            k.WaitForSingleObject(handle, 3000)
            pending += [(child, times[0]) for child, parent in parents.items() if parent == current and child != current]
        k.CloseHandle(handle)


def _program_of(pid: int) -> Path | None:
    """El archivo de un programa abierto, si se puede saber."""
    if not WINDOWS:
        try:
            return Path(os.readlink(f"/proc/{pid}/exe"))
        except OSError:  # ya se cerro, o es de otro usuario
            return None
    k = _kernel32()
    handle = k.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
    if not handle:
        return None
    name, size = ctypes.create_unicode_buffer(1024), wintypes.DWORD(1024)
    known = k.QueryFullProcessImageNameW(handle, 0, name, ctypes.byref(size))
    k.CloseHandle(handle)
    return Path(name.value) if known else None


def close_programs(folder: Path) -> None:
    """Cierra lo que haya quedado abierto de esta instalacion: si no, el servidor viejo seguiria atendiendo."""
    root, mine = folder.resolve(), {os.getpid(), os.getppid()}
    for pid in _parents():
        program = None if pid in mine else _program_of(pid)
        if program and program.is_relative_to(root):
            close_tree(pid)


# ------------------------------------------------------------------ cambiar los programas
def new_home(folder: Path, work: Path) -> Path | None:
    """La carpeta con el nombre de ahora, si esta instalacion todavia esta en la de antes. Si no se pudo cambiar, se prueba otro dia."""
    import instalado  # noqa: PLC0415  (el ayudante trabaja solo, sin los demas archivos)

    target, tried = folder.with_name(instalado.ID), work / "mudanza.txt"
    if folder.name != instalado.OLD_ID or not instalado.is_installed(folder) or target.exists():
        return None
    return None if tried.is_file() and time.time() - tried.stat().st_mtime < MOVE_RETRY_S else target


def launch(folder: Path, work: Path, minimized: bool, target: Path | None = None) -> bool:
    """Deja trabajando al que cambia los programas o, con `target`, el nombre de la carpeta. Quien llama tiene que cerrarse enseguida
    si devuelve True."""
    python, place, more = sys.executable, work, ["--minimized"] if minimized else []
    try:
        if target:  # con otro Python y desde otro lado: lo que esta adentro de la carpeta no deja cambiarle el nombre
            work.mkdir(parents=True, exist_ok=True)
            (work / "mudanza.txt").write_text(time.strftime("%Y-%m-%d %H:%M"), encoding="utf-8")
            python, place = getattr(sys, "_base_executable", sys.executable), Path(tempfile.mkdtemp(prefix="zimu-"))
            more += ["--move-to", str(target)]
        started = place / "aplicando.txt"
        started.unlink(missing_ok=True)
        script = place / "aplicar.py"
        shutil.copyfile(__file__, script)
        cmd = [python, "-I", str(script), "--folder", str(folder), "--work", str(place), "--pid", str(os.getpid())]
        proc = subprocess.Popen(cmd + more, cwd=str(place), close_fds=True, **APART)
    except OSError as exc:
        note(work, f"no pude empezar: {exc}")
        return False
    for _ in range(100):  # recien cuando se sabe que arranco: si no, se cerraria Zimu Stream y nadie lo volveria a abrir
        if started.is_file():
            return True
        if proc.poll() is not None:
            break
        time.sleep(0.1)
    note(work, "no pude empezar: el ayudante no arranco")
    return False


def report_started(work: Path, version: str) -> bool:
    """La ventana avisa que ya anda. Devuelve True si se abrio despues de cambiar de version."""
    mark = work / "en_curso.json"
    if _read_json(mark).get("version") != version:
        return False
    (work / "arranco.txt").write_text(version, encoding="utf-8")
    mark.unlink(missing_ok=True)
    return True


def _rename(src: Path, dst: Path) -> None:
    for left in range(20, -1, -1):
        try:
            os.replace(src, dst)
            return
        except PermissionError:  # el antivirus puede tenerlo abierto un momento
            if not left:
                raise
            time.sleep(0.25)


def _copy_all(files: list[Path], source: Path, target: Path) -> None:
    """Primero copia todo al lado y recien al final cambia los nombres: si se corta la luz, casi seguro queda una version entera."""
    pairs = [(target / rel, target / rel.parent / (rel.name + ".nuevo")) for rel in files]
    for rel, (dst, tmp) in zip(files, pairs):
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / rel, tmp)
    for dst, tmp in pairs:
        _rename(tmp, dst)


def _words(file: Path) -> list[bytes] | None:
    return file.read_bytes().split() if file.is_file() else None


def _open_panel(folder: Path, minimized: bool) -> subprocess.Popen:
    python = python_of(folder, window=True)
    cmd = [str(python) if python.is_file() else sys.executable, str(folder / PROGRAM)]
    return subprocess.Popen(cmd + (["--minimized"] if minimized else []), cwd=str(folder), close_fds=True, **APART)


def _install_packages(folder: Path) -> None:
    """Lo que la version nueva necesite y no este. En Linux tambien los programas que en Windows instala winget."""
    python = str(python_of(folder))
    cmd = [python, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-r", str(folder / "requirements.txt")]
    if not WINDOWS:
        cmd = [python, str(folder / "instalar_linux.py"), "--completar"]
    subprocess.run(cmd, check=True, timeout=1800, cwd=str(folder), creationflags=NO_WINDOW)


def _wait_start(work: Path, version: str, panel: subprocess.Popen | None) -> bool:
    limit = time.monotonic() + START_WAIT_S
    while time.monotonic() < limit:
        try:
            if (work / "arranco.txt").read_text(encoding="utf-8") == version:
                return True
        except OSError:
            pass
        if panel and panel.poll() is not None:
            limit = min(limit, time.monotonic() + CLOSED_WAIT_S)
            panel = None
        time.sleep(0.3)
    return False


def _set_windows_version(folder: Path, version: str) -> None:
    """El numero que muestra Windows en su lista de aplicaciones instaladas."""
    try:
        import winreg  # noqa: PLC0415

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_UNINSTALL, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
            if Path(winreg.QueryValueEx(key, "InstallLocation")[0]).resolve() == folder.resolve():
                winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, version)
    except (OSError, ImportError):
        pass


def apply(folder: Path, work: Path, pid: int, minimized: bool) -> bool:
    """Lo que hace el ayudante con la ventana ya cerrada. Pase lo que pase, al final Zimu Stream queda abierto."""
    version = ready_version(folder, work)
    if not version:
        return False
    (work / "aplicando.txt").write_text(str(pid), encoding="utf-8")
    if not _wait_exit(pid, 40):
        note(work, "la ventana no se cerro: no cambie nada")
        return False
    close_programs(folder)
    new, old, before = work / "nueva", work / "anterior", installed_version(folder)
    # server.py al final: ahi esta el numero de version, y si se corta la luz en el medio al volver se empieza de nuevo
    files = sorted((f.relative_to(new) for f in new.rglob("*") if f.is_file()), key=lambda rel: (rel.name == "server.py", str(rel)))
    try:
        shutil.rmtree(old, ignore_errors=True)
        existing = [rel for rel in files if (folder / rel).is_file()]
        _copy_all(existing, folder, old)
        (work / "arranco.txt").unlink(missing_ok=True)
        _write_json(work / "en_curso.json", {"version": version})
        needs = ["requirements.txt"] if WINDOWS else ["requirements.txt", "requirements-linux.txt", "instalar_linux.py"]
        same = all(_words(old / f) == _words(new / f) for f in needs)
        _copy_all(files, new, folder)
        if not same:  # casi nunca cambian
            _install_packages(folder)
        if not _wait_start(work, version, _open_panel(folder, minimized)):
            raise RuntimeError("la version nueva no arranco")
    except Exception as exc:  # noqa: BLE001
        close_programs(folder)
        note(work, f"vuelvo a la {before}: la {version} fallo ({exc})")
        failed = _read_json(work / "fallo.json")
        tries = int(failed.get("veces") or 0) + 1 if failed.get("version") == version else 1
        try:
            _copy_all([rel for rel in files if (old / rel).is_file()], old, folder)
            (work / "en_curso.json").unlink(missing_ok=True)
            _write_json(work / "fallo.json", {"version": version, "veces": tries, "cuando": time.time()})
        except OSError as other:
            note(work, f"no pude volver del todo: {other}")
        _open_panel(folder, minimized)
        return False
    _set_windows_version(folder, version)
    for name in ("en_curso.json", "lista.json", "arranco.txt", "fallo.json"):
        (work / name).unlink(missing_ok=True)
    shutil.rmtree(new, ignore_errors=True)
    note(work, f"instalada: {before} -> {version}")
    return True


CATCH_UP = "import panel_control as p; p.instalado.catch_up(p.HERE, p.actualizador.installed_version(p.HERE))"


def move(folder: Path, target: Path, work: Path, pid: int, minimized: bool) -> bool:
    """Le cambia el nombre a la carpeta del programa, con la ventana ya cerrada. Si algo la esta usando o desde ahi no anda, queda como
    estaba. Pase lo que pase, al final Zimu Stream queda abierto."""
    (work / "aplicando.txt").write_text(str(pid), encoding="utf-8")
    if not _wait_exit(pid, 40):
        return False
    close_programs(folder)
    where, why = folder, ""
    try:
        _rename(folder, target)
        where = target
        subprocess.run([str(python_of(target)), "-c", CATCH_UP], cwd=str(target), check=True, timeout=120,
                       capture_output=True, creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError) as exc:
        why = str(exc)
        if where == target:
            try:
                _rename(target, folder)
                where = folder
            except OSError as other:
                why += f" / {other}"
    note(where / "actualizacion", f"la carpeta ahora es {where.name}" if not why else f"la carpeta sigue siendo {where.name}: {why}")
    _open_panel(where, minimized)
    return where == target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--pid", type=int, required=True)
    parser.add_argument("--minimized", action="store_true")
    parser.add_argument("--move-to", type=Path)
    args = parser.parse_args(argv)
    if args.move_to:
        return 0 if move(args.folder, args.move_to, args.work, args.pid, args.minimized) else 1
    return 0 if apply(args.folder, args.work, args.pid, args.minimized) else 1


if __name__ == "__main__":
    sys.exit(main())
