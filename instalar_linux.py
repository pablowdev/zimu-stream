"""
Instala Zimu Stream en Linux: en la carpeta personal del usuario y sin permisos de administrador.

    instalar_linux.py --desde PAQUETE --en CARPETA    lo corre Zimu-Stream-Linux.sh, con el Python que acaba de bajar
    instalar_linux.py --completar                     lo corre el actualizador, cuando una version nueva necesita algo mas

Se puede repetir las veces que haga falta: lo que ya esta bien no se baja de nuevo, y los videos y la configuracion no se tocan.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import actualizador  # noqa: E402
import instalado  # noqa: E402
import linux  # noqa: E402

FFMPEG = "https://github.com/BtbN/FFmpeg-Builds/releases/download/autobuild-2026-11-30-12-45/ffmpeg-n9.1-7-gb19b76de55-{}-gpl-9.1.tar.xz"
CLOUDFLARED = "https://github.com/cloudflare/cloudflared/releases/download/2026.12.2/cloudflared-linux-{}"
# Los programas que en Windows instala winget. Siempre estas versiones, comprobadas: {procesador: {programa: (direccion, sha256)}}
TOOLS = {
    "x86_64": {
        "ffmpeg": (FFMPEG.format("linux64"), "1baa4ab43583a6c9882e7c7e61ed3bf16f8f09254c9a4265d616c30fe1fdf173"),
        "cloudflared": (CLOUDFLARED.format("amd64"), "758796d8fdea3c095a6899865e50a7a80b99d12d63a6e0e881ac14dcb1da51c2"),
    },
    "aarch64": {
        "ffmpeg": (FFMPEG.format("linuxarm64"), "4d1269102e02fc809d6564c8c914b955e8210c7cda4a0ae6abaa8601a6388c0f"),
        "cloudflared": (CLOUDFLARED.format("arm64"), "4dcab96c353485a9b7f3919c2762f2875560553469460c821a696b6f16e2d947"),
    },
}
ARGOS_INDEX = "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
ARGOS_PAIRS = (("zh", "en"), ("en", "es"))
MAX_BYTES = 400_000_000
WAITS_S = (3, 12)  # antes de volver a probar una bajada que se corto

TEXTS = {
    "es": {
        "packages": "[3/5] Instalando los componentes (puede tardar unos minutos)...",
        "tools": "[4/5] Bajando lo que hace falta para los videos y la traducción...",
        "menu": "[5/5] Agregando Zimu Stream al menú de aplicaciones...",
        "ready": "\n¡Listo! Zimu Stream ya está en tu menú de aplicaciones.\nPara desinstalarlo: clic derecho en su ícono > Desinstalar.",
        "no_screen": "\n¡Listo! Zimu Stream está andando. Abrilo en http://127.0.0.1:7010/app/",
        "no_packages": "No pude bajar los componentes. Fijate si tenés internet y volvé a probar. El detalle está en {}",
        "without": "No pude bajar {}. Zimu Stream anda igual, pero sin {}. Para completarlo, volvé a pasar el instalador.",
        "ffmpeg": "la conversión de videos", "cloudflared": "la conexión del celular",
        "no_internet": "No pude bajar todo. Fijate si tenés internet y volvé a pasar el instalador: sigue desde donde quedó.",
    },
    "en": {
        "packages": "[3/5] Installing the components (this can take a few minutes)...",
        "tools": "[4/5] Downloading what videos and translation need...",
        "menu": "[5/5] Adding Zimu Stream to your applications menu...",
        "ready": "\nDone! Zimu Stream is in your applications menu.\nTo uninstall it: right-click its icon > Uninstall.",
        "no_screen": "\nDone! Zimu Stream is running. Open it at http://127.0.0.1:7010/app/",
        "no_packages": "Could not download the components. Check your internet connection and try again. Details are in {}",
        "without": "Could not download {}. Zimu Stream works anyway, but without {}. Run the installer again to complete it.",
        "ffmpeg": "video conversion", "cloudflared": "the phone connection",
        "no_internet": "Could not download everything. Check your internet connection and run the installer again: it continues where it left off.",
    },
}
TEXT = TEXTS[linux.language()]
LOG = "instalacion.log"


def say(text: str) -> None:
    print(text, flush=True)


# ------------------------------------------------------------------ lo que se baja
def fetch(url: str, limit: int, sha256: str = "") -> bytes:
    """Lo prueba un par de veces mas antes de rendirse. Por que no pudo queda anotado en instalacion.log."""
    for wait in (*WAITS_S, None):
        try:
            return actualizador._download(url, limit, sha256)
        except (OSError, ValueError) as exc:  # los errores de requests son OSError
            with contextlib.suppress(OSError), open(HERE / LOG, "a", encoding="utf-8") as out:
                out.write(f"{url}: {exc}\n")
            if wait is None:
                raise
        time.sleep(wait)
    raise AssertionError


def tools_noted(here: Path) -> dict:
    with contextlib.suppress(OSError, ValueError):
        noted = json.loads((here / "herramientas" / "versiones.json").read_text(encoding="utf-8"))
        return noted if isinstance(noted, dict) else {}
    return {}


def unpack_tool(name: str, data: bytes, folder: Path) -> None:
    """Deja el programa en la carpeta. Se escribe al lado y recien al final toma su nombre: puede estar en uso."""
    if name == "ffmpeg":
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            inside = {Path(m.name).name: tar.extractfile(m).read() for m in tar if m.isfile() and Path(m.name).parent.name == "bin"}
        files = {n: inside[n] for n in ("ffmpeg", "ffprobe")}
    else:
        files = {name: data}
    folder.mkdir(parents=True, exist_ok=True)
    for file, content in files.items():
        new = folder / f"{file}.nuevo"
        new.write_bytes(content)
        new.chmod(0o755)
        new.replace(folder / file)


def get_tools(here: Path) -> list[str]:
    """Baja los programas que falten o hayan cambiado. Devuelve los que no se pudo."""
    folder, noted, failed = here / "herramientas", tools_noted(here), []
    for name, (url, sha256) in TOOLS.get(platform.machine(), {}).items():
        if noted.get(name) == sha256 and (folder / name).is_file():
            continue
        try:
            unpack_tool(name, fetch(url, MAX_BYTES, sha256), folder)
        except (OSError, ValueError, KeyError, tarfile.TarError):
            failed.append(name)
            continue
        noted[name] = sha256
        (folder / "versiones.json").write_text(json.dumps(noted), encoding="utf-8")
    return failed


def get_quick_translation(folder: Path) -> bool:
    """Los modelos de Argos, para tener una traduccion enseguida mientras se prepara la buena. Va de chino a ingles y de ahi a español."""
    have = set()
    for noted in folder.glob("*/metadata.json"):
        with contextlib.suppress(OSError, ValueError):
            meta = json.loads(noted.read_text(encoding="utf-8"))
            have.add((meta.get("from_code"), meta.get("to_code")))
    missing = [pair for pair in ARGOS_PAIRS if pair not in have]
    if not missing:
        return True
    try:
        index = json.loads(fetch(ARGOS_INDEX, 10_000_000))
        folder.mkdir(parents=True, exist_ok=True)
        for pair in missing:
            package = next(x for x in index if (x.get("from_code"), x.get("to_code")) == pair and x.get("links"))
            with zipfile.ZipFile(io.BytesIO(fetch(package["links"][0], MAX_BYTES))) as z:
                z.extractall(folder)
    except (OSError, ValueError, StopIteration, zipfile.BadZipFile):
        return False
    return True


def complete(here: Path) -> None:
    """Todo lo que Zimu Stream necesita ademas de sus archivos. Lo corre el Python de `venv`."""
    say(TEXT["packages"])
    log = here / LOG
    with open(log, "wb") as out:
        done = subprocess.run([str(actualizador.python_of(here)), "-m", "pip", "install", "--disable-pip-version-check", "--no-input", "--prefer-binary",
                               "-r", str(here / "requirements-linux.txt")], cwd=str(here), stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
    if done.returncode:
        raise SystemExit(TEXT["no_packages"].format(log))
    importlib.invalidate_caches()  # recien ahora esta requests
    say(TEXT["tools"])
    without = get_tools(here)
    if not get_quick_translation(here / "models" / "argos"):  # sin esto no hay subtitulos
        raise SystemExit(TEXT["no_internet"])
    for name in without:
        say(TEXT["without"].format(name, TEXT[name]))


# ------------------------------------------------------------------ la instalacion
def environment(dest: Path) -> None:
    """El Python de Zimu Stream, aparte del que tenga el sistema."""
    with contextlib.suppress(OSError):
        now = re.search(r"^version\s*=\s*(\d+\.\d+)", (dest / "venv" / "pyvenv.cfg").read_text(encoding="utf-8"), re.M)
        if now and now[1] == "{}.{}".format(*sys.version_info) and actualizador.python_of(dest).exists():
            return
    subprocess.run([sys.executable, "-I", "-m", "venv", "--clear", str(dest / "venv")], check=True, stdin=subprocess.DEVNULL)


def copy_program(source: Path, dest: Path) -> None:
    files = sorted((f.relative_to(source) for f in source.rglob("*") if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".bat"),
                   key=lambda rel: (rel.name == "server.py", str(rel)))
    actualizador._copy_all([f for f in files if str(f) not in actualizador.NEVER_TOUCH], source, dest)


def install(source: Path, dest: Path, launch: bool = True) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    dest.chmod(0o700)  # config.json guarda las claves con las que entran el celular y la tele
    actualizador.close_programs(dest)
    copy_program(source, dest)
    environment(dest)
    python = str(actualizador.python_of(dest))
    if subprocess.run([python, str(dest / "instalar_linux.py"), "--completar"], cwd=str(dest), stdin=subprocess.DEVNULL).returncode:
        raise SystemExit(1)
    say(TEXT["menu"])
    instalado.install(dest, actualizador.installed_version(dest))
    if launch:
        subprocess.Popen([python, str(dest / actualizador.PROGRAM)], cwd=str(dest), **actualizador.APART)
    say(TEXT["ready" if linux.has_screen() else "no_screen"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--desde", type=Path)
    parser.add_argument("--en", type=Path)
    parser.add_argument("--sin-abrir", action="store_true")
    parser.add_argument("--completar", action="store_true")
    args = parser.parse_args(argv)
    if args.completar:
        complete(HERE)
    elif args.desde and args.en:
        install(args.desde.resolve(), args.en.resolve(), launch=not args.sin_abrir)
    else:
        parser.error("falta --desde y --en, o --completar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
