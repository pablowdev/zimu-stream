"""
Hasta donde se vio cada video, para seguir desde ahi en la PC, el celular o la tele. Cada aparato lo anota mientras se mira (web/vistos.js)
y aca se junta lo de todos: vale lo ultimo.

id -> {"ms", "dur", "cuando"}. Con ms en 0 no esta empezado, o se pidio verlo de nuevo; con ms igual a dur, terminado.
"""
import threading
import time

MAXIMO = 500  # videos que se recuerdan


def _sano(x, ahora):
    """Lo que manda un aparato, si se entiende. Un reloj adelantado no puede ganarles siempre a los demas."""
    try:
        ms, dur, cuando = (int(x[k]) for k in ("ms", "dur", "cuando"))
    except (TypeError, KeyError, ValueError, OverflowError):
        return None
    return {"ms": min(ms, dur), "dur": dur, "cuando": min(cuando, ahora)} if ms >= 0 and 0 < dur < 172_800_000 and cuando > 0 else None


class Vistos:
    def __init__(self, ruta, leer, escribir):
        self._ruta, self._escribir, self._candado = ruta, escribir, threading.Lock()
        todo = leer(ruta)
        self._todo = todo if isinstance(todo, dict) else {}

    def de(self, vid):
        return self._todo.get(vid)

    def juntar(self, nuevos):
        """Guarda lo que sea mas nuevo que lo que habia y devuelve como quedo cada uno."""
        ahora, cambio = int(time.time() * 1000), False
        with self._candado:
            for vid, x in nuevos.items():
                x = _sano(x, ahora)
                if x and x["cuando"] > self._todo.get(vid, {}).get("cuando", 0):
                    self._todo[vid], cambio = x, True
            if cambio:
                self._guardar()
            return {vid: self._todo[vid] for vid in nuevos if vid in self._todo}

    def olvidar(self, vid):
        with self._candado:
            if self._todo.pop(vid, None):
                self._guardar()

    def _guardar(self):
        for vid in sorted(self._todo, key=lambda v: self._todo[v]["cuando"])[:-MAXIMO]:
            del self._todo[vid]
        self._escribir(self._ruta, self._todo)
