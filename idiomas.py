"""
Los idiomas en los que Zimu Stream da subtitulos en Stremio, del mas al menos usado. La lista esta en idiomas.json porque la usan
tres: este programa, el que contesta desde Cloudflare (nube/addon.js) y la pagina publica (instalador/armar_sitio.py).

  codigo    como se llama aca adentro: el de dos letras y, si hace falta, la variante ("pt-br"). El de lo que ya esta guardado
  stremio   el que manda OpenSubtitles: con ese mismo queda en el mismo renglon del menu. "otros": mas formas de escribirlo
  nombre    como se llama en ese idioma, para la pagina
  chino     como pedirselo al traductor (traductor.armar)
  espera, dudoso, otro, nada, pc   lo que dice el subtitulo mientras se prepara, si puede no ir a tiempo, si solo hay en ingles, si no
            hay y si no se llega a la PC. En español y en ingles hay mas, y mas precisos: arreglo.AVISOS
"""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "idiomas.json"), encoding="utf-8") as _f:
    TODOS = json.load(_f)
POR_CODIGO = {i["codigo"]: i for i in TODOS}


def base(codigo):
    """"pt-br" -> "pt": un subtitulo en la otra variante tambien se entiende."""
    return codigo.split("-")[0]


CON_VARIANTES = {c for c in POR_CODIGO if "-" in c or any(base(x) == c != x for x in POR_CODIGO)}


def suyo(codigo, de_opensubtitles):
    """Si un subtitulo es de esa variante ("pob" para Brasil) y no de la otra ("por"). En los idiomas sin variantes, siempre."""
    i = POR_CODIGO.get(codigo) or {}
    return codigo not in CON_VARIANTES or (de_opensubtitles or "").lower() in (i.get("stremio"), codigo, *i.get("otros", ()))
