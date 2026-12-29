#!/bin/sh
# Zimu Stream para Linux - https://zimu.stream/
#
#     curl -fsSL https://zimu.stream/linux | sh
#
# Se instala en tu carpeta personal, sin permisos de administrador. Para actualizarlo o repararlo, se corre de nuevo.
# It installs in your home folder, with no administrator rights. Run it again to update or repair it.
set -eu

VERSION="@VERSION@"
PACKAGE_URL="@URL@"
PACKAGE_SHA256="@SHA256@"
PYTHON_VERSION="3.13.18+20261215"
PYTHON_URL="https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-$PYTHON_VERSION"
MIN_GLIBC=228 # 2.28: Debian 10, Ubuntu 20.04, Fedora 29
MIN_FREE_KB=3000000

es=""
for x in "${LC_ALL:-}" "${LANGUAGE:-}" "${LC_MESSAGES:-}" "${LANG:-}" "${LC_TIME:-}" "${LC_MONETARY:-}" "${LC_NUMERIC:-}"; do
  case "$x" in es* | ES*) es=1 ;; esac
done

say() { if [ -n "$es" ]; then printf '%s\n' "$1"; else printf '%s\n' "$2"; fi; }
fail() { say "$1" "$2" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

get() { # direccion, archivo, sha256
  if have curl; then curl -fsSL --retry 3 -o "$2" "$1"; else wget -q -O "$2" "$1"; fi ||
    fail "No pude bajar $1. Fijate si tenés internet y volvé a probar." "Could not download $1. Check your internet connection and try again."
  [ "$(sha256sum "$2" | cut -d ' ' -f 1)" = "$3" ] ||
    fail "Lo que se bajó no es lo que se publicó. Volvé a probar más tarde." "The download does not match what was published. Try again later."
}

main() {
  [ "$(uname -s)" = Linux ] || fail "Este instalador es para Linux. Los demás están en https://zimu.stream/" "This installer is for Linux. The others are at https://zimu.stream/"
  [ "$(id -u)" -ne 0 ] || fail "Instalalo con tu usuario, sin sudo: queda en tu carpeta personal." "Run it as your own user, without sudo: it goes in your home folder."
  case "$(uname -m)" in
    x86_64 | amd64) cpu=x86_64 python_sha256=ff74eb4cbfedf13968cb04545b4626bbcd1c05bf976f7dbaa625cb5143ef44b7 ;;
    aarch64 | arm64) cpu=aarch64 python_sha256=6ba18019c976442543df14609e3c8d32943a85dff417900cea3fc9290a61748d ;;
    *) fail "Zimu Stream necesita un procesador de 64 bits (x86_64 o ARM64)." "Zimu Stream needs a 64-bit processor (x86_64 or ARM64)." ;;
  esac
  glibc=$(getconf GNU_LIBC_VERSION 2>/dev/null | sed -n 's/^glibc \([0-9]*\)\.\([0-9]*\).*/\1 \2/p')
  # shellcheck disable=SC2086
  [ -n "$glibc" ] && [ "$(printf '%d%02d' $glibc)" -ge "$MIN_GLIBC" ] ||
    fail "Este Linux es demasiado viejo o usa otra base (como Alpine), y Zimu Stream no anda ahí." "This Linux is too old or uses a different base (like Alpine), and Zimu Stream does not run on it."
  have curl || have wget || fail "Falta curl. Instalalo y volvé a probar." "curl is missing. Install it and try again."
  for x in tar gzip sha256sum mktemp; do
    have "$x" || fail "Falta el programa $x. Instalalo y volvé a probar." "The $x program is missing. Install it and try again."
  done

  base=${XDG_DATA_HOME:-$HOME/.local/share}
  dest=$base/ZimuStream
  mkdir -p "$dest"
  chmod 700 "$dest"
  if [ ! -d "$dest/venv" ] && [ "$(df -Pk "$dest" | sed -n '2s/^.* \([0-9][0-9]*\)  *[0-9]*% .*/\1/p')" -lt "$MIN_FREE_KB" ]; then
    fail "Hacen falta unos 3 GB libres en el disco." "About 3 GB of free disk space are needed."
  fi
  temp=$(mktemp -d "$dest/.instalar.XXXXXX")
  trap 'rm -rf "$temp"' EXIT
  trap 'exit 1' HUP INT TERM

  say "Zimu Stream $VERSION" "Zimu Stream $VERSION"
  say "[1/5] Preparando la computadora..." "[1/5] Getting the computer ready..."
  if [ "$(cat "$dest/python/zimu-version" 2>/dev/null)" != "$PYTHON_VERSION" ]; then
    get "$PYTHON_URL-$cpu-unknown-linux-gnu-install_only_stripped.tar.gz" "$temp/python.tar.gz" "$python_sha256"
    tar -xzf "$temp/python.tar.gz" -C "$temp"
    echo "$PYTHON_VERSION" >"$temp/python/zimu-version"
  fi

  say "[2/5] Bajando el programa..." "[2/5] Downloading the program..."
  if [ -n "${ZIMU_PAQUETE:-}" ]; then cp "$ZIMU_PAQUETE" "$temp/paquete.zip"; else get "$PACKAGE_URL" "$temp/paquete.zip" "$PACKAGE_SHA256"; fi

  if [ -x "$dest/venv/bin/python" ] && [ -f "$dest/programa_linux.py" ]; then # si esta abierto, que se cierre solo
    "$dest/venv/bin/python" "$dest/programa_linux.py" --salir </dev/null >/dev/null 2>&1 || true
    sleep 2
  fi
  if [ -d "$temp/python" ]; then
    [ ! -d "$dest/python" ] || mv "$dest/python" "$temp/python-anterior"
    mv "$temp/python" "$dest/python"
  fi
  "$dest/python/bin/python3" -I -m zipfile -e "$temp/paquete.zip" "$temp/nuevo" </dev/null
  "$dest/python/bin/python3" -I "$temp/nuevo/instalar_linux.py" --desde "$temp/nuevo" --en "$dest" "$@" </dev/null
}

main "$@"
