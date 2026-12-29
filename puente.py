"""
Lo que se dicen la pagina y el programa de Linux.

En Windows la pagina se ve adentro del programa y se hablan directo (visor.py). En Linux la ventana es de un navegador: los dos hablan con
el servidor, que hace de cartero. El programa cuenta como esta todo y espera pedidos; la pagina pide y espera novedades. Cada espera es un
pedido que se contesta recien cuando hay algo, asi todo llega en el momento sin preguntar a cada rato. Es solo para esta computadora:
web_app.py no deja entrar desde afuera ni desde otras paginas.
"""
import json
import threading
import time

ESPERA = 25.0  # lo maximo que se deja esperando a cada uno; despues vuelve a preguntar
SE_FUE = ESPERA + 15  # sin noticias en este tiempo, ya no esta


class Puente:
    def __init__(self):
        self._hay = threading.Condition()
        self._estado = None  # como esta todo, segun el programa
        self._n = 0  # numero de la ultima novedad
        self._n_estado = 0
        self._mensajes = []  # [(numero, {"llama": funcion de la pagina, "con": dato})]
        self._pedidos = []  # [{"pedir": que, "valor": dato}]
        self._programa = self._pagina = -SE_FUE  # cuando se supo de cada uno por ultima vez

    def hay_programa(self):
        return self._estado is not None and time.monotonic() - self._programa < SE_FUE

    def hay_pagina(self):
        return time.monotonic() - self._pagina < SE_FUE

    # ---------------------------------------------------------------- el programa
    def contar(self, estado=None, mensaje=None):
        """El programa cuenta como quedo todo, o le avisa algo a la pagina."""
        with self._hay:
            self._programa = time.monotonic()
            self._n += 1
            if estado is not None:
                self._estado, self._n_estado = estado, self._n
            if mensaje is not None:
                self._mensajes = [*self._mensajes, (self._n, mensaje)][-20:]
            self._hay.notify_all()

    def atender(self, espera=ESPERA):
        """Los pedidos de la pagina, en orden. Espera hasta que haya alguno."""
        with self._hay:
            self._programa = time.monotonic()
            self._hay.wait_for(lambda: self._pedidos, min(espera, ESPERA))
            self._programa = time.monotonic()
            pedidos, self._pedidos = self._pedidos, []
            return {"pedidos": pedidos, "conozco": self._estado is not None, "pagina": self.hay_pagina()}

    def irse(self):
        """El programa se cierra: la pagina deja de mostrar lo que solo el puede hacer."""
        with self._hay:
            self._estado, self._pedidos = None, []
            self._n += 1
            self._hay.notify_all()

    # ---------------------------------------------------------------- la pagina
    def pedir(self, que, valor=None):
        with self._hay:
            self._pagina = time.monotonic()
            if self.hay_programa():
                self._pedidos = [*self._pedidos, {"pedir": que, "valor": valor}][-50:]
                self._hay.notify_all()

    def novedades(self, desde=None, espera=ESPERA):
        """Lo que paso despues de la novedad `desde`. Sin `desde` contesta enseguida: es la primera vez, y los avisos viejos no van."""
        with self._hay:
            self._pagina = time.monotonic()
            if desde is not None and desde <= self._n:  # si es mayor, el servidor arranco de nuevo: hay que contarle todo
                self._hay.wait_for(lambda: self._n > desde or not self.hay_programa(), min(espera, ESPERA))
                self._pagina = time.monotonic()
            else:
                desde = None
            hay = self.hay_programa()
            return {
                "programa": hay, "n": self._n,
                "estado": self._estado if hay and (desde is None or self._n_estado > desde) else None,
                "mensajes": [m for n, m in self._mensajes if n > desde] if desde is not None else [],
            }


def pedido(puente, metodo, que, dato):
    """Contesta /api/web/local/programa[/que]. Devuelve (codigo, lo que va)."""
    if metodo == "GET" and que in ("", "pedidos"):
        espera = dato.get("espera")
        espera = ESPERA if espera is None else max(0.0, float(espera))
        if que == "pedidos":
            return 200, puente.atender(espera)
        desde = dato.get("desde")
        return 200, puente.novedades(None if desde is None else int(desde), espera)
    if metodo == "POST" and que == "":
        if not isinstance(dato.get("pedir"), str) or len(json.dumps(dato)) > 4000:
            return 400, {"error": "pedido invalido"}
        puente.pedir(dato["pedir"], dato.get("valor"))
        return 200, {"ok": True}
    if metodo == "POST" and que == "estado":
        puente.irse() if dato.get("me_voy") else puente.contar(dato.get("estado"), dato.get("mensaje"))
        return 200, {"ok": True}
    return 404, {"error": "no existe"}
