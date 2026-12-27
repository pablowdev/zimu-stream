"""
Los subtitulos de los videos de la app que no estan en chino: los de cualquier sitio y los archivos del usuario, tambien las peliculas.

Lo que sale tiene la forma de los subtitulos chinos (server.stage1_cues): `zh` es el original, en el idioma que diga `idioma`, y `py`
tiene algo si hace falta traducirlo. Asi la IA, la pagina, la tele y el celular los usan igual.

1. Los que ya van a tiempo: los del autor del video y los que el archivo trae adentro.
2. Los que puede que no: un .srt al lado del video y, si es una pelicula o un capitulo conocido, los de OpenSubtitles. Se escuchan unos
   pedazos del video y se los acomoda (arreglo.py).
3. Si no hay ninguno que vaya, se escribe escuchando todo. Con eso ya se sabe cuando se dice cada cosa: si habia uno en el idioma del
   usuario, se le ponen esos tiempos; si no, se traduce.
"""
import collections
import contextlib
import functools
import math
import os
import re
import subprocess
import tempfile
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import requests

import arreglo
import fuente
from arreglo import DE_LA_PC, lengua, mover, traduccion
from fuente import palabras

Texto = collections.namedtuple("Texto", "leng lineas de")  # de: ver DE_DONDE en la pagina ("autor", "adentro", "archivo", "internet", "escuchado")


# ---------------------------------------------------------------- que pelicula es
Obra = collections.namedtuple("Obra", "kind titulo anio temporada capitulo version")  # version: el nombre dice de que copia es
ADELANTE = re.compile(r"^(?:\s*(?:\[[^\]]*\]|www\.\S+\s*-?))+\s*", re.I)  # "[Grupo] Peli", "www.sitio.com - Peli"
CAPITULO = re.compile(r"(?:^|[ ._\-\[(])(?:s(\d{1,2})[ ._-]*e(\d{1,3})|(\d{1,2})x(\d{2,3}))(?!\d)", re.I)
ANIO = re.compile(r"[ ._\-\[(]((?:19|20)\d\d)(?![\dp])")
CALIDAD = re.compile(r"[ ._\-\[(](?:\d{3,4}p|[48]k|uhd|[xh]\.?26[45]|hevc|xvid|divx|(blu-?ray|b[dr]-?rip|web-?dl|web-?rip|hdtv|hd-?rip|dvd-?rip|remux))(?![a-z0-9])", re.I)


# Los archivos de video que se toman (los mismos que LOCAL_TYPES, en server.py, y VIDEO_TYPES, en panel_control.py)
VIDEOS = (".mp4", ".m4v", ".mov", ".mkv", ".webm", ".avi", ".ts", ".m2ts", ".wmv", ".mpg", ".mpeg", ".flv")


def que_es(archivo):
    """La pelicula o el capitulo que dice el nombre de un archivo, como los que circulan: "The.Matrix.1999.1080p.BluRay.x264-GRUPO.mkv",
    "Dark S01E02.mp4", "Amelie (2001).mkv". None si parece un video cualquiera: "Vacaciones 2019.mp4" no se le pregunta a nadie."""
    n = ADELANTE.sub("", os.path.splitext(os.path.basename(archivo))[0])
    cap, marcas = CAPITULO.search(n), list(CALIDAD.finditer(n))
    fin = min([len(n)] + [m.start() for m in marcas])
    anios = [m for m in ANIO.finditer(n[:cap.start() if cap else fin]) if m.start() > 0]
    if cap:
        corte = anios[-1].start() if anios else cap.start()
    elif anios and (marcas or n[anios[-1].start()] in "[("):
        corte = anios[-1].start()
    elif any(m[1] for m in marcas):  # sin el año, solo si dice de donde salio: "1080p" lo dice cualquier video bajado
        corte = fin
    else:
        return None
    t = n[:corte]
    t = re.sub(r"\s+", " ", t if " " in t.strip() else re.sub(r"[._]+", " ", t)).strip(" -.").rstrip("[( ")
    if not palabras(t):
        return None
    t = t.title() if t.islower() else t
    anio = int(anios[-1][1]) if anios else 0
    if cap:
        return Obra("series", t, anio, int(cap[1] or cap[3]), int(cap[2] or cap[4]), bool(marcas))
    return Obra("movie", t, anio, 0, 0, bool(marcas))


def titulo(archivo):
    """Para la lista: "The Matrix (1999)", "Dark 1x02". "" si el nombre del archivo ya esta bien como esta."""
    o = que_es(archivo)
    if not o or not (o.version or o.kind == "series"):
        return ""
    return f"{o.titulo} {o.temporada}x{o.capitulo:02d}" if o.kind == "series" else f"{o.titulo} ({o.anio})" if o.anio else o.titulo


def buscar(srv, archivo, dura):
    """(kind, id) de esa pelicula o capitulo en Stremio, para pedir sus subtitulos. None si no se conoce."""
    o = que_es(archivo)
    if not o or dura < (480 if o.kind == "series" else 2400):
        return None
    url = f"{srv.CINEMETA}/catalog/{o.kind}/top/search={urllib.parse.quote(o.titulo)}.json"
    metas = [m for m in requests.get(url, timeout=15).json().get("metas") or [] if re.fullmatch(r"tt\d+", str(m.get("id")))]
    junto = lambda x: "".join(p for p in palabras(x or "") if p != "and")  # "Ocean's Eleven" es "Oceans.Eleven"
    anio = lambda m: int((re.match(r"\d{4}", str(m.get("releaseInfo") or m.get("year") or "")) or ["0"])[0])
    cerca = lambda m: not o.anio or abs(anio(m) - o.anio) <= 1
    m = next((m for m in metas if cerca(m) and junto(m.get("name")) == junto(o.titulo)), None)
    if not m and (o.anio or o.kind == "series"):  # el titulo puede estar en otro idioma. Si se equivoca, al escuchar no coincide
        m = next((m for m in metas[:3] if cerca(m)), None)
    return m and (o.kind, m["id"] + (f":{o.temporada}:{o.capitulo}" if o.kind == "series" else ""))


# ---------------------------------------------------------------- los subtitulos que tiene
COMUNES = {
    "es": "que de no la el es y en lo un por qué una te los se con para mi está si bien pero yo eso", "en": "the you i to a it and of is that in what we me this he for my on have do not",
    "fr": "je de pas est le vous la tu que il et un les ce ne en on une c'est qui pour des", "pt": "que não o de é a você e eu um se do para uma com está isso ele os por",
    "it": "che non di è la il un e per sono mi ho una lo si ma ti cosa con sei", "de": "ich sie das ist du nicht die es und der wir was ein in zu er mir den mit",
}
NOMBRES = {"español": "es", "espanol": "es", "spanish": "es", "castellano": "es", "latino": "es", "english": "en", "ingles": "en", "inglés": "en", "chinese": "zh", "french": "fr",
           "français": "fr", "portuguese": "pt", "português": "pt", "italian": "it", "italiano": "it", "german": "de", "deutsch": "de", "japanese": "ja", "korean": "ko", "russian": "ru"}
PARA_SORDOS = re.compile(r"\bsdh\b|\bcc\b|hearing", re.I)
FORZADOS = re.compile(r"forced|forzad|\bsigns?\b", re.I)
LATINO = re.compile(r"lat(?:in|am|\b)|419|mex", re.I)
DE_TEXTO = (".srt", ".ass", ".ssa", ".vtt")


def en_que_idioma(srv, lineas):
    """Por las palabras mas comunes; "" si no se sabe."""
    if srv.han_ratio(lineas) > 0.5:
        return "zh"
    dichas = collections.Counter(p for c in lineas[:400] for p in re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", " ".join(c["lines"]).lower()))
    notas = {leng: sum(dichas[p] for p in comunes.split()) / max(1, sum(dichas.values())) for leng, comunes in COMUNES.items()}
    mejor = max(notas, key=notas.get)
    return mejor if notas[mejor] > 0.15 else ""


def leer(srv, archivo):
    """Las lineas de un archivo de subtitulos."""
    if archivo.lower().endswith(".srt"):
        return srv.read_srt_file(archivo)
    p = subprocess.run([fuente._programa("ffmpeg"), "-nostdin", "-v", "error", "-i", archivo, "-f", "srt", "-"], capture_output=True, timeout=60,
                       creationflags=fuente.SIN_VENTANA)
    return srv.parse_srt(p.stdout.decode("utf-8", "replace"))


def leer_texto(srv, texto, tipo):
    """Lo mismo, de los subtitulos que manda un sitio. tipo: "srt", "vtt", "ass"."""
    if tipo == "srt":
        return srv.parse_srt(texto)
    fd, tmp = tempfile.mkstemp(suffix="." + tipo)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texto)
        return leer(srv, tmp)
    finally:
        os.remove(tmp)


def rodante(lineas):
    """Los automaticos de YouTube repiten cada renglon mientras avanzan: no sirven."""
    textos = [" ".join(c["lines"]) for c in lineas]
    repite = sum(len(b) > 1 and (b.startswith(a) or a.endswith(b)) for a, b in zip(textos, textos[1:]))
    return max(repite, 1.5 * sum(c["b"] - c["a"] < 60 for c in lineas)) > 0.3 * len(lineas)


def al_lado(path):
    """Los archivos de subtitulos de un video: los que se llaman como el y, si esta solo en su carpeta, tambien los demas y los de la
    carpeta Subs. [(idioma que dice el nombre o "", archivo)]"""
    carpeta, nombre = os.path.dirname(path), os.path.splitext(os.path.basename(path))[0].lower()
    listar = lambda d: sorted(os.path.join(d, x) for x in (os.listdir(d) if os.path.isdir(d) else ()))
    try:
        todos = listar(carpeta)
        solo = sum(os.path.splitext(x)[1].lower() in VIDEOS for x in todos) == 1 and len(todos) < 60
        otros = [x for d in todos if solo and os.path.basename(d).lower() in ("subs", "subtitles", "subtitulos", "subtítulos") for x in listar(d)]
    except OSError:
        return []
    out = []
    for x in todos + otros:
        base, ext = os.path.splitext(os.path.basename(x).lower())
        suyo = base == nombre or base.startswith(nombre + ".")
        if ext in DE_TEXTO and (suyo or solo):
            resto = re.split(r"[ ._\-()\[\]]+", base[len(nombre):] if suyo else base)
            dice = next((k for p in reversed(resto) for k in [NOMBRES.get(p) or (lengua(p) if suyo or len(p) == 3 else "")] if k), "")
            if not FORZADOS.search(" ".join(resto)):
                out.append((dice, x))
    return out


def adentro(srv, path, f, cuales=None):
    """Los subtitulos que el archivo trae adentro: [(idioma, "adentro", funcion que los lee)]. El primero de cada idioma, el mas completo."""
    def sacar(pista):
        fd, tmp = tempfile.mkstemp(suffix=".srt")
        os.close(fd)
        try:
            subprocess.run([fuente._programa("ffmpeg"), "-nostdin", "-v", "error", "-y", "-i", path, "-map", f"0:{pista}", "-f", "srt", tmp], capture_output=True,
                           timeout=1800, creationflags=fuente.SIN_VENTANA)
            return srv.read_srt_file(tmp)
        finally:
            os.remove(tmp)

    pistas = [t for t in f["texto"] if not t["forzado"]]
    pistas.sort(key=lambda t: (bool(PARA_SORDOS.search(t["titulo"])), not LATINO.search(t["titulo"]), t["pista"]))
    out = [(lengua(t["lengua"]), "adentro", lambda n=t["pista"]: sacar(n)) for t in pistas if lengua(t["lengua"]) and (not cuales or lengua(t["lengua"]) in cuales)]
    if not out and len(pistas) == 1 and not lengua(pistas[0]["lengua"]):  # no dice en que idioma esta
        lineas = sacar(pistas[0]["pista"])
        dice = en_que_idioma(srv, lineas)
        out = [(dice, "adentro", lambda: lineas)] if dice and (not cuales or dice in cuales) else []
    return out


def del_sitio(srv, info):
    """Los que subio el autor, en cualquier sitio."""
    claves = sorted((info or {}).get("subtitles") or {}, key=lambda k: not LATINO.search(k))
    return [(leng, "autor", lambda k=k: srv.yt_fetch_track(info, k)) for k in claves for leng in [lengua(k) or lengua(k.split("-")[0])] if leng]


# ---------------------------------------------------------------- en que idioma se habla
def que_se_habla(modelo, path, f, pista):
    """Escucha hasta ocho pedazos repartidos: {idioma: cuanto se hablo}. Vacio si nadie habla."""
    import numpy as np
    from faster_whisper.vad import get_speech_timestamps

    largo, dura = 30.0, f["dura"] or 30.0
    cuantos, votos = min(8, max(1, math.ceil(dura / largo))), collections.Counter()
    for corre in (0.5, 0.15):
        donde = [max(0.0, dura - largo) * (k + corre) / cuantos for k in range(cuantos)]
        with ThreadPoolExecutor(4) as h:
            sonidos = [x for x in h.map(lambda d: _pedazo(path, d, min(largo, dura - d), pista), donde) if len(x)]
        for so in sonidos:
            voz = get_speech_timestamps(so)
            seg = sum(v["end"] - v["start"] for v in voz) / 16000
            if seg >= 1.5:
                cual, seguro, _ = modelo.detect_language(np.concatenate([so[v["start"]:v["end"]] for v in voz]))
                votos[cual] += seguro * min(seg, 10)
        if votos or dura < 120:
            break
    return votos


def _pedazo(path, desde, largo, pista):
    try:
        return fuente.pedazo(path, desde, largo, pista["pista"])[0]
    except RuntimeError:  # justo al final puede no haber nada
        return ()


def es_chino(votos, en_chino):
    """Con una parte alcanza: en una clase de chino se habla mas en otro idioma. Si ademas trae subtitulos en chino, con menos."""
    return votos["zh"] + votos["yue"] >= (0.08 if en_chino else 0.2) * sum(votos.values()) > 0


SOBRE_CHINO = re.compile(r"[㐀-鿿]|chin(?:o|a|ese)\b|mandar[ií]n|\bhsk\b|pinyin", re.I)


def sin_escuchar(info, titulo, en_chino):
    """El idioma en que se habla, si alcanza con lo que dice el sitio o con el titulo; "" si hay que escucharlo. Las clases de chino suelen
    decir que son en ingles."""
    dice, sobre_chino = lengua(info.get("language")) or lengua((info.get("language") or "").split("-")[0]), bool(SOBRE_CHINO.search(titulo))
    return "zh" if dice == "zh" or (sobre_chino and en_chino) else "" if sobre_chino else dice


def corrimiento(srv, vid, path, f, habla, textos):
    """Algunos sitios (TED) dan los subtitulos corridos respecto del video, todos lo mismo. Se escuchan unos pedazos para saber cuanto.
    Devuelve el mapa para mover(), o None si no se pudo saber."""
    with tempfile.TemporaryDirectory() as carpeta:
        suyos = []
        for t in textos:
            suyos.append((t.leng, os.path.join(carpeta, f"{t.leng}.srt")))
            with open(suyos[-1][1], "w", encoding="utf-8") as x:
                x.write("\n".join(f"{k}\n{srv.fmt_time(c['a'])} --> {srv.fmt_time(c['b'])}\n" + "\n".join(c["lines"]) + "\n" for k, c in enumerate(t.lineas, 1)))
        a = srv.arreglos
        fuente.principal(f)["lengua"] = habla
        ref = a._referencia(a.propio(vid, path, habla, suyos), path, f) if suyos else None
    if ref:
        srv.log(f"Subtítulos {vid}: los del sitio estaban corridos {[round(x.corrimiento, 1) for x in ref['mapa']]} s, coinciden {ref['coincide']:.0%}")
    return ref and ref["mapa"]


# ---------------------------------------------------------------- todo junto
def _bien(leer_):
    """Las lineas de unos subtitulos, si sirven; None si no."""
    try:
        x = arreglo.sin_propaganda(leer_())
    except Exception:  # uno que no se puede leer no frena a los demas
        return None
    return x if len(x) >= 3 and not rodante(x) else None


def hecho_a_maquina(srv, t, o):
    """El descargador completa los .es.srt que el sitio no trae con la traduccion rapida del ingles. Se los reconoce haciendola de nuevo."""
    if t.de != "archivo" or (t.leng, o.leng) != ("es", "en"):
        return False
    pares = [(en, arreglo._para_traducir(c)) for c, en in zip(t.lineas, srv.assign(t.lineas, o.lineas)) if len(en.split()) >= 3]
    pares = pares[::max(1, len(pares) // 24)][:24]
    plano = lambda x: "".join(palabras(x))
    return len(pares) >= 3 and sum(plano(a) == plano(b) for a, (_, b) in zip(srv.mt_lines([en for en, _ in pares], "en"), pares)) >= len(pares) / 2


def datos(srv, vid, habla, t, o, escritas=None):
    """t: en el idioma del usuario, hecho por personas, o None. o: el original, u otro del que se traduce, o None. escritas: `o` ya traducido."""
    a, suyo, vacia = srv.arreglos, srv.idioma(), {"zh": "", "py": "", "pyc": "", "en": "", "en_src": "", "es": "", "es_src": ""}
    if t and o and hecho_a_maquina(srv, t, o):
        t = None
    if t:
        original, cues = o.leng if o else suyo if habla in ("", suyo) else "", []
        for c, otro in zip(t.lineas, srv.assign(t.lineas, o.lineas) if o else [""] * len(t.lineas)):
            texto = "\n".join(c["lines"])
            if palabras(texto):
                zh = otro or (" ".join(c["lines"]) if original == suyo else "")
                cues.append({"a": c["a"], "b": c["b"], **vacia, "zh": zh, "py": "·" if zh else "", suyo: texto, suyo + "_src": suyo})
    else:
        original = o.leng if o else ""
        cues = escritas or (a._texto_nuevo(o.lineas, o.leng, suyo, a._rapida(o.lineas, o.leng, suyo)) if o else [])
    if original in ("es", "en"):
        for c in cues:
            if c["zh"] and not c[original]:
                c.update({original: c["zh"], original + "_src": original})
    personas = sum(c[suyo + "_src"] == suyo for c in cues)
    d = {"v": srv.DATA_VERSION, "src": f"youtube:{vid}", "idioma": original, "habla": habla, "subs_de": (t or o).de if t or o else "", "ingles": {}, "maquina": [],
         "es_info": {"lineas": {"espanol_humano" if suyo == "es" else "ingles_humano": personas, "traducidas": len(cues) - personas}}, "es_done": True, "cues": cues}
    if "en" in (original, suyo):
        d["en_done"] = True
    return d


def preparar(srv, vid, path, info, titulo="", lados=(), avisar=lambda parte, d: None):
    """Los datos del video, o None si es en chino: de eso se ocupa server.yt_en_chino. info: lo que dice el sitio ({} si es un archivo);
    lados: ver al_lado; avisar(parte, datos): mientras escribe, cuanto lleva y lo que ya se puede mirar."""
    a, suyo = srv.arreglos, srv.idioma()
    try:
        f = fuente.ficha(path)
    except RuntimeError:  # no se puede leer el video: que lo diga quien lo necesite
        return None
    lados = [(dice or en_que_idioma(srv, leer(srv, p)), p) for dice, p in lados]
    pista, hay = fuente.principal(f), collections.defaultdict(list)
    for leng, de, leer_ in del_sitio(srv, info) + adentro(srv, path, f):
        hay[leng].append((de, leer_))
    firme = functools.lru_cache(None)(lambda leng: next((Texto(leng, x, de) for de, leer_ in hay.get(leng, ()) for x in [_bien(leer_)] if x), None))
    with contextlib.ExitStack() as pila:
        abierto = []

        def modelo():  # se abre solo si hace falta
            if not abierto:
                abierto.append(pila.enter_context(a._oyente()))
            return abierto[0]

        en_chino = "zh" in hay or any(leng == "zh" and srv.usable_zh(leer(srv, p)) for leng, p in lados)
        habla = sin_escuchar(info, titulo, en_chino)
        if not habla and pista:
            votos = que_se_habla(modelo(), path, f, pista)
            habla = "zh" if es_chino(votos, en_chino) else votos.most_common(1)[0][0] if votos else ""
            srv.log(f"Subtítulos {vid}: se habla en {habla or 'nada'}", dict((k, round(v)) for k, v in votos.most_common(4)))
        if habla == "zh":
            return None
        if hay and habla and pista and info.get("extractor_key") not in (None, "Youtube"):
            mapa = corrimiento(srv, vid, path, f, habla, [x for x in map(firme, dict.fromkeys((habla, "en", suyo))) if x])
            if mapa:
                del_sitio_tal_cual = firme
                firme = lambda leng: (lambda x: x and x._replace(lineas=mover(x.lineas, mapa)))(del_sitio_tal_cual(leng))
        t = firme(suyo)
        if t:
            return datos(srv, vid, habla, t, firme(habla) if habla != suyo else None)
        o = firme(habla) or firme("en") or next((x for x in map(firme, list(hay)) if x), None)
        try:
            buscado = None if info else buscar(srv, path, f["dura"])
        except (OSError, ValueError):  # sin internet
            buscado = None
        escribiendo = lambda parte, cues: avisar(parte, {**datos(srv, vid, habla, None, Texto(habla, [], "escuchado"), [dict(c) for c in cues]), "parcial": True})
        r = a.propio(vid, path, habla, [x for x in lados if x[0]], buscado, escribiendo)
        # un subtitulo corto no alcanza para compararlo: se ve si va con lo que se dice
        cortos = [Texto(suyo, x, "archivo") for leng, p in lados if leng == suyo for x in [_bien(lambda: leer(srv, p))] if x and len(x) < 40]
        va_corto = lambda o: next((t for t in cortos if arreglo.cubre(o.lineas, t.lineas) >= 0.6), None)
        de = lambda sub: "archivo" if sub["url"].startswith(DE_LA_PC) else "internet"

        def el_suyo(o):
            x = traduccion(o.lineas, a._opciones(r, suyo, 30)) if len(o.lineas) >= 40 else None
            return Texto(suyo, mover(x[0].lineas, x[1]), de(x[0].sub)) if x else va_corto(o)

        if o:  # hay uno a tiempo, en otro idioma: con sus tiempos se acomoda el del usuario, si existe
            return datos(srv, vid, habla, el_suyo(o), o)
        if not habla:  # nadie habla: a lo sumo, los carteles que alguien haya escrito
            return datos(srv, vid, habla, cortos[0] if cortos else None, None)
        modelo()
        pista["lengua"] = habla  # lo que dice el archivo puede estar mal
        ref = a._referencia(r, path, f) if r["como"] != "escrito" else None
        if ref:
            va, original = a._en_el_suyo(r, ref), Texto(ref["leng"], mover(ref["opcion"].lineas, ref["mapa"]), de(ref["opcion"].sub))
            srv.log(f"Subtítulos {vid}: {ref['como']}, corridos {[round(x.corrimiento, 1) for x in ref['mapa']]} s, coinciden {ref['coincide']:.0%}")
            return datos(srv, vid, habla, Texto(suyo, va[0], de(va[1])) if va else None, original if ref["leng"] != suyo or not va else None)
        a._escribir(r, path, f)
        cues = srv.read_json(a.texto(r["clave"]))["cues"]
        o = Texto(habla, [{"a": c["a"], "b": c["b"], "lines": [c["zh"]]} for c in cues], "escuchado")
        return datos(srv, vid, habla, el_suyo(o) if habla != suyo else None, o, cues)


def para_chino(srv, vid, path, ya):
    """Lo que ayuda cuando el video es en chino y es un archivo: (subtitulo chino a tiempo o None, de donde salio, {"es": [...], "en": [...]}).
    Los otros van como los pide server._aligned: [(nombre, funcion que los lee)]. ya: si el chino ya se tiene."""
    mas = {"es": [], "en": []}
    try:
        f = fuente.ficha(path)
    except RuntimeError:
        return None, "", mas
    for leng, _, leer_ in adentro(srv, path, f, ("es", "en") if ya else ("zh", "es", "en")):
        if leng == "zh":
            x = _bien(leer_)
            if x and srv.usable_zh(x) and "zh" not in mas:
                mas["zh"] = (x, "adentro")
        else:
            mas[leng].append(("adentro", leer_))
    try:
        buscado = buscar(srv, path, f["dura"])
        if buscado:
            for leng, codigos in (("es", srv.ES_CODES), ("en", srv.EN_CODES)):
                mas[leng] += srv._os_sources(*buscado, codigos, {}, 3)
            pista, a = fuente.principal(f), srv.arreglos
            if not ya and "zh" not in mas and pista:
                r, pista["lengua"] = a.propio(vid, path, "zh", (), buscado), "zh"
                ref = a._referencia(r, path, f) if "zh" in a._hay(r) else None
                if ref and ref["leng"] == "zh":
                    mas["zh"] = (mover(ref["opcion"].lineas, ref["mapa"]), "internet")
    except arreglo.Cede:
        raise
    except Exception as e:  # sin esto se transcribe, como siempre
        srv.log(f"Subtítulos {vid}: sin los de internet:", repr(e)[:200])
    x, de = mas.pop("zh", (None, ""))
    return x, de, mas
