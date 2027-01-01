"""
Zimu Stream Web: aplicacion web unificada (biblioteca, reproductor con 3 subtitulos,
desglose de palabras HSK, descargas MP4/SRT y tarjetas/mazos .apkg para Anki).

Se engancha a server.py con un punto minimo (server.py#web).
No maneja cookies ni sesiones de YouTube: si el descargador local (descargador/)
esta abierto en 127.0.0.1, delega los pedidos de descarga a ese proceso separado.
"""
import collections
import hashlib
import hmac
import html
import io
import json
import os
import re
import secrets
import socket
import sqlite3
import tempfile
import threading
import time
import urllib.parse
import zipfile
from http.cookies import SimpleCookie

import requests

import buscador
import idiomas
import puente
import uso

HERE = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(HERE, "web")

# Colores por tono (mismo esquema Pleco que server.py y anki_helper.py)
COLOR_TO_TONE = {
    "#ff6b6b": "1",
    "#7ce07c": "2",
    "#6cb8ff": "3",
    "#d59bff": "4",
    "#c8c8c8": "5",
}
FONT_TAG_RE = re.compile(r'<font\s+color="([^"]+)">(.*?)</font>', re.I | re.S)

DOWNLOADER_PORTS = (8766,)  # el 8765 no: es de AnkiConnect, y ahi escuchaba el descargador viejo, abierto a toda la red
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1")
SESSION_COOKIE = "zimu_session"
OLD_SESSION_COOKIE, OLD_TOKEN_HEADER = "chinotv_session", "X-Chino-Token"  # las apps y los navegadores que entraron antes de la 3.0
SESSION_REMEMBER_SEC = 30 * 24 * 3600
SESSION_SHORT_SEC = 12 * 3600
PUBLIC_PATHS = {
    "/", "/app", "/app/", "/youtube", "/youtube/", "/pair",
    "/youtube/app.webmanifest", "/youtube/sw.js",
    "/youtube/icono-192.png", "/youtube/icono-512.png", "/youtube/icono-512-cuadrado.png",
    "/api/web/auth/status", "/api/web/auth/login", "/api/web/auth/logout", "/api/web/pair",
}
_JS = "application/javascript; charset=utf-8"
APP_FILES = {  # la interfaz: la ventana de la PC y el navegador
    "/app/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app/tema.js": ("tema.js", _JS),
    "/app/app.js": ("app.js", _JS),
    "/app/ajustes.js": ("ajustes.js", _JS),
    "/app/enlaces.js": ("enlaces.js", _JS),
    "/app/buscador.js": ("buscador.js", _JS),
    "/app/formatos.js": ("formatos.js", _JS),
    "/app/vistos.js": ("vistos.js", _JS),
    "/app/offline.js": ("offline.js", _JS),
    "/app/sw.js": ("sw.js", _JS, {"Service-Worker-Allowed": "/"}),
    "/app/mandarin-dict.json": ("mandarin-dict.json", "application/json; charset=utf-8"),
}
PUBLIC_PATHS |= set(APP_FILES)
TOKEN_PREFIX_RE = re.compile(r"^/t/([A-Za-z0-9_-]{12,64})(/.*)?$")
TV_FILES = {  # la pantalla de la app de Android TV
    "/tv/": ("tv/index.html", "text/html; charset=utf-8"),
    "/tv/tv.css": ("tv/tv.css", "text/css; charset=utf-8"),
    "/tv/tv.js": ("tv/tv.js", "application/javascript; charset=utf-8"),
}
# Lo unico que abre la clave de la tele: el addon y lo que el addon muestra. No deja ver la biblioteca ni cambiar nada.
ADDON_PATHS_RE = re.compile(r"/stremio/.+|/(?:completo|pinyin|espanol|hanzi)/srt/.+|/youtube/(?:video|miniatura)/[^/]+|/youtube/icono-\d+\.png")
ADDON_PUBLICO = "https://addon.zimu.stream"  # nube/todos/worker.js
_claves_lock = threading.Lock()
_login_fails = {}
_login_lock = threading.Lock()
_vocab_locks = {}
_vocab_locks_guard = threading.Lock()

APKG_FIELDS = ["Hanzi", "Pinyin", "Significado", "HSK", "Contexto", "ContextoPinyin", "ContextoEs", "Fuente"]
APKG_QFMT = """<div class="hanzi">{{Hanzi}}</div>
{{#Contexto}}<div class="ctx-zh">{{Contexto}}</div>{{/Contexto}}"""
APKG_AFMT = """{{FrontSide}}
<hr id="answer">
<div class="pinyin">{{Pinyin}}</div>
<div class="meaning">{{Significado}}</div>
<div class="hsk-badge">{{HSK}}</div>
{{#ContextoEs}}<div class="context"><div class="ctx-py">{{ContextoPinyin}}</div><div class="ctx-es">{{ContextoEs}}</div></div>{{/ContextoEs}}
<div class="source">{{Fuente}}</div>"""
APKG_CSS = """.card {
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    text-align: center;
    color: #1a1a1a;
    background-color: #fafafa;
    padding: 20px;
}
.hanzi { font-size: 54px; margin: 16px 0 8px; }
.ctx-zh { font-size: 22px; color: #333; margin: 8px auto; max-width: 640px; line-height: 1.5; }
.ctx-zh b { color: #c62828; }
.pinyin { font-size: 24px; margin: 8px 0; }
.meaning { font-size: 19px; color: #222; margin: 8px 0; }
.meaning .en { font-size: 14px; color: #888; margin-top: 4px; }
.hsk-badge {
    display: inline-block;
    background: #e8f0fe;
    color: #1a56db;
    font-size: 13px;
    padding: 3px 12px;
    border-radius: 12px;
    margin: 6px 0;
}
.context { margin: 14px auto 0; max-width: 640px; padding: 10px 14px; background: #eef0f3; border-radius: 10px; }
.ctx-py { font-size: 16px; }
.ctx-es { font-size: 16px; color: #333; margin-top: 6px; }
.mt { font-size: 12px; color: #999; }
.source { font-size: 12px; color: #999; margin-top: 12px; }
.t1 { color: #e53935; } .t2 { color: #2e9e44; } .t3 { color: #1e6fd9; } .t4 { color: #8e44ad; } .t5 { color: #888; }
.nightMode.card, .nightMode .card { background-color: #1e1e1e; color: #eee; }
.nightMode .ctx-zh, .nightMode .meaning, .nightMode .ctx-es { color: #ddd; }
.nightMode .context { background: #2b2d31; }
.nightMode .ctx-zh b { color: #ff7a7a; }
.nightMode .t1 { color: #ff6b6b; } .nightMode .t2 { color: #7ce07c; } .nightMode .t3 { color: #6cb8ff; }
.nightMode .t4 { color: #d59bff; } .nightMode .t5 { color: #aaa; }"""


def _vocab_lock(vid):
    with _vocab_locks_guard:
        return _vocab_locks.setdefault(vid, threading.Lock())


def english_lines(d):
    """(ingles de cada linea, de donde salio cada una), o (None, None) si todavia no se preparo."""
    if not d or not d.get("en_done"):
        return None, None
    return [c.get("en") or "" for c in d["cues"]], [c.get("en_src") or "" for c in d["cues"]]


def safe_filename(name, fallback="video", max_len=80):
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', " ", (name or "").strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return (cleaned[:max_len].strip(" .") or fallback)


def content_disposition(filename):
    ascii_name = re.sub(r"[^A-Za-z0-9._ -]+", "_", filename).strip(" ._") or "descarga"
    utf8_name = urllib.parse.quote(filename, safe="")
    return f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{utf8_name}"


def pyc_to_span_html(pyc, fallback_py=""):
    """Convierte <font color="#...">silaba</font> a <span class="tN">silaba</span> escapando texto."""
    if not pyc:
        return html.escape(fallback_py or "")
    out = []
    pos = 0
    for m in FONT_TAG_RE.finditer(pyc):
        if m.start() > pos:
            out.append(html.escape(pyc[pos:m.start()]))
        color = m.group(1).strip().lower()
        tone = COLOR_TO_TONE.get(color)
        inner = html.escape(m.group(2))
        out.append(f'<span class="t{tone}">{inner}</span>' if tone else inner)
        pos = m.end()
    if pos < len(pyc):
        out.append(html.escape(pyc[pos:]))
    return "".join(out)


def fmt_mmss(ms):
    sec = max(0, int(ms) // 1000)
    mm, ss = divmod(sec, 60)
    hh, mm = divmod(mm, 60)
    return f"{hh}:{mm:02d}:{ss:02d}" if hh else f"{mm}:{ss:02d}"


# ---------------------------------------------------------------- seguridad (clave personal + token Stremio)
def hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", (password or "").encode("utf-8"), salt, 120_000)
    return dk.hex(), salt.hex()


def verify_password(password, seg):
    expected = (seg or {}).get("clave_hash") or ""
    salt = (seg or {}).get("clave_salt") or ""
    if not expected or not salt or not password:
        return False
    got, _ = hash_password(password, salt)
    return hmac.compare_digest(got, expected)


def _read_config_file(datos_dir):
    """config.json del disco. Si existe pero no se puede leer, falla en vez de devolver {}: quien llama la vuelve a
    escribir, y se perderian los ajustes del usuario y cambiaria la clave sin que nadie lo pida."""
    path = os.path.join(datos_dir, "config.json")
    for intento in range(6):
        try:
            with open(path, encoding="utf-8-sig") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except FileNotFoundError:
            return {}
        except (OSError, ValueError):
            if intento == 5:
                raise
            time.sleep(0.05)  # otro programa la esta reemplazando justo ahora


def _write_config_file(datos_dir, obj):
    os.makedirs(datos_dir, exist_ok=True)
    path = os.path.join(datos_dir, "config.json")
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    for intento in range(6):
        try:
            os.replace(path + ".tmp", path)
            return
        except PermissionError:  # Windows no deja reemplazarla mientras otro la lee
            if intento == 5:
                raise
            time.sleep(0.05)


def set_access_password(datos_dir, password, active=True, pedir_en_local=None):
    """Guarda el hash PBKDF2 de la clave personal y asegura secreto de sesion + token de Stremio."""
    pwd = (password or "").strip()
    if len(pwd) < 4:
        raise ValueError("La clave tiene que tener al menos 4 caracteres.")
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    h, salt = hash_password(pwd)
    seg["clave_hash"] = h
    seg["clave_salt"] = salt
    seg["activa"] = bool(active)
    if pedir_en_local is not None:
        seg["pedir_en_local"] = bool(pedir_en_local)
    if not seg.get("secreto_sesion"):
        seg["secreto_sesion"] = secrets.token_hex(32)
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def save_settings(datos_dir, cambios):
    """Cambia ajustes sueltos sin perder lo demas; si config.json no se puede leer, no lo toca."""
    with _claves_lock:
        _write_config_file(datos_dir, {**_read_config_file(datos_dir), **cambios})


def set_security_enabled(datos_dir, active):
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    if active and not seg.get("clave_hash"):
        raise ValueError("Primero configurá una clave personal.")
    seg["activa"] = bool(active)
    if not seg.get("secreto_sesion"):
        seg["secreto_sesion"] = secrets.token_hex(32)
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def ensure_stremio_token(datos_dir):
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    if not seg.get("token_stremio"):
        seg["token_stremio"] = secrets.token_urlsafe(18)
        conf["seguridad"] = seg
        _write_config_file(datos_dir, conf)
    return seg["token_stremio"]


def ensure_auto_pairing_security(datos_dir, active=True):
    """Activa la proteccion automatica por token QR (sin obligar al usuario a inventar ni escribir claves)."""
    with _claves_lock:  # dos pedidos a la vez no pueden inventar dos claves distintas
        conf = _read_config_file(datos_dir)
        seg = dict(conf.get("seguridad") or {})
        changed = False
        if not seg.get("secreto_sesion"):
            seg["secreto_sesion"] = secrets.token_hex(32)
            changed = True
        # La del QR y la que va en el enlace de Stremio. Esta, sin letras sueltas: Stremio adivina el formato de un subtítulo por su dirección
        for clave, inventar in (("token_stremio", secrets.token_urlsafe), ("clave_tele", secrets.token_hex)):
            if not seg.get(clave):
                seg[clave] = inventar(18)
                changed = True
        if bool(seg.get("activa")) != bool(active):
            seg["activa"] = bool(active)
            changed = True
        if changed:
            conf["seguridad"] = seg
            _write_config_file(datos_dir, conf)
        return seg


def ensure_addon_address(datos_dir):
    """La dirección del addon de esta PC, que no cambia aunque cambie el túnel (nube/todos), y el secreto con el que se avisa a dónde lleva.
    El secreto se inventa una vez y la dirección sale de él: no hacen falta cuentas."""
    with _claves_lock:
        conf = _read_config_file(datos_dir)
        seg = dict(conf.get("seguridad") or {})
        if not re.fullmatch(r"[0-9a-f]{64}", str(seg.get("secreto_addon") or "")):
            seg["secreto_addon"] = secrets.token_hex(32)
            conf["seguridad"] = seg
            _write_config_file(datos_dir, conf)
    huella = hashlib.sha256(seg["secreto_addon"].encode("ascii")).hexdigest()
    return {"direccion": f"{ADDON_PUBLICO}/{huella[:20]}", "secreto": seg["secreto_addon"]}


def renew_access_keys(datos_dir):
    """Cambia la clave del QR, cierra las sesiones y anula la clave escrita de versiones anteriores (ya no hay donde
    cambiarla): nada de lo que servia para entrar desde afuera sigue sirviendo, salvo la clave de la tele, que solo deja
    ver y esta guardada en Stremio (para cambiarla: borrar `clave_tele` de config.json y reinstalar el addon)."""
    conf = _read_config_file(datos_dir)
    seg = dict(conf.get("seguridad") or {})
    seg["token_stremio"] = secrets.token_urlsafe(18)
    seg["secreto_sesion"] = secrets.token_hex(32)
    seg["clave_hash"] = seg["clave_salt"] = ""
    seg["pedir_en_local"] = False  # sin clave escrita, esta PC se quedaria sin forma de entrar
    conf["seguridad"] = seg
    _write_config_file(datos_dir, conf)
    return seg


def _sign_session(secret, ttl_sec):
    exp = int(time.time()) + int(ttl_sec)
    msg = f"v1.{exp}".encode("ascii")
    sig = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    return f"v1.{exp}.{sig}"


def _verify_session(token, secret):
    if not token or not secret:
        return False
    parts = token.split(".")
    if len(parts) != 3 or parts[0] != "v1":
        return False
    try:
        exp = int(parts[1])
    except ValueError:
        return False
    if exp < int(time.time()):
        return False
    expected = hmac.new(secret.encode("utf-8"), f"v1.{exp}".encode("ascii"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(parts[2], expected)


def _security_cfg(srv):
    return (srv.cfg().get("seguridad") or {})


def security_active(srv):
    seg = _security_cfg(srv)
    return bool(
        seg.get("activa")
        and (seg.get("token_stremio") or (seg.get("clave_hash") and seg.get("clave_salt")))
    )


def _host_name(value):
    """'127.0.0.1:7010', '[::1]:7010' o 'https://sitio:443' -> solo el nombre, en minusculas."""
    try:
        return (urllib.parse.urlsplit(value if "//" in value else "//" + value).hostname or "").lower()
    except ValueError:
        return ""


def is_foreign_page(handler):
    """True si el pedido lo hizo OTRA pagina web abierta en el navegador. El panel, la tele y la app de Android no
    mandan estos encabezados, y Zimu Stream en el navegador es la misma pagina."""
    hdrs = handler.headers
    site = (hdrs.get("Sec-Fetch-Site") or "").strip().lower()
    if site:
        return site not in ("same-origin", "none")
    origin = (hdrs.get("Origin") or "").strip().lower()
    if not origin:
        return False
    propios = [h.lower() for h in (hdrs.get("Host"), hdrs.get("X-Forwarded-Host")) if h]
    if origin.split("//")[-1] in propios:
        return False
    # en esta PC tambien tiene que coincidir el puerto; afuera el proxy puede no informarlo
    return _host_name(origin) in LOCAL_HOSTS or _host_name(origin) not in [_host_name(h) for h in propios]


def is_remote_request(handler):
    """True si el pedido vino de otra maquina o a traves de un proxy/tunel (Cloudflare/Tailscale)."""
    hdrs = handler.headers
    if getattr(handler, "tele", False) or hdrs.get("CF-Connecting-IP") or hdrs.get("X-Forwarded-For") or hdrs.get("X-Forwarded-Host"):
        return True
    if hdrs.get("Host") and _host_name(hdrs["Host"]) not in LOCAL_HOSTS:
        return True  # un sitio ajeno que hace apuntar su nombre a esta PC
    ip = (handler.client_address[0] if getattr(handler, "client_address", None) else "") or ""
    return ip not in ("127.0.0.1", "::1", "localhost")


def _client_key(handler):
    return (
        handler.headers.get("CF-Connecting-IP")
        or (handler.headers.get("X-Forwarded-For") or "").split(",")[0].strip()
        or (handler.client_address[0] if getattr(handler, "client_address", None) else "local")
    )


def _session_cookie_from(handler):
    raw = handler.headers.get("Cookie") or ""
    if not raw:
        return ""
    jar = SimpleCookie()
    try:
        jar.load(raw)
    except Exception:
        return ""
    morsel = jar.get(SESSION_COOKIE) or jar.get(OLD_SESSION_COOKIE)
    return morsel.value if morsel else ""


def is_cloudflare_request(handler):
    """True si el pedido entro por internet: por el tunel o por la direccion fija, que tambien termina en el tunel."""
    return bool(handler.headers.get("CF-Connecting-IP") or handler.headers.get("CF-Ray"))


def de_donde_mira(handler):
    """La direccion de internet del que mira en Stremio ("" si es esta misma PC). Por la direccion fija, Cloudflare pone la suya en
    CF-Connecting-IP: la del que mira la manda aparte nube/worker.js."""
    if not is_remote_request(handler):
        return ""
    return handler.headers.get("X-Zimu-Desde") or handler.headers.get("CF-Connecting-IP") or "?"


def is_tailscale_request(handler):
    """True si el pedido entro por Tailscale Serve privado (y NO por Cloudflare Tunnel)."""
    hdrs = handler.headers
    if is_cloudflare_request(handler):
        return False
    if hdrs.get("Tailscale-User-Login"):
        return True
    fwd_host = (hdrs.get("X-Forwarded-Host") or "").split(":")[0].lower()
    return fwd_host.endswith(".ts.net")


def _header_token_from(handler):
    tok = (handler.headers.get("X-Zimu-Token") or handler.headers.get(OLD_TOKEN_HEADER) or "").strip()
    if tok:
        return tok
    auth = (handler.headers.get("Authorization") or "").strip()
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return ""


def _token_matches(candidate, seg, clave="token_stremio"):
    expected = (seg or {}).get(clave) or ""
    return bool(candidate and expected and hmac.compare_digest(candidate, expected))


def check_auth(handler, srv):
    """Devuelve (autenticado: bool, via: str)."""
    if getattr(handler, "tele", False):  # la app de la tele: se reconocio antes de poder pedir algo (teles.py)
        return True, "tele"
    if not security_active(srv):
        return True, "open"
    if getattr(handler, "_token_auth", False):
        return True, "token"
    seg = _security_cfg(srv)
    if _token_matches(_header_token_from(handler), seg):
        return True, "token"
    if _verify_session(_session_cookie_from(handler), seg.get("secreto_sesion") or ""):
        return True, "cookie"
    if not is_remote_request(handler) and not seg.get("pedir_en_local"):
        return True, "local"
    if is_tailscale_request(handler) and not seg.get("pedir_en_tailscale"):
        return True, "tailscale"
    return False, "none"


def _reject(handler, code, **data):
    """Responde que no, despues de leer lo que mandaron: si no, Windows corta la conexion y del otro lado se ve
    "sin conexion" en vez del motivo."""
    try:
        left = min(int(handler.headers.get("Content-Length") or 0), 1_000_000)
        while left > 0:
            chunk = handler.rfile.read(min(left, 65536))
            if not chunk:
                break
            left -= len(chunk)
    except (OSError, ValueError):
        pass
    handler.send(code, json.dumps(data, ensure_ascii=False))


def prepare_and_authorize(handler, srv, path):
    """Limpia prefijo /t/<token> (para Stremio) y exige clave cuando la seguridad esta activa.
    Devuelve el path real si puede seguir, o None si ya respondio 401."""
    handler._token_auth = False
    handler._token_prefix = ""
    seg = _security_cfg(srv)

    m = TOKEN_PREFIX_RE.match(path)
    if m:
        tok, path = m.group(1), (m.group(2) or "/")
        handler._token_prefix = f"/t/{tok}"
        if _token_matches(tok, seg, "clave_tele") and handler.command != "POST" and ADDON_PATHS_RE.fullmatch(path):
            return path
        if not _token_matches(tok, seg):
            return _reject(handler, 401, error="Token inválido")
        handler._token_auth = True

    # Stremio si puede pedir el addon desde su pagina; la biblioteca, los ajustes y la clave son solo de Zimu Stream
    if (path.startswith("/api/web/") or handler.command == "POST") and is_foreign_page(handler):
        if not (handler._token_auth or _token_matches(_header_token_from(handler), seg)):
            return _reject(handler, 403, error="Otra página web no puede usar Zimu Stream.")

    if not security_active(srv):
        return path

    if path in PUBLIC_PATHS:
        return path
    if (path in ("/estado", "/api/web/local/pairing-token", "/api/web/local/renew-key") or path.startswith("/api/web/local/programa")) \
            and not is_remote_request(handler):
        return path

    ok, _via = check_auth(handler, srv)
    if ok:
        return path

    msg = "El código QR cambió. Volvé a escanearlo desde Zimu Stream en tu PC." if _header_token_from(handler) else "Requiere clave personal"
    return _reject(handler, 401, error=msg, auth_required=True, con_clave=bool(seg.get("clave_hash")))


def _rate_limited(ip):
    now = time.time()
    with _login_lock:
        hist = [ts for ts in _login_fails.get(ip, []) if now - ts < 300]
        _login_fails[ip] = hist
        return len(hist) >= 10


def _record_login_fail(ip):
    now = time.time()
    with _login_lock:
        hist = [ts for ts in _login_fails.get(ip, []) if now - ts < 300]
        hist.append(now)
        _login_fails[ip] = hist


def _clear_login_fails(ip):
    with _login_lock:
        _login_fails.pop(ip, None)


def _send_json_with_cookie(handler, obj, cookie_header, status=200):
    data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Set-Cookie", cookie_header)
    handler._cors()
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(data)


# ---------------------------------------------------------------- puente local al descargador
def downloader_base_url():
    """Detecta si el servicio descargador/ local esta escuchando en 127.0.0.1."""
    override = os.environ.get("ZIMU_DOWNLOADER_URL", "").strip()
    if override.lower() in ("0", "off", "none", "false"):
        return None
    if override:
        return override.rstrip("/")
    for port in DOWNLOADER_PORTS:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return f"http://127.0.0.1:{port}"
        except OSError:
            continue
    return None


def con_titulo(trabajo):
    """Lo que baja el descargador, con el titulo que se vio en el buscador: el lo sabe recien al terminar."""
    if not isinstance(trabajo, dict) or trabajo.get("title"):
        return trabajo
    return {**trabajo, "title": buscador.ficha(trabajo.get("url")).get("titulo", "")}


def downloader_status():
    base = downloader_base_url()
    if not base:
        return {"available": False, "url": None, "current": None, "queue": [], "history": []}
    try:
        r = requests.get(f"{base}/api/status", timeout=1.5)
        if r.ok:
            data = r.json()
            return {
                "available": True,
                "url": base,
                "current": con_titulo(data.get("current")),
                "queue": [con_titulo(j) for j in data.get("queue") or []],
                "history": (data.get("history") or [])[:8],
                "tools": data.get("tools") or {},
            }
    except Exception:
        pass
    return {"available": False, "url": None, "current": None, "queue": [], "history": []}


def downloader_post(endpoint, payload=None):
    base = downloader_base_url()
    if not base:
        return None
    try:
        r = requests.post(f"{base}{endpoint}", json=(payload or {}), timeout=4)
        return r.status_code, r.json()
    except Exception as e:
        return 502, {"error": f"No pude hablar con el descargador local: {e}"}


# ---------------------------------------------------------------- datos de biblioteca y video
def _anki_done_ids(srv):
    done = srv.read_json(srv.DONE) or {}
    pend = srv.read_json(srv.PENDING) or {}
    return set(done.keys()), set(pend.keys())


# El menú de subtítulos de Stremio para Android (tele incluida): a la izquierda los idiomas y, al tocar uno, sus subtítulos, con el nombre
# del addon en todos y sin mirar `label`. Dentro de un idioma van en el orden de los addons de la cuenta los que contestaron antes de que
# arranque el video, y después los demás a medida que llegan: por eso la lista es fija y sale en el acto, casi siempre desde Cloudflare
# (nube/addon.js, que arma la misma: una prueba las compara). Lo que haya que averiguar se averigua cuando se elige uno.
# Los cuatro modos de chino van juntos en un renglón propio. El usuario ya vio, y rechazó, un renglón para cada uno: con nombres sueltos
# quedaban desparramados, y «Chinotri, Chinopin…» seguidos eran desprolijos y no se entendían. El código es un idioma inventado, con un
# «alfabeto» de cuatro letras: Stremio lo muestra «Chino (Zimu)». Con guion entra uno solo: a los demás los toma por el mismo idioma.
STREMIO_CHINESE = {"es": "chino-zimu", "en": "chinese-zimu"}
STREMIO_MODES = {  # siempre en este orden, el más completo primero
    "es": {"completo": "Chino + pinyin + español", "pinyin": "Chino + pinyin", "espanol": "Chino + español", "hanzi": "Solo chino"},
    "en": {"completo": "Chinese + pinyin + English", "pinyin": "Chinese + pinyin", "espanol": "Chinese + English", "hanzi": "Chinese only"},
}
# Stremio para Android prende solo el primero que encuentra en el idioma de sus ajustes (de fábrica, inglés). En las películas es el de
# Zimu Stream en ese idioma. En los videos propios no hay otro que el chino: por eso el más completo va también como inglés y como español.
STREMIO_START_LANG = "eng"  # se cambia (o se saca, con "") en config.json -> "idioma_tele"
STREMIO_LANG = {"es": "spa", "en": "eng"}
# Stremio para Android ordena las opciones de cada idioma por el NOMBRE del addon, y prende la primera al elegir ese idioma (o sola, si es el de
# sus ajustes). El espacio de adelante no se ve, y pone a Zimu Stream antes que a cualquier otro sin tocar nada más.
STREMIO_NAME = " Zimu Stream"
STREMIO_FILM_RE = r"(movie|series)/(tt\d{4,12}(?::\d{1,4}:\d{1,5})?)"
STREMIO_ON_TIME_RE = re.compile(rf"/stremio/a-tiempo/({'|'.join(idiomas.POR_CODIGO)})/{STREMIO_FILM_RE}/([0-9a-f]{{1,2000}})\.srt")


def stremio_extra(extra):
    """(nombre del archivo, tamaño) de lo que Stremio agrega al pedir los subtítulos: "filename=...&videoSize=...". """
    e = urllib.parse.parse_qs(extra or "")
    uno = lambda k: (e.get(k) or [""])[0]
    return uno("filename")[:240], int(uno("videoSize")) if re.fullmatch(r"[0-9]{1,15}", uno("videoSize")) else 0


def _unhex(x):
    try:
        return bytes.fromhex(x).decode("utf-8", "replace")
    except ValueError:  # "0": no se sabe
        return ""


def stremio_file(path, name=None):
    """Lo mismo, de la dirección de uno de los subtítulos de stremio_menu."""
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)
    size = (q.get("b") or ["0"])[0]
    return _unhex(name or (q.get("f") or ["0"])[0]), int(size) if re.fullmatch(r"[0-9]{1,15}", size) else 0


def stremio_menu(base, kind, vid, extra, android, lengua):
    """Lo que el addon ofrece en cualquier película o serie."""
    name, size = stremio_extra(extra)
    # el nombre va en hexadecimal: Stremio adivina el formato por las letras de la dirección, y con "PGS" o "DVB" adentro no lo muestra
    film, name, b = f"{kind}/{urllib.parse.quote(vid, safe='')}", name.encode("utf-8", "replace").hex() or "0", f"b={size}" if size else ""
    return [
        {"id": f"zimu-{i['codigo']}", "url": f"{base}/stremio/a-tiempo/{i['codigo']}/{film}/{name}.srt" + (f"?{b}" if b else ""),
         "lang": i["stremio"], "label": "Zimu Stream"} for i in idiomas.TODOS
    ] + [
        {"id": f"zimu-{mode}", "url": f"{base}/{mode}/srt/{film}/auto.srt?f={name}" + (f"&{b}" if b else ""),
         "lang": STREMIO_CHINESE[lengua] if android else "zho", "label": label} for mode, label in STREMIO_MODES[lengua].items()
    ]


def stremio_own(srv, base, vid, android):
    """Los subtítulos de un video propio. En la tele van con el video: así muestra el `id` en vez del nombre del addon, y se sabe cuál es
    cuál. También los ordena por él: de ahí los números. Stremio igual los pide aparte: como el `id` es el mismo, no salen dos veces."""
    own, lengua = srv.read_json(srv.yt_data_path(vid[len(srv.YT_PREFIX):])) or {}, srv.idioma()
    film, solo = f"movie/{urllib.parse.quote(vid)}/0.srt", " (se pone solo)" if lengua == "es" else " (turns on by itself)"
    tele = srv.cfg().get("idioma_tele", STREMIO_START_LANG) if android else ""
    if "idioma" in own:  # no está en chino: solo la traducción
        label, langs = {"es": "Español", "en": "English"}[lengua], [STREMIO_LANG[lengua]] + ([tele] if tele else [])
        url = f"{base}/espanol/srt/{film}?{srv.srt_query('espanol')}&n={len(own['cues'])}"
        return [{"id": label + (solo if n else ""), "url": f"{url}&o={n}", "lang": x, "label": label}
                for n, x in enumerate(dict.fromkeys(langs))] if own["cues"] else []
    subs = [{"id": f"{n}. {label}" if android else label, "url": f"{base}/{mode}/srt/{film}?{srv.srt_query(mode)}",
             "lang": STREMIO_CHINESE[lengua] if android else srv.LANG, "label": label}
            for n, (mode, label) in enumerate(STREMIO_MODES[lengua].items(), 1)]
    first = subs[0]
    for x in dict.fromkeys([tele, STREMIO_LANG[lengua]] if tele else []):
        espacio = "" if x == tele else " "  # no se ve, y dos con el mismo `id` serían uno solo
        subs.append({**first, "id": f"{first['label']}{solo}{espacio}", "url": f"{first['url']}&solo={x}", "lang": x})
    return subs


# Lo que el addon cuenta de sí mismo. Lo más importante va primero, el chino: en la lista de addons de Stremio entran los primeros renglones.
# Stremio guarda este texto al instalar: lo nuevo se ve cuando se vuelve a instalar.
STREMIO_TEXTS = {
    "es": {
        "does": [
            ("Para aprender chino", "中文 + Pinyin + Español, 中文 + Pinyin, 中文 + Español o 中文 solo, con un color para cada tono."),
            ("Tus videos", "Una fila con los que agregaste de YouTube, Bilibili, TikTok y {more} sitios más, y con tus propias películas."),
            ("Subtítulos a tiempo", "En cualquier película o serie y en {langs} idiomas: acomoda los que están corridos, los traduce con IA si solo "
                                             "hay en otro idioma y, si no hay ninguno, los crea escuchando el video. "
                                             "Si usás RealDebrid, conectalo una vez en la configuración para que también pueda crearlos."),
        ],
        "modes": "Los ves como más te sirva, con un color para cada tono:",
        "pc": "Lo prepara todo tu PC, que tiene que estar prendida. Las apps para la PC, la tele y el celular están en zimu.stream.",
        "title": "Zimu Stream también en Stremio",
        "how": "Entrá a Stremio con tu cuenta, la misma de tu tele, y tocá el botón. Es un solo addon y se instala una sola vez.",
        "button": "📺 Instalar Zimu Stream en Stremio",
        "had": "¿Ya lo tenías? Tocá el mismo botón y después «Actualizar».",
        "first": "Para que se prenda solo",
        "setting": "En los ajustes de Stremio de tu tele, poné tu idioma en «Idioma de subtítulos predeterminado».",
        "where": "En la tele, abrí Subtítulos y elegí tu idioma: el de arriba es Zimu Stream. Los de chino están juntos en «Chino (Zimu)», siempre en este "
                 "orden: los 3 juntos, chino y pinyin, chino y español, y solo chino. En tus videos se pone solo el de los 3 juntos.",
        "before": "¿Tenías «Zimu Subtitler» o «Chino TV»? Este los reemplaza: desinstalalos después.",
        "only": "中文 solo",
        "temporal": "Ojo: esta dirección cambia cada vez que se reinicia Zimu Stream en tu PC. Si la tele deja de encontrar el addon, volvé a instalarlo desde acá.",
        "esta_pc": "Este enlace sirve solo para Stremio en esta PC. Para la tele, abrí Configuración > Stremio en la ventana de Zimu Stream.",
    },
    "en": {
        "does": [
            ("For learning Chinese", "中文 + Pinyin + English, 中文 + Pinyin, 中文 + English or 中文 only, with a color for each tone."),
            ("Your videos", "A row with the ones you added from YouTube, Bilibili, TikTok and {more} more sites, and your own movies."),
            ("Subtitles in sync", "In any movie or show and in {langs} languages: it syncs the ones that are off, translates them with AI if they only "
                                          "exist in another language and, if there are none, creates them by listening to the video. "
                                          "If you use RealDebrid, connect it once in the settings so it can create them too."),
        ],
        "modes": "See them the way that suits you, with a color for each tone:",
        "pc": "Your PC does all the work, so it has to be on. Get the PC, TV and phone apps at zimu.stream.",
        "title": "Zimu Stream in Stremio too",
        "how": "Open Stremio with your account, the same one as your TV, and tap the button. It's a single addon and you install it just once.",
        "button": "📺 Install Zimu Stream in Stremio",
        "had": "Already have it? Tap the same button and then “Upgrade”.",
        "first": "To have it turn on by itself",
        "setting": "In Stremio's settings on your TV, set “Default Subtitles Language” to yours.",
        "where": "On your TV, open Subtitles and pick your language: the top one is Zimu Stream. The Chinese ones are together in “Chinese (Zimu)”, always in "
                 "this order: all three lines, Chinese and pinyin, Chinese and English, and Chinese only. In your own videos, the one with all three turns on by itself.",
        "before": "Did you have “Zimu Subtitler” or “Chino TV”? This one replaces them: uninstall them afterwards.",
        "only": "中文 only",
        "temporal": "Heads up: this address changes every time Zimu Stream restarts on your PC. If your TV stops finding the addon, install it again from here.",
        "esta_pc": "This link only works for Stremio on this PC. For your TV, open Settings > Stremio in the Zimu Stream window.",
    },
}


def _stremio_does(srv):
    """[(título, texto)]: las tres cosas que hace el addon, en el idioma elegido."""
    count = {"more": len(srv.enlaces.NOMBRES) - 3, "langs": len(idiomas.TODOS)}
    return [(title, text.format(**count)) for title, text in STREMIO_TEXTS[srv.idioma()]["does"]]


def stremio_description(srv):
    does = [f"{title}: {text[0].lower()}{text[1:]}" for title, text in _stremio_does(srv)]
    return "\n".join([*does, STREMIO_TEXTS[srv.idioma()]["pc"]])


def _in_stremio(manifest):
    """La página de ese addon en Stremio, con el botón para instalarlo o desinstalarlo."""
    return "https://web.stremio.com/#/addons?addon=" + urllib.parse.quote(manifest, safe="")


def _stremio_addons(srv, base, is_remote=False):
    """Enlace para instalar en Stremio. `direccion`: "fija" (sirve siempre), "temporal" (la del tunel, cambia en cada
    arranque) o "esta_pc". Si hace falta clave va la de la tele: cambiar el QR no la deja sin addon."""
    seg = _security_cfg(srv)
    fija = srv.cfg().get("direccion_fija") or srv.cfg().get("direccion_addon") or ""  # la segunda la anota el Panel cuando ya anda
    base = fija.rstrip("/") or re.sub(r"/t/[A-Za-z0-9_-]{12,64}$", "", base)
    host = _host_name(base)
    if host in LOCAL_HOSTS and not is_remote:
        direccion, con_clave = "esta_pc", bool(seg.get("pedir_en_local"))
    elif host.endswith(".ts.net"):
        direccion, con_clave = "fija", bool(seg.get("pedir_en_tailscale"))
    else:
        direccion, con_clave = ("temporal" if host.endswith(".trycloudflare.com") else "fija"), True
    if con_clave and seg.get("activa"):
        base = f"{base}/t/{seg.get('clave_tele') or ensure_auto_pairing_security(srv.DATOS)['clave_tele']}"
    allinone_man = f"{base}/stremio/manifest.json"
    return [{
        "key": "allinone",
        "primary": True,
        "direccion": direccion,
        "name": "Zimu Stream",
        "manifest": allinone_man,
        "install_url": _in_stremio(allinone_man),
    }]


def _stremio_install_page(srv, base, is_remote=False):
    primary, says = _stremio_addons(srv, base, is_remote)[0], STREMIO_TEXTS[srv.idioma()]
    esc, lengua = html.escape, {"es": "Español", "en": "English"}[srv.idioma()]
    tags = "".join(f'<span class="tag">{esc(x)}</span>' for x in (f"中文 + Pinyin + {lengua}", "中文 + Pinyin", f"中文 + {lengua}", says["only"]))
    does = "".join(f'<li><span class="icon">{icon}</span><div><b>{esc(title)}</b>{esc(text if n else says["modes"])}{"" if n else "<br>" + tags}</div></li>'
                   for n, (icon, (title, text)) in enumerate(zip("字 🎬 ⏱️".split(), _stremio_does(srv))))
    aviso = says.get(primary["direccion"], "")
    aviso = f'<p class="note warn">{esc(aviso)}</p>' if aviso else ""
    return f"""<!doctype html><html lang="{srv.idioma()}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#262624">
<script src="/app/tema.js?v=35"></script>
<title>{esc(says["title"])}</title>
<style>
:root{{--bg:#262624;--card:#30302e;--tag:#3a3a37;--line:rgba(245,240,225,.14);--text:#f5f3ec;--muted:#b8b4a8;--accent:#c44e3c;--over:#cb5644;--mark:#f09a83;--warn:#e3bb6b;color-scheme:dark}}
:root[data-tema="claro"]{{--bg:#f0eee6;--card:#faf9f5;--tag:#ebe8dd;--line:rgba(61,53,36,.16);--text:#2b2a26;--muted:#635f55;--accent:#b8442f;--over:#a33a27;--mark:#a83c28;--warn:#7d5310;color-scheme:light}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,sans-serif;display:flex;min-height:100vh;align-items:center;justify-content:center;padding:20px;box-sizing:border-box}}
.card{{width:100%;max-width:540px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:24px}}
.brand{{display:flex;align-items:center;gap:10px;margin-bottom:14px}}
.brand img{{width:36px;height:36px}}
h1{{margin:0;font-size:1.25rem}}
p,li{{color:var(--muted);line-height:1.5;font-size:.94rem}}
p{{margin:8px 0 14px}}
ul{{list-style:none;margin:18px 0;padding:0}}
li{{display:flex;gap:12px;margin:0 0 14px}}
li b{{display:block;color:var(--text)}}
.icon{{flex:none;width:26px;text-align:center;font-size:1.1rem;color:var(--mark);font-weight:700}}
.tag{{display:inline-block;background:var(--tag);border:1px solid var(--line);border-radius:999px;padding:3px 10px;margin:8px 6px 0 0;font-size:.8rem;color:var(--text)}}
.btn{{display:block;text-align:center;padding:13px 18px;border-radius:11px;background:var(--accent);color:#fff;text-decoration:none;font-weight:700;font-size:1rem}}
.btn:hover{{background:var(--over)}}
h2{{margin:22px 0 8px;font-size:1rem}}
.note{{font-size:.82rem;margin:12px 0 0}}
.warn{{color:var(--warn)}}
</style></head><body><div class="card">
<div class="brand"><img src="/youtube/icono-192.png?v=2" alt=""><h1>{esc(says["title"])}</h1></div>
<p>{esc(says["how"])}</p>
<ul>{does}</ul>
<a class="btn" href="{esc(primary["install_url"])}">{esc(says["button"])}</a>
{aviso}
<p class="note">{esc(says["had"])}</p>
<h2>{esc(says["first"])}</h2>
<p>{esc(says["setting"])}</p>
<p class="note">{esc(says["where"])}</p>
<p class="note">{esc(says["before"])} {esc(says["pc"])}</p>
</div></body></html>"""


def _handle_stremio_allinone(handler, srv, path):
    """Addon unificado /stremio/*: subtítulos + catálogo/streams de Zimu Stream de una sola vez."""
    if path == "/stremio/manifest.json":
        base = handler.base()
        handler.send_json({
            "id": "stream.zimu.addon",
            "version": srv.VERSION,
            "name": STREMIO_NAME,
            "description": stremio_description(srv),
            "logo": f"{base}/youtube/icono-192.png?v=2",
            "resources": [
                "catalog",
                {"name": "meta", "types": ["movie"], "idPrefixes": [srv.YT_PREFIX]},
                {"name": "stream", "types": ["movie"], "idPrefixes": [srv.YT_PREFIX]},
                {"name": "subtitles", "types": ["movie", "series"], "idPrefixes": ["tt"]},
            ],
            "types": ["movie", "series"],
            "catalogs": [{"type": "movie", "id": "youtube-chino", "name": "Zimu Stream"}],
        })
        return True
    if re.fullmatch(r"/stremio/catalog/movie/youtube-chino(?:/[^/]*)?\.json", path):
        handler.youtube_get("/youtube" + path[len("/stremio"):])
        return True
    if re.fullmatch(r"/stremio/(meta|stream)/movie/[^/]+\.json", path):
        handler.youtube_get("/youtube" + path[len("/stremio"):])
        return True
    m = STREMIO_ON_TIME_RE.fullmatch(urllib.parse.unquote(path))
    if m:
        handler.mira_algo()
        texto = srv.arreglos.dar(m.group(2), m.group(3), *stremio_file(handler.path, m.group(4)), m.group(1), de_donde_mira(handler))
        handler.send(200, texto, "application/x-subrip; charset=utf-8")
        return True
    m = re.fullmatch(r"/stremio/arreglo/([0-9a-f]{20})\.srt", path)  # las direcciones de hasta la 3.1.0
    if m:
        handler.mira_algo()
        texto = srv.arreglos.pedir(m.group(1), de_donde_mira(handler))
        handler.send(404 if texto is None else 200, texto or "", "application/x-subrip; charset=utf-8")
        return True
    m = re.fullmatch(r"/stremio/subtitles/(movie|series)/([^/]+?)(?:/([^/]*))?\.json", path)
    if m:
        kind, vid, android = m.group(1), urllib.parse.unquote(m.group(2)), not handler.headers.get("Origin")
        if vid.startswith(srv.YT_PREFIX):
            subs = stremio_own(srv, handler.base(), vid, android) if vid[len(srv.YT_PREFIX):] in srv.yt_db() else []
            if any("/hanzi/" in x["url"] for x in subs):  # está en chino
                srv.prewarm(kind, vid)
        elif re.fullmatch(STREMIO_FILM_RE, f"{kind}/{vid}"):
            subs = stremio_menu(handler.base(), kind, vid, m.group(3), android, srv.idioma())
            srv.log("Stremio pide subtítulos desde", "Android" if android else "PC o web", "-", (handler.headers.get("User-Agent") or "sin nombre")[:80])
            srv.arreglos.anotar(kind, vid, *stremio_extra(m.group(3)), de_donde_mira(handler))
            if srv.arreglos.usa("chino"):
                srv.prewarm(kind, vid)
        else:
            subs = []
        handler.send_json({"subtitles": subs, "cacheMaxAge": 600})
        return True
    return False


def _serialize_video(srv, e, anki_done, anki_pend):
    vid = e["id"]
    vp = srv.yt_video_path(vid)
    ext = os.path.splitext(vp)[1].lower() if vp else ""
    cache_data = srv.read_json(srv.yt_data_path(vid))
    if (cache_data or {}).get("v") != srv.DATA_VERSION:
        cache_data = None
    has_subs = bool(cache_data and cache_data.get("cues"))
    cues_count = len(cache_data.get("cues") or []) if has_subs else 0
    full_id = srv.YT_PREFIX + vid
    estado = e.get("estado") or "en cola"
    return {
        "id": vid,
        "titulo": e.get("titulo") or vid,
        "canal": e.get("canal") or ("Video de tu PC" if e.get("local") and not srv.yt_sitio(e) else ""),
        "duracion": int(e.get("duracion") or 0),
        "estado": estado,
        "estado_texto": srv.YT_STATES.get(estado, estado),
        "progreso": srv._avance.get(vid, 0) if estado in ("descargando", "subtitulos") else 0,
        "error": srv.yt_error_text(e) if estado == "error" else "",
        "origen": e.get("origen") or "",
        "url": srv.yt_url(e),
        "sitio": srv.yt_sitio(e),
        "origen_chino": e.get("origen_chino") or "",
        "subs_de": srv.yt_subs_from(e),
        "chino": "idioma" not in (cache_data or {}),  # si no: sin pinyin ni palabras, y "zh" trae lo que se dice en su idioma
        "idioma": (cache_data or {}).get("idioma", "zh"),
        "parcial": bool((cache_data or {}).get("parcial")),
        "local": bool(e.get("local")),
        "agregado": e.get("agregado") or "",
        "has_video": bool(vp),
        "has_subs": has_subs,
        "cues_count": cues_count,
        "thumb_url": srv.yt_thumb(e),
        "video_url": f"/youtube/video/{vid}{ext}" if vp else "",
        "tamano": int(e.get("tamano") or (os.path.getsize(vp) if vp and os.path.exists(vp) else 0)),
        "calidad": int(e.get("calidad") or 0),
        "mejorable": bool(vp and estado == "listo" and 0 < int(e.get("calidad") or 0) < 720 and srv.en_youtube(e)),
        "lineas_es": e.get("lineas_es") or {},
        "anki_estado": "hecho" if full_id in anki_done else ("pendiente" if full_id in anki_pend else ""),
        "visto": srv.VISTOS.de(vid),
    }


def overview_data(srv, base, is_remote=False):
    db = srv.yt_db()
    anki_done, anki_pend = _anki_done_ids(srv)
    vids = sorted(
        (e for e in db.values() if not e.get("borrado")),
        key=lambda e: e.get("agregado", ""),
        reverse=True,
    )
    conf = srv.cfg()
    folder_display = srv.local_folder()
    if is_remote:  # desde afuera, sin la ruta completa de la PC
        parent, name = os.path.split(folder_display.rstrip("\\/"))
        folder_display = os.path.join("Videos", name) if os.path.basename(parent) == "Videos" else name
    return {
        "version": srv.VERSION,
        "base_url": base,
        "local_folder": folder_display,
        "playlist": conf.get("youtube_playlist") or "",
        "colores_tono": bool(conf.get("colores_tono", True)),
        "anki_activo": bool(conf.get("anki", {}).get("activo", True)),
        "seguridad_activa": security_active(srv),
        "stremio_addons": _stremio_addons(srv, base, is_remote),
        "idioma_traduccion": srv.idioma(),
        "ia": srv.ia_estado(),
        "contar_uso": uso.counted(conf, srv.HERE),  # el celular y la tele hacen lo mismo que la PC
        "a_tiempo": srv.arreglos.estado(),
        "downloader": downloader_status(),
        "teles": srv.TELES.estado(interes=False) if srv.TELES else {"teles": [], "nuevas": []},
        "videos": [_serialize_video(srv, e, anki_done, anki_pend) for e in vids],
    }


def video_playback_data(srv, vid, want_en=False):
    e = srv.yt_db().get(vid)
    if not e or e.get("borrado"):
        return None
    anki_done, anki_pend = _anki_done_ids(srv)
    meta = _serialize_video(srv, e, anki_done, anki_pend)
    path = srv.yt_video_path(vid)
    if path:
        meta.update(formato=srv.yt_format(vid, path), copias=srv.COPIAS.cuales(vid, path))
    d = srv.read_json(srv.yt_data_path(vid))
    ready = bool(d and d.get("v") == srv.DATA_VERSION and (d["cues"] or not d.get("parcial")))  # sin lineas: nadie habla
    foreign = not meta["chino"]
    cues = []
    has_en = False
    if ready:
        if want_en:
            d = srv.yt_english(vid)
        en_list, en_src_list = english_lines(d)
        has_en = bool(en_list)
        for idx, c in enumerate(d["cues"]):
            cues.append({
                "i": idx,
                "a": int(c.get("a") or 0),
                "b": int(c.get("b") or 0),
                "zh": c.get("zh") or "",
                "py": "" if foreign else c.get("py") or "",
                "pyc_html": "" if foreign else pyc_to_span_html(c.get("pyc") or "", c.get("py") or ""),
                "es": c.get("es") or "",
                "es_src": c.get("es_src") or "",
                "en": en_list[idx] if has_en else "",
                "en_src": en_src_list[idx] if has_en else "",
            })
    else:
        srv._yt_wake.set()
    return {"video": meta, "ready": ready, "has_en": has_en, "cues": cues}


# ---------------------------------------------------------------- diccionario y vocabulario HSK
SUELTAS = set("很不没太也都就还再最更真好多了的得地着过个只来去上下里这那哪每几一两三四五六七八九十百千万第我你他她它您咱会要想能敢看说叫问把被让给跟对从人")


def _en_partes(word, hsk):
    """Una palabra que no esta en la lista, separada en otras que si: 很着急 -> 很 + 着急. Si parece un nombre, queda entera."""
    partes, i = [], 0
    while i < len(word):
        n = next((n for n in range(min(4, len(word) - i), 0, -1) if word[i:i + n] in hsk and n < len(word)), 0)
        if not n:
            return [word]
        partes.append(word[i:i + n])
        i += n
    return partes if any(len(p) > 1 or p in SUELTAS for p in partes) else [word]


def _juntar(words, otras):
    """早上 + 好 -> 早上好: las de instalador/otras_palabras.txt se explican enteras."""
    out, i = [], 0
    while i < len(words):
        n = next((n for n in range(min(4, len(words) - i), 1, -1) if "".join(words[i:i + n]) in otras), 1)
        w = "".join(words[i:i + n])
        i += n
        out += ["不", w[1:]] if len(w) == 2 and w[0] == "不" and out and out[-1] == w[1] else [w]  # 敢不敢: «¿te animás o no?», no 不敢
    return out


def lookup_chinese(srv, text):
    """Segmenta una frase o palabra china y devuelve pinyin con tonos, HSK y significado, segun como se lee cada palabra en esa frase."""
    raw = (text or "").strip()[:240]
    if not raw:
        return {"text": "", "tokens": []}
    t = srv.tools()
    hsk, otras = srv.hsk_table(), srv.otras_palabras()
    simp = t["t2s"].convert(raw)
    conocidas = collections.ChainMap(hsk, otras)
    words = _juntar([p for w in t["lector"].cortar(simp)
                     for p in ([w] if w in conocidas or not srv.HAN_WORD.fullmatch(w) else _en_partes(w, conocidas))], otras)
    silabas, pos = srv.silabas(simp), 0

    tokens = []
    glosses = []
    han_indices = []
    for w in words:
        suyas = silabas[pos:pos + len(w)]
        pos += len(w)
        if not w.strip():
            continue
        if not srv.HAN.search(w):
            tokens.append({"hanzi": w, "is_han": False})
            continue
        entry = hsk.get(w)
        lee = srv.lectura_en_lista(entry, w, suyas) if entry else ""
        meanings_en = srv.acepciones(entry, w, lee) if entry else []
        tok = {
            "hanzi": w,
            "is_han": True,
            "pinyin_html": srv.silabas_html(suyas),
            "pinyin_plain": srv.silabas_html(suyas, srv.syl_plain),
            "nivel": entry["nivel"] if entry else None,
            "significado_en": "; ".join(meanings_en),
            "significado_es": "",
        }
        if not entry and w in otras:
            nivel, tok["significado_en"], tok["significado_es"] = otras[w]
            tok["nivel"] = nivel or None
            tokens.append(tok)
            continue
        han_indices.append(len(tokens))
        glosses.append((w, meanings_en, lee))
        tokens.append(tok)

    for ti, es_ms in zip(han_indices, srv.significados_de(glosses)):
        tokens[ti]["significado_es"] = "; ".join(es_ms)

    return {"text": simp, "tokens": tokens}


def video_vocab_data(srv, vid, hsk_max=6, limit=120, want_en=False):
    """Extrae y cachea las palabras HSK de un video con su frase de ejemplo y minuto exacto."""
    e = srv.yt_db().get(vid)
    if not e or e.get("borrado"):
        return None
    data_path = srv.yt_data_path(vid)
    d = srv.read_json(data_path)
    if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
        return {"video_id": vid, "titulo": e.get("titulo") or vid, "ready": False, "palabras": [], "total": 0}
    if "idioma" in d:
        return {"video_id": vid, "titulo": e.get("titulo") or vid, "ready": True, "palabras": [], "total": 0, "por_nivel": {}}
    if want_en:
        d = srv.yt_english(vid)

    src_mtime = int(os.path.getmtime(data_path)) if os.path.exists(data_path) else 0
    cache_path = os.path.join(srv.CACHE, f"vocab_{vid}_v{srv.DATA_VERSION}.json")

    with _vocab_lock(vid):
        cached = srv.read_json(cache_path)
        if not cached or cached.get("src_mtime") != src_mtime or cached.get("significados") != 3:
            t = srv.tools()
            hsk = srv.hsk_table()
            counts, where = {}, {}
            for ci, c in enumerate(d["cues"]):
                if not c.get("py"):
                    continue
                for w in t["jieba"].cut(c["zh"]):
                    if srv.HAN_WORD.fullmatch(w):
                        counts[w] = counts.get(w, 0) + 1
                        where.setdefault(w, []).append(ci)

            ranked = sorted(
                (hsk[w]["nivel"], hsk[w]["q"], -n, w)
                for w, n in counts.items()
                if w in hsk and hsk[w]["nivel"] <= 9
            )[:180]

            words = []
            glosses = []
            for level, _q, neg_n, w in ranked:
                entry = hsk[w]

                def ex_rank(k):
                    c = d["cues"][k]
                    n_han = sum(1 for ch in c["zh"] if srv.HAN.match(ch))
                    return (c.get("es_src") != "es", not 5 <= n_han <= 25, abs(n_han - 12), k)

                ci = min(where[w], key=ex_rank)
                c = d["cues"][ci]
                suyas = srv.en_su_frase(w, c["zh"])
                lee = srv.lectura_en_lista(entry, w, suyas)
                meanings_en = srv.acepciones(entry, w, lee)
                ctx_html = html.escape(c["zh"]).replace(html.escape(w), f"<b>{html.escape(w)}</b>", 1)
                words.append({
                    "hanzi": w,
                    "pinyin_html": srv.silabas_html(suyas),
                    "pinyin_plain": srv.silabas_html(suyas, srv.syl_plain),
                    "nivel": level,
                    "frecuencia": -neg_n,
                    "significado_en": "; ".join(meanings_en),
                    "significado_es": "",
                    "cue_i": ci,
                    "contexto_zh": c["zh"],
                    "contexto_zh_html": ctx_html,
                    "contexto_py_html": srv.render_pinyin(srv.pinyin_parts(c["zh"]), srv.syl_span),
                    "contexto_es": c.get("es") or "",
                    "contexto_en": c.get("en") or "",
                    "es_auto": c.get("es_src") != "es",
                    "en_auto": c.get("en_src") != "en",
                    "tiempo_ms": int(c.get("a") or 0),
                    "tiempo_str": fmt_mmss(c.get("a") or 0),
                })
                glosses.append((w, meanings_en, lee))

            for wd, es_ms in zip(words, srv.significados_de(glosses)):
                wd["significado_es"] = "; ".join(es_ms)

            cached = {
                "v": srv.DATA_VERSION,
                "src_mtime": src_mtime,
                "significados": 3,  # cambia cuando cambia como se eligen, para que se armen de nuevo
                "palabras": words,
            }
            srv.write_json(cache_path, cached)

    all_words = [dict(w) for w in (cached.get("palabras") or [])]
    filtered = [w for w in all_words if int(w.get("nivel") or 9) <= hsk_max][:limit]
    counts_by_level = {}
    for w in all_words:
        lv = min(int(w.get("nivel") or 7), 7)
        key = "7+" if lv >= 7 else str(lv)
        counts_by_level[key] = counts_by_level.get(key, 0) + 1
    return {
        "video_id": vid,
        "titulo": e.get("titulo") or vid,
        "ready": True,
        "total": len(all_words),
        "por_nivel": counts_by_level,
        "palabras": filtered,
    }


# ---------------------------------------------------------------- generador .apkg (puro stdlib, sin AGPL)
def _anki_checksum(text):
    plain = re.sub(r"<[^>]+>", "", text or "")
    return int(hashlib.sha1(plain.encode("utf-8")).hexdigest()[:8], 16)


def build_apkg_bytes(deck_name, words, lang="es"):
    """Genera un archivo .apkg valido para Anki Desktop y AnkiDroid usando solo sqlite3 + zipfile."""
    lang = "en" if str(lang).lower() == "en" else "es"
    now_sec = int(time.time())
    now_ms = now_sec * 1000
    mid = 2309053140055  # siempre el mismo: si no, Anki crea otro tipo de nota y repite las tarjetas ya importadas
    did = int(hashlib.sha1(deck_name.encode("utf-8")).hexdigest()[:12], 16) % (10 ** 12) + 1_700_000_000_000

    flds_spec = [
        {"name": fname, "ord": i, "sticky": False, "rtl": False, "font": "Arial", "size": 20, "media": []}
        for i, fname in enumerate(APKG_FIELDS)
    ]
    model = {
        "id": mid,
        "name": "Zimu Stream",
        "type": 0,
        "mod": now_sec,
        "usn": -1,
        "sortf": 0,
        "did": did,
        "tmpls": [{
            "name": "Lectura",
            "ord": 0,
            "qfmt": APKG_QFMT,
            "afmt": APKG_AFMT,
            "bqfmt": "",
            "bafmt": "",
            "did": None,
            "bfont": "",
            "bsize": 0,
        }],
        "flds": flds_spec,
        "css": APKG_CSS,
        "latexPre": "\\documentclass[12pt]{article}\n\\special{papersize=3in,5in}\n\\usepackage{amssymb,amsmath}\n\\pagestyle{empty}\n\\setlength{\\parindent}{0in}\n\\begin{document}\n",
        "latexPost": "\\end{document}",
        "latexsvg": False,
        "req": [[0, "all", [0]]],
        "tags": [],
        "vers": [],
    }
    decks = {
        "1": {
            "id": 1, "mod": now_sec, "name": "Default", "usn": 0, "lrnToday": [0, 0], "revToday": [0, 0],
            "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": "", "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        },
        str(did): {
            "id": did, "mod": now_sec, "name": deck_name, "usn": -1, "lrnToday": [0, 0], "revToday": [0, 0],
            "newToday": [0, 0], "timeToday": [0, 0], "collapsed": False, "browserCollapsed": False,
            "desc": "Tarjetas generadas por Zimu Stream", "dyn": 0, "conf": 1, "extendNew": 0, "extendRev": 0,
        },
    }
    dconf = {
        "1": {
            "id": 1, "mod": 0, "name": "Default", "usn": 0, "maxTaken": 60, "autoplay": True, "timer": 0,
            "replayq": True,
            "new": {"bury": False, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 0], "order": 1, "perDay": 20},
            "rev": {"bury": False, "ease4": 1.3, "ivlFct": 1.0, "maxIvl": 36500, "perDay": 200, "hardFactor": 1.2},
            "lapse": {"delays": [10], "leechAction": 1, "leechFails": 8, "minInt": 1, "mult": 0.0},
        }
    }
    conf = {
        "activeDecks": [did], "curDeck": did, "curModel": mid, "addToCur": True, "collapseTime": 1200,
        "dueCounts": True, "estTimes": True, "newSpread": 0, "nextPos": len(words) + 1,
        "sortBackwards": False, "sortType": "noteFld", "timeLim": 0,
    }

    with tempfile.NamedTemporaryFile(prefix="zimu-apkg-", suffix=".anki2", delete=False) as tf:
        db_path = tf.name
    try:
        conn = sqlite3.connect(db_path)
        try:
            conn.executescript("""
                CREATE TABLE col (
                    id integer primary key, crt integer not null, mod integer not null, scm integer not null,
                    ver integer not null, dty integer not null, usn integer not null, ls integer not null,
                    conf text not null, models text not null, decks text not null, dconf text not null, tags text not null
                );
                CREATE TABLE notes (
                    id integer primary key, guid text not null, mid integer not null, mod integer not null,
                    usn integer not null, tags text not null, flds text not null, sfld text not null,
                    csum integer not null, flags integer not null, data text not null
                );
                CREATE TABLE cards (
                    id integer primary key, nid integer not null, did integer not null, ord integer not null,
                    mod integer not null, usn integer not null, type integer not null, queue integer not null,
                    due integer not null, ivl integer not null, factor integer not null, reps integer not null,
                    lapses integer not null, left integer not null, odue integer not null, odid integer not null,
                    flags integer not null, data text not null
                );
                CREATE TABLE revlog (
                    id integer primary key, cid integer not null, usn integer not null, ease integer not null,
                    ivl integer not null, lastIvl integer not null, factor integer not null, time integer not null,
                    type integer not null
                );
                CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
                CREATE INDEX ix_notes_usn ON notes (usn);
                CREATE INDEX ix_cards_usn ON cards (usn);
                CREATE INDEX ix_revlog_usn ON revlog (usn);
                CREATE INDEX ix_cards_nid ON cards (nid);
                CREATE INDEX ix_cards_sched ON cards (did, queue, due);
                CREATE INDEX ix_revlog_cid ON revlog (cid);
                CREATE INDEX ix_notes_csum ON notes (csum);
            """)
            conn.execute(
                "INSERT INTO col VALUES (1,?,?,?,?,0,0,0,?,?,?,?,?)",
                (
                    now_sec, now_ms, now_ms, 11,
                    json.dumps(conf, ensure_ascii=False),
                    json.dumps({str(mid): model}, ensure_ascii=False),
                    json.dumps(decks, ensure_ascii=False),
                    json.dumps(dconf, ensure_ascii=False),
                    "{}",
                ),
            )
            for idx, w in enumerate(words):
                nid = now_ms + idx + 1
                cid = now_ms + idx + 100_000
                hanzi = w.get("hanzi") or ""
                en = html.escape(w.get("significado_en") or "")
                es = html.escape(w.get("significado_es") or "")
                if lang == "en":
                    meaning_html = (en or es) + (f'<div class="en">{es}</div>' if en and es else "")
                    ctx_tr = html.escape(w.get("contexto_en") or w.get("contexto_es") or "")
                    if ctx_tr and w.get("en_auto"):
                        ctx_tr += ' <span class="mt">(machine translation)</span>'
                else:
                    meaning_html = (es or en) + (f'<div class="en">{en}</div>' if en and es else "")
                    ctx_tr = html.escape(w.get("contexto_es") or w.get("contexto_en") or "")
                    if ctx_tr and w.get("es_auto"):
                        ctx_tr += ' <span class="mt">(traducción automática)</span>'
                lv = int(w.get("nivel") or 0)
                hsk_label = "HSK 7-9" if lv >= 7 else (f"HSK {lv}" if lv else "")
                fuente = html.escape(f"{deck_name} · {w.get('tiempo_str') or ''}".strip(" ·"))
                fields = [
                    html.escape(hanzi),
                    w.get("pinyin_html") or html.escape(w.get("pinyin_plain") or ""),
                    meaning_html,
                    hsk_label,
                    w.get("contexto_zh_html") or html.escape(w.get("contexto_zh") or ""),
                    w.get("contexto_py_html") or "",
                    ctx_tr,
                    fuente,
                ]
                flds = "\x1f".join(fields)
                guid = hashlib.sha1(f"{deck_name}|{hanzi}".encode("utf-8")).hexdigest()[:10]
                tags = f" zimu_stream {'HSK' + ('7-9' if lv >= 7 else str(lv)) if lv else ''} ".replace("  ", " ")
                conn.execute(
                    "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,0,'')",
                    (nid, guid, mid, now_sec, -1, tags, flds, hanzi, _anki_checksum(hanzi)),
                )
                conn.execute(
                    "INSERT INTO cards VALUES (?,?,?,0,?,-1,0,0,?,0,0,0,0,0,0,0,0,'')",
                    (cid, nid, did, now_sec, idx + 1),
                )
            conn.commit()
        finally:
            conn.close()

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_path, "collection.anki2")
            zf.writestr("media", "{}")
        return buf.getvalue()
    finally:
        try:
            os.unlink(db_path)
        except OSError:
            pass


# ---------------------------------------------------------------- despacho HTTP (GET y POST)
def _serve_asset(handler, filename, ctype, extra_headers=None):
    fpath = os.path.join(WEB_DIR, filename)
    if not os.path.isfile(fpath):
        return handler.send(404, '{"error":"asset not found"}')
    with open(fpath, "rb") as f:
        data = f.read()
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Cache-Control", "no-cache")
    if extra_headers:
        for k, v in extra_headers.items():
            handler.send_header(k, v)
    handler._cors()
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(data)


def _read_json_body(handler):
    length = int(handler.headers.get("Content-Length") or 0)
    if length <= 0 or length > 200_000:
        return {}
    raw = handler.rfile.read(length)
    return json.loads(raw.decode("utf-8", "replace"))


def _send_download(handler, data, filename, ctype):
    raw = data.encode("utf-8") if isinstance(data, str) else data
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Disposition", content_disposition(filename))
    handler._cors()
    handler.send_header("Content-Length", str(len(raw)))
    handler.end_headers()
    if not handler.head_only:
        handler.wfile.write(raw)


def _send_file_download(handler, path, filename, ctype):
    size = os.path.getsize(path)
    handler.send_response(200)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Disposition", content_disposition(filename))
    handler.send_header("Content-Length", str(size))
    handler._cors()
    handler.end_headers()
    if handler.head_only:
        return
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            try:
                handler.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                break


PUENTE = puente.Puente()  # entre la pagina y el programa de Linux


def _con_programa(handler, metodo, path, dato):
    if is_remote_request(handler):
        handler.send(403, '{"error":"Solo disponible desde esta PC"}')
        return True
    try:
        codigo, res = puente.pedido(PUENTE, metodo, path.removeprefix("/api/web/local/programa").strip("/"), dato)
    except (ValueError, TypeError):
        codigo, res = 400, {"error": "pedido invalido"}
    handler.send(codigo, json.dumps(res, ensure_ascii=False))
    return True


def handle_get(handler, srv, path):
    """Atiende /app/*, /youtube/ (UI unificada) y /api/web/*. Devuelve True si manejo la ruta."""
    parsed = urllib.parse.urlsplit(handler.path)
    query = urllib.parse.parse_qs(parsed.query)

    if path in ("/", "/app", "/app/", "/youtube", "/youtube/"):
        _serve_asset(handler, "index.html", "text/html; charset=utf-8")
        return True
    if path in TV_FILES or path in APP_FILES:
        _serve_asset(handler, *(TV_FILES.get(path) or APP_FILES[path]))
        return True
    if path == "/instalar":
        handler.send(200, _stremio_install_page(srv, handler.base(), is_remote_request(handler)), "text/html; charset=utf-8")
        return True
    if path.startswith("/stremio/"):
        return _handle_stremio_allinone(handler, srv, path)
    if path == "/pair":
        seg = _security_cfg(srv)
        cand = (query.get("k") or [""])[0].strip()
        if security_active(srv) and not _token_matches(cand, seg):
            handler.send(401, '{"error":"Código QR vencido o inválido."}')
            return True
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = ensure_auto_pairing_security(srv.DATOS, active=bool(seg.get("activa")))["secreto_sesion"]
        tok = _sign_session(secret, SESSION_REMEMBER_SEC)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax", f"Max-Age={SESSION_REMEMBER_SEC}"]
        if is_https:
            parts.append("Secure")
        handler.send_response(302)
        handler.send_header("Set-Cookie", "; ".join(parts))
        handler.send_header("Location", "/app/")
        handler.send_header("Content-Length", "0")
        handler.end_headers()
        return True
    if path == "/api/web/auth/status":
        ok, via = check_auth(handler, srv)
        handler.send_json({
            "active": security_active(srv),
            "authenticated": ok,
            "con_clave": bool(_security_cfg(srv).get("clave_hash")),  # si no, solo se entra escaneando el QR
            "via": via,
            "is_remote": is_remote_request(handler),
        })
        return True

    if path == "/api/web/local/pairing-token":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = ensure_auto_pairing_security(srv.DATOS, active=True)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"], "tele": seg["clave_tele"], "addon": ensure_addon_address(srv.DATOS)})
        return True

    if path.startswith("/api/web/local/programa"):
        return _con_programa(handler, "GET", path, {k: v[0] for k, v in query.items()})

    if path == "/api/web/teles" and not getattr(handler, "tele", False):
        handler.send_json(srv.TELES.estado() if srv.TELES else {"teles": [], "nuevas": []})
        return True
    if path == "/api/web/a-tiempo":
        handler.send_json(srv.arreglos.estado())
        return True
    if path == "/api/web/overview":
        handler.send_json(overview_data(srv, handler.base(), is_remote=is_remote_request(handler)))
        return True

    if path == "/api/web/buscar":
        handler.send(*buscar_videos(srv, *((query.get(k) or [""])[0] for k in ("q", "sitio", "pagina", "lang", "idiomas"))))
        return True

    if path == "/api/web/lookup":
        text = (query.get("text") or [""])[0]
        handler.send_json(lookup_chinese(srv, text))
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})", path)
    if m:
        want_en = (query.get("lang") or ["es"])[0].lower() == "en"
        res = video_playback_data(srv, m.group(1), want_en=want_en)
        if not res:
            handler.send(404, '{"error":"Video no encontrado"}')
        else:
            handler.send_json(res)
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/copia/([12])", path)
    if m:
        vp = srv.yt_video_path(m[1])
        handler.send_json(srv.COPIAS.estado(m[1], vp, int(m[2])) if vp else {"lista": False, "progreso": 0, "error": "error"})
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/en", path)
    if m:
        vid = m.group(1)
        d = srv.read_json(srv.yt_data_path(vid))
        if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
            handler.send(404, '{"error":"Subtítulos todavía no listos"}')
            return True
        en_list, en_src = english_lines(srv.yt_english(vid))
        handler.send_json({"video_id": vid, "ready": True, "en": en_list or [], "src": en_src or []})
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/vocab", path)
    if m:
        try:
            hsk_max = max(1, min(9, int((query.get("hsk_max") or ["6"])[0])))
        except ValueError:
            hsk_max = 6
        want_en = (query.get("lang") or ["es"])[0].lower() == "en"
        res = video_vocab_data(srv, m.group(1), hsk_max=hsk_max, want_en=want_en)
        if not res:
            handler.send(404, '{"error":"Video no encontrado"}')
        else:
            handler.send_json(res)
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/mp4", path)
    if m:
        vid = m.group(1)
        vp = srv.yt_video_path(vid)
        e = srv.yt_db().get(vid) or {}
        if not vp or not os.path.isfile(vp):
            handler.send(404, '{"error":"Archivo de video no disponible"}')
            return True
        ext = os.path.splitext(vp)[1].lower() or ".mp4"
        fname = safe_filename(e.get("titulo") or vid, fallback=vid) + ext
        _send_file_download(handler, vp, fname, srv.LOCAL_TYPES.get(ext, "video/mp4"))
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/srt", path)
    if m:
        vid = m.group(1)
        mode_key = (query.get("mode") or ["completo"])[0]
        if mode_key == "trad":
            mode_key = "espanol"
        if mode_key not in srv.MODES:
            mode_key = "completo"
        lang = "en" if (query.get("lang") or ["es"])[0].lower() == "en" else "es"
        colores = (query.get("colores") or ["1"])[0] != "0"
        d = srv.read_json(srv.yt_data_path(vid))
        e = srv.yt_db().get(vid) or {}
        if not d or d.get("v") != srv.DATA_VERSION or not d.get("cues"):
            handler.send(404, '{"error":"Subtítulos todavía no listos"}')
            return True
        mode = srv.MODES[mode_key]
        if lang == "en" and mode["es"]:
            d = srv.yt_english(vid)
        blocks = []
        for idx, c in enumerate(d["cues"]):
            if "idioma" in d:
                lines = [srv.one_line(c, lang, mode["es"])]
            else:
                lines = [c["zh"], mode["py"] and (c["pyc"] if colores else c["py"]), mode["es"] and c.get(lang)]
            lines = [x for x in lines if x]
            blocks.append(f"{idx + 1}\n{srv.fmt_time(c['a'])} --> {srv.fmt_time(c['b'])}\n" + "\n".join(lines) + "\n")
        srt_text = "\n".join(blocks)
        lang_tag = f".{lang}" if mode["es"] else ""
        fname = f"{safe_filename(e.get('titulo') or vid, fallback=vid)}.{mode_key}{lang_tag}.srt"
        _send_download(handler, srt_text, fname, "application/x-subrip; charset=utf-8")
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/download/apkg", path)
    if m:
        vid = m.group(1)
        lang = "en" if (query.get("lang") or ["es"])[0].lower() == "en" else "es"
        try:
            hsk_max = max(1, min(9, int((query.get("hsk_max") or ["6"])[0])))
        except ValueError:
            hsk_max = 6
        try:
            limit = max(1, min(150, int((query.get("limit") or ["60"])[0])))
        except ValueError:
            limit = 60
        vocab = video_vocab_data(srv, vid, hsk_max=hsk_max, limit=limit, want_en=(lang == "en"))
        if not vocab or not vocab.get("ready") or not vocab.get("palabras"):
            handler.send(404, '{"error":"No hay tarjetas HSK disponibles para este video"}')
            return True
        titulo = vocab["titulo"]
        deck_name = f"Zimu Stream::{safe_filename(titulo, fallback=vid, max_len=55)}"
        apkg = build_apkg_bytes(deck_name, vocab["palabras"], lang=lang)
        fname = f"{safe_filename(titulo, fallback=vid, max_len=60)} - HSK ({lang.upper()}).apkg"
        _send_download(handler, apkg, fname, "application/octet-stream")
        return True

    return False


def handle_post(handler, srv, path):
    """Atiende POST /api/web/*. Devuelve True si manejo la ruta."""
    if not path.startswith("/api/web/"):
        return False

    try:
        body = _read_json_body(handler)
    except Exception:
        handler.send(400, '{"error":"JSON inválido"}')
        return True

    if path == "/api/web/auth/login":
        ip = _client_key(handler)
        if _rate_limited(ip):
            handler.send(429, '{"error":"Demasiados intentos fallidos. Esperá 5 minutos y probá de nuevo."}')
            return True
        if not security_active(srv):
            handler.send_json({"ok": True, "via": "open"})
            return True
        pwd = str(body.get("password") or "")
        remember = bool(body.get("remember", True))
        seg = _security_cfg(srv)
        if not verify_password(pwd, seg):
            _record_login_fail(ip)
            handler.send(401, '{"error":"Clave incorrecta."}')
            return True
        _clear_login_fails(ip)
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = set_security_enabled(srv.DATOS, True)["secreto_sesion"]
        ttl = SESSION_REMEMBER_SEC if remember else SESSION_SHORT_SEC
        tok = _sign_session(secret, ttl)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax"]
        if remember:
            parts.append(f"Max-Age={SESSION_REMEMBER_SEC}")
        if is_https:
            parts.append("Secure")
        _send_json_with_cookie(handler, {"ok": True, "via": "cookie"}, "; ".join(parts))
        return True

    if path == "/api/web/auth/logout":
        _send_json_with_cookie(
            handler,
            {"ok": True},
            f"{SESSION_COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0",
        )
        return True

    if path == "/api/web/local/pairing-token":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = ensure_auto_pairing_security(srv.DATOS, active=True)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"], "tele": seg["clave_tele"], "addon": ensure_addon_address(srv.DATOS)})
        return True

    if path.startswith("/api/web/local/programa"):
        return _con_programa(handler, "POST", path, body)

    if path == "/api/web/local/renew-key":
        if is_remote_request(handler):
            handler.send(403, '{"error":"Solo disponible desde esta PC"}')
            return True
        seg = renew_access_keys(srv.DATOS)
        if hasattr(srv, "_cfg") and isinstance(srv._cfg, dict):
            srv._cfg["mtime"] = -1.0
        handler.send_json({"ok": True, "token": seg["token_stremio"]})
        return True

    if path == "/api/web/pair":
        seg = _security_cfg(srv)
        cand = str(body.get("token") or body.get("k") or _header_token_from(handler) or "").strip()
        if security_active(srv) and not _token_matches(cand, seg):
            handler.send(401, '{"error":"Código QR vencido o inválido. Escaneá de nuevo desde tu PC."}')
            return True
        secret = seg.get("secreto_sesion") or ""
        if not secret:
            secret = ensure_auto_pairing_security(srv.DATOS, active=bool(seg.get("activa")))["secreto_sesion"]
        tok = _sign_session(secret, SESSION_REMEMBER_SEC)
        is_https = (handler.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        parts = [f"{SESSION_COOKIE}={tok}", "Path=/", "HttpOnly", "SameSite=Lax", f"Max-Age={SESSION_REMEMBER_SEC}"]
        if is_https:
            parts.append("Secure")
        _send_json_with_cookie(
            handler,
            {
                "ok": True,
                "via": "token",
                "overview": overview_data(srv, handler.base(), is_remote=is_remote_request(handler)),
            },
            "; ".join(parts),
        )
        return True

    if path.startswith("/api/web/teles/"):  # las teles las suma y las saca el usuario desde la PC o el celular, no otra tele
        if getattr(handler, "tele", False) or not srv.TELES:
            handler.send(403, '{"error":"Eso se hace desde tu PC o tu celular."}')
        elif path == "/api/web/teles/conectar":
            if srv.TELES.conectar(str(body.get("id") or "")):
                handler.send_json({"ok": True})
            else:
                handler.send(409, '{"error":"La tele dejó de contestar. Abrí Zimu Stream en la tele y probá de nuevo."}')
        elif path == "/api/web/teles/quitar":
            handler.send_json({"ok": srv.TELES.quitar(str(body.get("id") or ""))})
        elif path == "/api/web/teles/direccion":
            try:
                srv.TELES.preguntar_en(str(body.get("ip") or ""))
                handler.send_json({"ok": True})
            except ValueError:
                handler.send(400, '{"error":"Copiá la dirección como la muestra la tele: 4 números con puntos."}')
        else:
            handler.send(404, '{"error":"not found"}')
        return True

    if path == "/api/web/add":
        status, data = agregar_videos(srv, str(body.get("url") or ""), "web", body)
        handler.send(status, json.dumps(data, ensure_ascii=False))
        return True

    if path == "/api/web/local/add":  # los elige la ventana de la PC, de cualquier carpeta
        if is_remote_request(handler):
            handler.send(403, '{"error":"Los videos de la PC se agregan desde Zimu Stream en la PC."}')
            return True
        try:
            found = [srv.local_elegido(str(p)) for p in body.get("archivos") or []]
        except ValueError:
            handler.send(400, '{"error":"No puedo abrir ese archivo. Sirven los videos MP4, MKV, MOV y WebM."}')
            return True
        handler.send_json({"ok": True, "added": [v for v, new in found if new], "ya": [v for v, new in found if not new]})
        return True

    if path == "/api/web/improve":  # bajar de nuevo, en 1080p, un video que quedo en baja calidad
        e = srv.yt_db().get(str(body.get("id") or "")) or {}
        if not e or e.get("borrado") or not srv.en_youtube(e):
            handler.send(404, '{"error":"Ese video no está en YouTube."}')
            return True
        # sin subtitulos: quedan los que ya tiene. El video nuevo reemplaza al anterior recien cuando termino de bajar
        res = downloader_post("/api/download", {
            "url": f"https://www.youtube.com/watch?v={e['id']}", "output_dir": srv.local_folder(), "no_playlist": True,
            "quality": "Full HD 1080p (MP4 - Recomendado)", "sub_es": False, "sub_en": False, "sub_zh": False, "sub_auto": False,
        })
        if res is None:
            handler.send(409, '{"error":"Las descargas en alta calidad están apagadas. Se prenden en Configuración > Videos, en Zimu Stream de tu PC."}')
        elif 200 <= res[0] < 300:
            handler.send_json({"ok": True, "job": res[1].get("job")})
        else:
            handler.send(res[0], json.dumps({"error": res[1].get("error") or "Error en el descargador"}, ensure_ascii=False))
        return True

    if path == "/api/web/sync":
        raw_items = body.get("videos")
        if not isinstance(raw_items, list):
            raw_items = []
        auto_download = bool(body.get("auto_download", True))
        quality = str(body.get("quality") or "Full HD 1080p (MP4 - Recomendado)")
        db = srv.yt_db()
        dl_active_ids = bajando(srv)

        already_on_pc = []
        queued_on_pc = []
        seen_req = set()
        use_dl = bool(downloader_base_url())

        for item in raw_items[:50]:
            vid = ""
            url = ""
            if isinstance(item, dict):
                vid = str(item.get("id") or "").strip()
                url = str(item.get("url") or "").strip()
            elif isinstance(item, str):
                s = item.strip()
                if srv.YT_ID.match(s):
                    vid = s
                else:
                    url = s
            e = next(iter(srv.enlaces.buscar(url)), None) if url else None
            if not vid and e and not e.no and not e.corto:
                vid = e.url[-11:] if e.sitio == "youtube" else srv.enlace_id(e.url)
            if not srv.YT_ID.match(vid) or vid in seen_req:
                continue
            seen_req.add(vid)

            existing = db.get(vid)
            if (existing and not existing.get("borrado")) or (vid in dl_active_ids):
                already_on_pc.append(vid)
                continue

            if not auto_download or len(queued_on_pc) >= 10:
                continue

            otro = e.url if e and e.sitio != "youtube" and not e.no else None
            if use_dl and not otro:
                res = downloader_post("/api/download", {**DESCARGA, "url": f"https://www.youtube.com/watch?v={vid}", "output_dir": srv.local_folder(), "quality": quality})
                if res is not None and 200 <= res[0] < 300:
                    queued_on_pc.append(vid)
                    dl_active_ids.add(vid)
                    continue
            if srv.yt_add(vid, "android", otro):
                queued_on_pc.append(vid)

        handler.send_json({
            "ok": True,
            "queued_on_pc": queued_on_pc,
            "already_on_pc": already_on_pc,
            "direccion": srv.cfg().get("direccion_fija") or "",  # si cambio, el celular pasa a usar esta sin escanear otro QR
            "overview": overview_data(srv, handler.base(), is_remote=is_remote_request(handler)),
        })
        return True

    if path == "/api/web/downloader/cancel":
        res = downloader_post("/api/cancel")
        if res is None:
            handler.send(404, '{"error":"El descargador local no está abierto."}')
        else:
            code, data = res
            handler.send(code, json.dumps(data, ensure_ascii=False))
        return True

    if path == "/api/web/downloader/queue/remove":
        res = downloader_post("/api/queue/remove", {"id": str(body.get("id") or "")})
        if res is None:
            handler.send(404, '{"error":"El descargador local no está abierto."}')
        else:
            code, data = res
            handler.send(code, json.dumps(data, ensure_ascii=False))
        return True

    if path == "/api/web/videos/delete":
        vid = str(body.get("id") or "").strip()
        if not srv.YT_ID.match(vid):
            handler.send(400, '{"error":"ID de video inválido."}')
            return True
        srv.yt_delete(vid)
        handler.send_json({"ok": True})
        return True

    if path == "/api/web/vistos":  # hasta donde se vio cada video (vistos.py)
        nuevos, db = body.get("vistos"), srv.yt_db()
        nuevos = nuevos if isinstance(nuevos, dict) else {}
        handler.send_json({"vistos": srv.VISTOS.juntar({v: x for v, x in nuevos.items() if v in db and not db[v].get("borrado")})})
        return True

    if path == "/api/web/settings":  # el idioma de la traduccion en la tele y la traduccion con IA
        cambios = {}
        if body.get("idioma_traduccion") in ("es", "en"):
            cambios["idioma_traduccion"] = body["idioma_traduccion"]
        if isinstance(body.get("traductor_ia"), bool):
            cambios["traductor_ia"] = body["traductor_ia"]
        if cambios:
            srv.guardar_ajustes(cambios)
        handler.send_json({"ok": True, "idioma_traduccion": srv.idioma(), "ia": srv.ia_estado()})
        return True

    if path in ("/api/web/realdebrid/conectar", "/api/web/realdebrid/desconectar"):
        try:
            estado = getattr(srv.arreglos.rd, path.rsplit("/", 1)[1])()
        except (OSError, ValueError, KeyError) as e:
            srv.log("RealDebrid:", type(e).__name__)
            handler.send(502, '{"error":"RealDebrid no contesta. Probá en un rato."}')
            return True
        handler.send_json({"ok": True, "realdebrid": estado})
        return True

    if path == "/api/web/playlist":
        url = str(body.get("playlist") or "").strip()
        if url and not re.search(r"[?&]list=[A-Za-z0-9_-]+", url):
            handler.send(400, '{"error":"Ese enlace no parece una playlist de YouTube."}')
            return True
        _write_config_file(srv.DATOS, {**_read_config_file(srv.DATOS), "youtube_playlist": url})
        srv._yt_wake.set()
        handler.send_json({"ok": True, "playlist": url})
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/copia/([12])", path)  # el equipo que lo pide no puede mostrar el original
    if m:
        vp = srv.yt_video_path(m[1])
        if vp:
            handler.send_json(srv.COPIAS.pedir(m[1], vp, int(m[2])))
        else:
            handler.send(404, '{"error":"Video no encontrado"}')
        return True

    m = re.fullmatch(r"/api/web/video/([A-Za-z0-9_-]{11})/anki", path)
    if m:
        vid = m.group(1)
        e = srv.yt_db().get(vid)
        if not e or e.get("borrado"):
            handler.send(404, '{"error":"Video no encontrado"}')
            return True
        if not srv.cfg()["anki"]["activo"]:
            handler.send(400, '{"error":"La sincronización automática con Anki está desactivada en config.json."}')
            return True
        srv.anki_enqueue("movie", srv.YT_PREFIX + vid, 0)
        handler.send_json({"ok": True, "mensaje": "Anotado para agregar a tu Anki (se escribe cuando cierres Anki)."})
        return True

    handler.send(404, '{"error":"Ruta no encontrada"}')
    return True


DESCARGA = {"quality": "Full HD 1080p (MP4 - Recomendado)", "no_playlist": True, "sub_es": True, "sub_en": True, "sub_zh": True, "sub_auto": True}


def bajando(srv):
    """Los de YouTube que el descargador ya tiene en marcha o en cola."""
    st = downloader_status()
    return {v for j in [st["current"], *st["queue"]] if isinstance(j, dict) for v in srv.yt_parse_ids(str(j.get("url") or ""))}


def agregar_videos(srv, texto, origen, opciones=None):
    """Agrega los videos que haya en un texto: un link pelado o el mensaje entero que copio la app al compartir. Los de YouTube los baja
    el descargador, si esta prendido; los demas, el propio addon. Devuelve (codigo, respuesta)."""
    en = (opciones or {}).get("idioma") == "en"
    if not texto.strip():
        return 400, {"error": "Paste a video link first." if en else "Pegá primero el link de un video."}
    videos = srv.videos_en(texto)
    if not videos:
        return 400, {"error": srv.por_que_no(texto, en)}
    out = {"ok": True, "via": "addon", "added": [], "ya": [], "total_ids": len(videos), "sitios": list(dict.fromkeys(e.nombre for e in videos.values()))}
    db, en_marcha = srv.yt_db(), bajando(srv)
    for vid, e in videos.items():
        antes = db.get(vid) or {}
        if antes.get("estado") == "listo" and not antes.get("borrado") and srv.yt_video_path(vid):
            out["ya"].append(vid)
            continue
        if e.sitio == "youtube" and downloader_base_url():
            if vid in en_marcha:  # el celular lo pide de nuevo si se corto antes de que le llegara la respuesta
                out["via"] = "descargador"
                out["added"].append(vid)
                continue
            pedido = {**DESCARGA, **{k: v for k, v in (opciones or {}).items() if k in DESCARGA or k == "cookie_mode"}}
            res = downloader_post("/api/download", {**pedido, "url": e.url, "output_dir": srv.local_folder()})
            if res is not None:
                if not 200 <= res[0] < 300:
                    return res[0], {"error": res[1].get("error") or "Error en el descargador"}
                out.update(via="descargador", job=res[1].get("job"))
                out["added"].append(vid)
                continue
            out["tip"] = ("High quality downloads are off: turn them on in Settings > Videos." if en else
                          "Las descargas en alta calidad están apagadas: se prenden en Configuración > Videos.")
        if srv.yt_add(vid, origen, None if e.sitio == "youtube" else e.url, buscador.ficha(e.url)):
            out["added"].append(vid)
    return 200, out


def buscar_videos(srv, q, sitio, pagina, idioma, idiomas):
    """Lo que encuentra uno de los sitios del buscador (buscador.py), y cuales ya estan en la biblioteca. idiomas: "todos", o lo hablado en
    chino. Que un sitio no conteste no es una falla de esta PC: va con codigo 200, y la pantalla sigue con los demas."""
    if sitio == "preparar":  # todavia esta escribiendo
        srv.ia_alistar()
        return 200, "{}"
    q, idioma = re.sub(r"\s+", " ", q).strip()[:100], "en" if idioma.lower() == "en" else "es"
    if not q or sitio not in buscador.SITIOS:
        return 400, '{"error":"No entendí qué hay que buscar."}'
    try:
        d = buscador.buscar(sitio, q, min(buscador.PAGINAS, int(pagina)) if re.fullmatch(r"[1-9]\d?", pagina) else 1, idioma, srv.ydl,
                            lambda texto: srv.en_chino(texto, idioma), idiomas == "todos")
    except buscador.NoContesta as e:
        srv.log("Buscador:", sitio, "no contesto:", str(e)[:200])
        d = {"sitio": sitio, "nombre": buscador.NOMBRES[sitio], "buscado": "", "mas": False, "videos": [], "fallo": True}
    db, videos = srv.yt_db(), []
    for v in d["videos"]:
        vid = v["url"][-11:] if sitio == "youtube" else srv.enlace_id(v["url"])
        videos.append({**v, "id": vid, "esta": bool(db.get(vid)) and not db[vid].get("borrado")})
    return 200, json.dumps({**d, "videos": videos}, ensure_ascii=False)


def handle_share(handler, srv, query):
    """Atiende /youtube/compartir (Android Compartir -> Zimu Stream)."""
    texto = " ".join((query.get(k) or [""])[0] for k in ("url", "text", "title")).strip()
    status, d = agregar_videos(srv, texto, "compartido")
    msg = (
        d["error"] if status != 200 else
        "Descargando en tu PC en HD con sus subtítulos." if d["via"] == "descargador" else
        "Agregado. Va a aparecer acá y en Stremio." if d["added"] else
        "Ese video ya estaba en la lista."
    )
    return handler.redirect("/youtube/?ok=" + urllib.parse.quote(msg))
