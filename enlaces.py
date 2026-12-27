"""Encuentra los links de videos que haya en cualquier texto: lo que se pega tal como lo copio la app de Bilibili, con el titulo adelante, o
lo que manda el celular al compartir. La lista de sitios esta en web/enlaces.js: es la misma para la PC, el celular y la tele.

Entran los sitios que dan sus videos sin cuenta y sin tener que hacerse pasar por nadie. A los que piden eso no se los fuerza: se avisa
que no se puede (los que tienen "no" en la lista).
"""
import collections
import json
import os
import re
import urllib.parse

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "enlaces.js"), encoding="utf-8") as f:
    _js = f.read()
SITIOS = json.loads(_js[_js.index("["):_js.index("\n];") + 2])
NOMBRES = [s["nombre"] for s in SITIOS if s.get("videos")]
LINK = re.compile(r'(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}/(?:(?!https?://)[^\s<>"])*', re.I)
_ORDEN = [(s, [(re.compile(r, re.A), u) for r, u in s.get("videos", ())], [re.compile(r, re.A) for r in s.get("cortos", ())],
           [re.compile(r, re.A) for r in s.get("no", ())]) for s in SITIOS]

# sitio: su id en la lista. url: escrita siempre igual, para que el mismo video no entre dos veces. corto: hay que preguntar a donde lleva
Enlace = collections.namedtuple("Enlace", "sitio nombre url corto no", defaults=(False, False))


def _escribir(molde, m):
    return re.sub(r"%3A", ":", re.sub(r"\$(\d)", lambda x: m[int(x[1])] or "", molde), flags=re.I)


def reconocer(link):
    """El video al que lleva un link, o None si no es de un sitio conocido."""
    host, barra, resto = re.sub(r"^https?://", "", link.strip(), flags=re.I).partition("/")
    link = host.lower() + barra + resto
    for s, videos, cortos, no in _ORDEN:
        for r, molde in videos:
            m = r.search(link)
            if m:
                return Enlace(s["id"], s["nombre"], _escribir(molde, m))
        m = next(filter(None, (r.search(link) for r in cortos)), None)
        if m:
            return Enlace(s["id"], s["nombre"], "https://" + m[0], corto=True)
        if any(r.search(link) for r in no):
            return Enlace(s["id"], s["nombre"], "https://" + link, no=True)
    return None


def seguir(corto, preguntar):
    """El video al que lleva un link corto. preguntar(url) devuelve la direccion a la que manda, sin abrirla. Solo se le pregunta a los
    acortadores de la lista."""
    e = corto
    for _ in range(4):
        a = preguntar(e.url)
        e = reconocer(urllib.parse.urljoin(e.url, a)) if a else None
        if e is None or not e.corto:
            return e
    return None


def buscar(texto, preguntar=None):
    """Todos los videos del texto, sin repetir y en orden. Sin `preguntar`, los links cortos quedan como estan."""
    texto = (texto or "")[:20000]
    vistos = [e for e in map(reconocer, LINK.findall(texto)) if e]
    if not vistos:  # el codigo del video, sin link: BV1xx411c7mD
        vistos = [Enlace(s["id"], s["nombre"], _escribir(molde, m)) for s in SITIOS for r, molde in s.get("sueltos", ())
                  for m in [re.search(r, texto, re.A)] if m]
    if preguntar:
        vistos = [e for e in (seguir(e, preguntar) if e.corto else e for e in vistos) if e]
    return list({e.url: e for e in vistos}.values())


def nombre(url):
    """Como se llama el sitio de un link: "Bilibili"."""
    e = reconocer(url or "")
    return e.nombre if e else ""
