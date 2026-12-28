"""El buscador: encuentra videos en varios sitios para agregarlos sin tener que ir a buscar el link. Lo usan la PC, el celular y la tele
(GET /api/web/buscar). A cada sitio se le pregunta por separado: aparece apenas contesta, y si alguno no anda no frena a los demas.

La app es para estudiar chino: se busca con las palabras en chino y se muestran los videos hablados en chino, salvo que se pidan todos los
idiomas (ver hablado).

Entran los sitios que dejan buscar sin cuenta y sin tener que hacerse pasar por nadie, igual que en enlaces.py. Si uno pide una verificacion
no se la contesta: no aparece, y listo. Lo que se muestra pasa antes por enlaces.reconocer, asi todo lo que aparece se puede agregar.
"""
import collections
import html
import json
import re
import threading
import time
import unicodedata

import requests

import enlaces

DE_A = 20  # resultados por pagina
PAGINAS = 5
MINUTOS = 10  # lo que se acuerda de una busqueda: volver a hacerla no le pregunta de nuevo al sitio
BASTAN = 8  # con tantos hablados en chino, los dudosos no hacen falta
CHINO = "zh-CN"  # el "idioma" con el que se les pregunta a los sitios cuando se busca solo en chino
SOLO_EN_CHINO = ("bilibili", "cctv")  # con palabras en otro idioma casi no encuentran nada
SIN_CHINO = ("rtve", "niconico")  # en español y en japones: solo aparecen cuando se busca en cualquier idioma


class NoContesta(Exception):
    pass


def _traer(url, **que):
    r = requests.get(url, params=que, headers={"User-Agent": "ZimuStream"}, timeout=12)
    r.raise_for_status()
    return r


def _json(url, **que):
    return _traer(url, **que).json()


def _segundos(texto):
    """"1:31:54", "607:34" o "6:5" a segundos (0 si no dice)."""
    n = 0
    for x in re.split("[:.]", texto) if re.fullmatch(r"\d+(?:[:.]\d\d?){1,2}", texto or "") else ():
        n = n * 60 + int(x)
    return n


# ---- En que idioma se habla. Los sitios no lo dicen: se deduce del titulo, del canal y, en Bilibili, de la categoria y las etiquetas.
_HAN, _KANA, _HANGUL = re.compile("[\u3400-\u9fff]"), re.compile("[\u3041-\u3096\u30a1-\u30fa]"), re.compile("[\uac00-\ud7a3]")
_MANDARIN = re.compile("国语|國語|普通话|普通話|中文配音|国配|國配|中配|中文版|中文[儿兒]歌")
_CANTONES = re.compile("粤[语語配]|粵[語配]|广东话|廣東話|[嘅咗唔佢哋冇咁啲嚟喺嗰嘢瞓諗]|\\btvb\\b", re.I)
# los que son para aprender suelen tener el titulo en ingles
_CLASES = re.compile(r"\bhsk\b|\bmandarin\b|\b(?:slow|learn|learning|study|spoken|beginner|intermediate|advanced|comprehensible|in) chinese\b|"
                     r"\bchinese (?:listening|stor(?:y|ies)|podcast|lessons?|vlog|conversations?|dialogues?|reading|comprehensible|immersion|for beginners)\b|"
                     "学中文|學中文|中文[听聽]力|[汉漢][语語]", re.I)
_OTRO = re.compile("(?:英|日|韩|韓|法|德|俄|泰|西班牙|意大利|葡萄牙|阿拉伯|越南)[语語文]|[美日韩韓英泰][剧劇]|日漫|[生熟]肉|原[声聲]|机翻|機翻|海外剧|欧美电影|日本电影|其他国家|连载动画|完结动画")
_SUBTITULADO = re.compile("(?:中文|中英|中日|中韩|中韓|英文|双语|雙語)字幕|中字|中文翻[译譯]|繁中|[简簡]中")
_SIN_HABLA = re.compile("[纯純轻輕][音][乐樂]|背景音[乐樂]|助眠|白噪音|asmr|伴奏|[钢鋼]琴|bgm|音效|叫[声聲]|[无無][对對]白|演唱|翻唱|歌[词詞]|放[松鬆]音[乐樂]|[猫貓](?:的)?音[乐樂]|"
                        r"[给給][猫貓狗]看|\bmv\b|\bmad\b|music video|official (?:video|audio)|音乐综合|音乐现场|演奏|vocaloid|舞蹈|宅舞|鬼畜|mmd", re.I)


def hablado(titulo, canal="", marcas="", busca=""):
    """2: hablado en chino, hasta donde se puede saber. 1: capaz que no, o casi no se habla (musica). 0: en otro idioma.
    marcas: categoria y etiquetas. busca: lo que se busco, porque quien busca canciones quiere canciones."""
    todo, claro = f"{titulo} {canal}", _MANDARIN.search(f"{titulo} {canal} {marcas}")
    han, otras = len(_HAN.findall(titulo)), len(re.findall(r"[^\W\d_]", titulo))
    if len(_KANA.findall(todo.replace("の", ""))) > 1 or len(_HANGUL.findall(todo)) > han:  # の solo: en China lo usan de adorno
        return 0
    if _CANTONES.search(todo) and not claro:
        return 0
    if _CLASES.search(todo) or claro:
        return 2
    if not han:
        return int(len(_HAN.findall(canal)) > 1)
    if (_OTRO.search(f"{todo} {marcas}") and not _OTRO.search(busca)) or _SUBTITULADO.search(todo):
        return 1
    if _SIN_HABLA.search(f"{todo} {marcas.split(' · ')[0]}") and not re.search("歌|[乐樂]|琴|舞|asmr|mv", busca, re.I):
        return 1
    return 2 if han > 1 and (han >= otras / 4 or len(_HAN.findall(canal)) > 1) else 1


# ---- Los sitios. Cada uno devuelve [(link, titulo, canal, segundos, foto, vistas)], con None donde no dice. Al final puede ir una marca mas: la
# categoria y las etiquetas, o si es en chino o no, donde el sitio lo dice
def _youtube(q, pagina, idioma, ydl, *_):
    n = 2 * DE_A if idioma == CHINO else DE_A  # con una sola letra (猫) la mitad son en japones: se piden mas, y se eligen
    with ydl({"extract_flat": True, "extractor_args": {"youtube": {"lang": [idioma]}}}) as y:  # titulos en ese idioma, si los hay
        lista = list(y.extract_info(f"ytsearch{n * pagina}:{q}", download=False).get("entries") or [])[n * (pagina - 1):]
    return [("" if v.get("live_status") in ("is_live", "is_upcoming") else "https://www.youtube.com/watch?v=" + v["id"], v.get("title"),
             v.get("channel") or v.get("uploader"), v.get("duration"), f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", v.get("view_count")) for v in lista]


# La pagina de Bilibili trae los resultados adentro: window.__pinia=(function(a,b,c){return {…}}(1,"x",…)), con lo que se repite escrito una sola
# vez, al final. No hace falta mas que abrirla, como cualquiera.
_PIEZA = re.compile(r'"(?:[^"\\]|\\.)*"|void 0|-?[\w$.]+|\S')


def _resultados_de_bilibili(pagina):
    m = re.search(r"window\.__pinia=\(function\(([\w$,]*)\)\{", pagina)
    if not m:  # no es la pagina de siempre: un aviso, o una verificacion
        raise NoContesta("sin resultados adentro")
    piezas = [x.group() for x in _PIEZA.finditer(pagina, m.end(), pagina.find("</script>", m.end()))]
    abre = lambda x: (x in ("{", "[", "(")) - (x in ("}", "]", ")"))
    hondo, fin = 1, 0
    while hondo:
        hondo, fin = hondo + abre(piezas[fin]), fin + 1
    valores, uno = [], ""
    for x in piezas[fin + 1:]:
        if hondo == 0 and x in (",", ")"):
            valores.append(uno)
            uno = ""
            if x == ")":
                break
        else:
            hondo, uno = hondo + abre(x), uno + x
    vale = dict(zip(m[1].split(","), valores))

    def valor(x):
        x = vale.get(x, x)
        try:
            json.loads(x)
            return x
        except ValueError:
            return "null"

    for i in range(fin - 7):
        if piezas[i] == "result_type" and valor(piezas[i + 2]) == '"video"' and piezas[i + 4:i + 7] == ["data", ":", "["]:
            sale, i = "", i + 6
            while True:
                x = piezas[i]
                sale += x if x in "{[]},:" else json.dumps(x) if piezas[i + 1] == ":" else valor(x)
                hondo, i = hondo + abre(x), i + 1
                if not hondo:
                    return json.loads(sale)
    return []


def _bilibili(q, pagina, *_):
    r = _traer("https://search.bilibili.com/video", keyword=q, page=pagina)
    r.encoding = "utf-8"
    return [("" if v.get("is_charge_video") or v.get("is_pay") else "https://www.bilibili.com/video/" + (v.get("bvid") or ""), v.get("title"),
             v.get("author"), _segundos(v.get("duration")), "https:" + v["pic"].split(":", 1)[-1] + "@480w_270h_1c.jpg" if v.get("pic") else "", v.get("play"),
             f"{v.get('typename') or ''} · {v.get('tag') or ''}")
            for v in _resultados_de_bilibili(r.text)]


def _cctv(q, pagina, *_):
    d = _json("https://search.cctv.com/ifsearch.php", qtext=q, qtext_str=q, page=pagina, pageSize=DE_A, type="video", sort="relevance", vtime=-1, datepid=1,
              channel="", pageflag=0)
    return [(v.get("urllink"), v.get("all_title") or v.get("title"), v.get("channel"), v.get("durations"), v.get("imglink"), None) for v in d.get("list") or []]


def _archive(q, pagina, idioma, _, escrito):
    palabras = [" ".join(re.findall(r"\w+", x.lower())) for x in (q, escrito)]
    if not palabras[0]:
        return []
    que = f"title:({palabras[0]})"
    if idioma == CHINO:  # el unico que suele decir en que idioma esta: ahi el titulo puede estar en cualquiera
        que = f"({que} OR (title:({palabras[1] or palabras[0]}) AND language:({' OR '.join(_ES_CHINO)})))"
    d = _json("https://archive.org/advancedsearch.php", q=f"{que} AND mediatype:movies AND NOT access-restricted-item:true", rows=DE_A,
              page=pagina, output="json", **{"fl[]": ["identifier", "title", "creator", "runtime", "downloads", "language"], "sort[]": "downloads desc"})
    uno = lambda x: x[0] if isinstance(x, list) else x
    es_chino = lambda x: any(str(y).lower() in _ES_CHINO for y in (x if isinstance(x, list) else [x])) if x else ""
    return [("https://archive.org/details/" + v["identifier"], uno(v.get("title")), uno(v.get("creator")), _segundos(uno(v.get("runtime"))),
             "https://archive.org/services/img/" + v["identifier"], v.get("downloads"), es_chino(v.get("language"))) for v in d["response"]["docs"]]


def _odysee(q, pagina, idioma, *_):
    d = _json("https://lighthouse.odysee.tv/search", s=q, size=DE_A, claimType="file", mediaType="video", free_only="true", nsfw="false",
              include="channel,channel_claim_id,title,duration,thumbnail_url", **{"from": DE_A * (pagina - 1)}, **({"language": "zh"} if idioma == CHINO else {}))
    if idioma == CHINO:  # contesta tambien lo que no tiene nada que ver, y muchos avisos para ganar plata
        pares = {q[i:i + 2] for i in range(max(1, len(q) - 1))}
        d = [v for v in d or [] if len(re.findall("[赚挣]钱|[賺掙]錢", v.get("title") or "")) < 2 and any(p in (v.get("title") or "") for p in pares)]
    return [(f"https://odysee.com/{v['channel']}:{v['channel_claim_id']}/{v['name']}:{v['claimId']}" if v.get("channel") else "", v.get("title"),
             (v.get("channel") or "").lstrip("@"), v.get("duration"), v.get("thumbnail_url"), None) for v in d or []]


def _rtve(q, pagina, *_):
    simple = lambda x: unicodedata.normalize("NFD", x.lower()).encode("ascii", "ignore").decode()
    palabras = [w for w in re.findall(r"\w+", simple(q)) if len(w) > 3]
    sale = []
    for v in _json("https://www.rtve.es/api/search/contents", search=q, size=DE_A, page=pagina, context="tve")["page"]["items"]:
        programa = (v.get("programInfo") or {}).get("title") or ""
        de_eso = simple(f"{v.get('title')} {v.get('shortDescription')} {programa}")  # encuentra lo que tenga cualquiera de las palabras
        sale.append((v.get("htmlUrl") if all(w in de_eso for w in palabras) else "", v.get("title"), programa, (v.get("duration") or 0) // 1000,
                     v.get("thumbnail"), None))
    return sale


def _niconico(q, pagina, *_):
    d = _json("https://snapshot.search.nicovideo.jp/api/v2/snapshot/video/contents/search", q=q, targets="title,tags", _sort="-viewCounter", _limit=DE_A,
              _offset=DE_A * (pagina - 1), fields="contentId,title,lengthSeconds,thumbnailUrl,viewCounter")
    return [("" if v["contentId"].startswith("so") else "https://www.nicovideo.jp/watch/" + v["contentId"], v.get("title"), "", v.get("lengthSeconds"),
             v.get("thumbnailUrl"), v.get("viewCounter")) for v in d.get("data") or []]  # so…: los de canales, casi todos pagos


_ES_CHINO = ("chi", "zho", "zh", "cmn", "chinese", "mandarin")
SITIOS = {"youtube": _youtube, "bilibili": _bilibili, "cctv": _cctv, "archive": _archive, "odysee": _odysee, "rtve": _rtve, "niconico": _niconico}
NOMBRES = {s["id"]: s["nombre"] for s in enlaces.SITIOS}
_memoria, _candado = collections.OrderedDict(), threading.Lock()
_fichas = collections.OrderedDict()  # de cada video que salio en una busqueda: asi, al agregarlo, ya tiene titulo y foto


def buscar(sitio, q, pagina, idioma, ydl, al_chino, todos=False):
    """Lo que encuentra un sitio: {"sitio", "nombre", "buscado": lo que se busco en su lugar, "mas": si quedan, "videos": [...]}.
    al_chino(texto) devuelve el texto en chino, o "" si no puede. todos: en cualquier idioma. Levanta NoContesta."""
    if sitio in SIN_CHINO and not todos:
        return {"sitio": sitio, "nombre": NOMBRES[sitio], "buscado": "", "mas": False, "videos": []}
    otro = "" if todos and sitio not in SOLO_EN_CHINO else al_chino(q)
    clave = sitio, q.lower(), otro, pagina, idioma if todos else CHINO
    with _candado:
        cuando, sale = _memoria.get(clave) or (0, None)
    if time.time() - cuando < 60 * MINUTOS:
        return sale
    try:
        lista = SITIOS[sitio](otro or q, pagina, idioma if todos else CHINO, ydl, q)
    except NoContesta:
        raise
    except Exception as e:
        raise NoContesta(repr(e)) from e
    videos, seguro = {}, {}
    for link, titulo, canal, segundos, foto, vistas, *marca in lista:
        e = enlaces.reconocer(link or "")
        if e and e.sitio == sitio and not e.no and not e.corto:
            limpio = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(x or "")))).strip()
            videos.setdefault(e.url, {
                "url": e.url, "titulo": limpio(titulo) or e.url, "canal": limpio(canal), "duracion": int(segundos or 0),
                "foto": foto if str(foto).startswith("https://") else "", "vistas": vistas if isinstance(vistas, int) else None})
            marca = marca[0] if marca else ""
            seguro[e.url] = 2 if todos else 2 * marca if isinstance(marca, bool) else hablado(*(videos[e.url][k] for k in ("titulo", "canal")), marca, otro or q)
    minimo = 2 if sum(x == 2 for x in seguro.values()) >= BASTAN else 1
    van = sorted((v for v in videos.values() if seguro[v["url"]] >= minimo), key=lambda v: -seguro[v["url"]])
    sale = {"sitio": sitio, "nombre": NOMBRES[sitio], "buscado": otro, "mas": len(lista) >= DE_A and pagina < PAGINAS, "videos": van}
    with _candado:
        _memoria[clave] = time.time(), sale
        _fichas.update({link: {k: v[k] for k in ("titulo", "canal", "duracion", "foto")} for link, v in videos.items()})
        for guardado, tope in ((_memoria, 200), (_fichas, 4000)):
            while len(guardado) > tope:
                guardado.popitem(last=False)
    return sale


def ficha(link):
    """Titulo, canal, duracion y foto de un video, si salio en alguna busqueda; si no, {}."""
    e = enlaces.reconocer(link or "")
    with _candado:
        return dict(_fichas.get(e.url) or {}) if e else {}
