"""Zimu Stream en la tele: une la app de Android TV con esta PC por la red de la casa.

La que llama es la PC, no la tele: Windows deja salir y no deja entrar, asi que no hay que tocar el firewall ni abrir puertos. La app de
la tele escucha en PUERTO mientras esta abierta. La PC pregunta en la red si hay alguna; a las que ya se conectaron una vez les deja varias
conexiones listas, y cada pedido de la tele (la pantalla, un video, un subtitulo) usa una y se contesta como cualquier otro.

La primera vez las dos acuerdan una clave sin mandarla (Diffie-Hellman) y muestran el mismo numero de 4 cifras: el usuario ve que coincide y
toca «Conectar» en la PC o en el celular. Despues se reconocen solas con esa clave, que queda en config.json -> "teles".

Son renglones de texto con los campos separados por un espacio (los nombres, en hexadecimal). Del otro lado esta TvLink.kt: si cambia algo aca, cambia alla.
  buscar (UDP)   PC: ZIMU1 buscar                                 tele: ZIMU1 tele <id> <nombre> <1 si espera una PC>
  conocerse      PC: ZIMU1 conocer <pc> <nombre> <huella de A>    tele: tele <id> <nombre> <B>      PC: clave <A>
                 (el usuario toca Conectar)  PC: listo <prueba>   tele: listo <prueba>
  servir         PC: ZIMU1 servir <pc> <azar>                     tele: tele <id> <azar> <prueba>   PC: pc <prueba>
                 y queda lista: la PC manda un renglon vacio cada LATIDO segundos hasta que la tele hace un pedido HTTP
  olvidar        PC: ZIMU1 olvidar <pc> <prueba>
"""
import hashlib
import hmac
import ipaddress
import os
import secrets
import select
import socket
import threading
import time

import linux

PUERTO = 47010
LISTAS = 6  # conexiones sin usar que se le dejan a cada tele: con un video y la pantalla andando a la vez no tiene que esperar
LATIDO = 4.0
RESPUESTAS = 1.2  # segundos que se esperan las respuestas de la red
CASA = [ipaddress.ip_network(r) for r in ("192.168.0.0/16", "10.0.0.0/8", "172.16.0.0/12")]  # las VPN y las automaticas no
# numero primo de 2048 bits del RFC 3526 (grupo 14)
P = int("FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74020BBEA63B139B22514A08798E3404DD"
        "EF9519B3CD3A431B302B0A6DF25F14374FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED"
        "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF0598DA48361C55D39A69163FA8FD24CF5F"
        "83655D23DCA3AD961C62F356208552BB9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B"
        "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF6955817183995497CEA956AE515D2261898FA0510"
        "15728E5A8AACAA68FFFFFFFFFFFFFFFF", 16)


# ---------------------------------------------------------------- lo que las dos puntas calculan igual
def cuenta(secreto, publico):
    """La clave comun: sale igual en las dos puntas y no viaja nunca."""
    if not 1 < publico < P - 1:
        raise ValueError("clave invalida")
    return hashlib.sha256(b"zimu-tele" + pow(publico, secreto, P).to_bytes(256, "big")).digest()


def prueba(clave, *partes):
    return hmac.new(clave, "|".join(partes).encode(), hashlib.sha256).hexdigest()


def numero(clave):
    """Las 4 cifras que muestran la tele y la PC."""
    return f"{int(prueba(clave, 'numero')[:8], 16) % 10000:04d}"


def _en_hex(nombre):
    return (nombre or "?")[:60].encode().hex()


def _de_hex(nombre):
    return bytes.fromhex(nombre).decode("utf-8", "replace")[:60]


def _decir(s, *campos):
    s.sendall((" ".join(campos) + "\n").encode())


def _escuchar(s):
    """Un renglon, de a un byte: lo que venga despues ya es del pedido. Los renglones vacios son latidos."""
    renglon = b""
    while len(renglon) < 2000:
        b = s.recv(1)
        if not b:
            raise ConnectionError("cortaron")
        if b != b"\n":
            renglon += b
        elif renglon:
            return renglon.decode("utf-8", "replace").split(" ")
    raise ValueError("renglon demasiado largo")


class Teles:
    def __init__(self, leer, guardar, atender, anotar=print, puerto=PUERTO, destinos=None):
        """leer() y guardar(dict): las teles conectadas. atender(socket, direccion, id): contesta un pedido y termina.
        destinos: a que direcciones preguntar, en vez de a toda la red (para las pruebas)."""
        self.leer, self.guardar, self.atender, self.anotar = leer, guardar, atender, anotar
        self.puerto, self.destinos = puerto, destinos
        self.nombre = socket.gethostname()
        self.lock = threading.RLock()
        self.grupos = {}   # id -> _Grupo
        self.saludos = {}  # id -> _Saludo: teles que esperan que el usuario toque Conectar
        self.tratos = {}   # id -> cuando se conecto: lo que la tele haya contestado antes ya no vale
        self.a_mano = {}   # direcciones que escribio el usuario -> hasta cuando preguntarles
        self.interes = 0.0  # ultima vez que alguien miro la pantalla de la tele: mientras, se busca mas seguido
        self.fin = threading.Event()
        self.ya = threading.Event()

    # ---- lo que usa la pagina
    def estado(self, interes=True):
        if interes:
            if time.time() - self.interes > 5:
                self.ya.set()
            self.interes = time.time()
        with self.lock:
            guardadas = self.leer().get("conectadas") or {}
            return {
                "teles": [{"id": i, "nombre": t.get("nombre") or "Tele", "conectada": self._conectada(i)} for i, t in guardadas.items()],
                "nuevas": [{"id": i, "nombre": s.nombre, "numero": s.numero} for i, s in self.saludos.items() if not self._conectada(i)],
            }

    def _conectada(self, tid):
        return tid in self.grupos and self.grupos[tid].viva

    def conectar(self, tid):
        """El usuario vio el mismo numero en la tele y toco Conectar."""
        with self.lock:
            saludo = self.saludos.pop(tid, None)
            if not saludo:
                return False
            self.tratos[tid] = float("inf")  # hasta terminar no se la vuelve a saludar
        try:
            if not saludo.cerrar_trato():
                return False
            with self.lock:
                todo = self.leer()
                conectadas = dict(todo.get("conectadas") or {})
                conectadas[tid] = {"nombre": saludo.nombre, "clave": saludo.clave.hex(), "ip": saludo.ip}
                self.guardar({**todo, "conectadas": conectadas})
                self._atender_a(tid, saludo.ip)
        finally:
            self.tratos[tid] = time.time()
        self.anotar(f"Tele conectada: {saludo.nombre}")
        return True

    def quitar(self, tid):
        with self.lock:
            todo = self.leer()
            conectadas = dict(todo.get("conectadas") or {})
            tele = conectadas.pop(tid, None)
            if not tele:
                return False
            self.guardar({**todo, "conectadas": conectadas})
            grupo = self.grupos.pop(tid, None)
        if grupo:
            grupo.cerrar()
        try:  # si esta abierta, que se entere: vuelve a la pantalla de conectar
            with socket.create_connection((tele["ip"], self.puerto), timeout=1.5) as s:
                _decir(s, "ZIMU1", "olvidar", self.pc, prueba(bytes.fromhex(tele["clave"]), "olvidar"))
        except (OSError, KeyError):
            pass
        return True

    def preguntar_en(self, ip):
        """Para cuando la red no deja buscar: el usuario copia la direccion que muestra la tele."""
        if not any(ipaddress.ip_address(ip.strip()) in red for red in CASA):
            raise ValueError("esa direccion no es de una red de casa")
        self.a_mano[ip.strip()] = time.time() + 600
        self.ya.set()

    # ---- de fondo
    @property
    def pc(self):
        """Con que nombre interno la reconocen las teles; se inventa una sola vez."""
        with self.lock:
            todo = self.leer()
            if not todo.get("pc"):
                todo = {**todo, "pc": secrets.token_hex(8)}
                self.guardar(todo)
            return todo["pc"]

    def arrancar(self):
        for tid, t in (self.leer().get("conectadas") or {}).items():
            with self.lock:
                self._atender_a(tid, t.get("ip"))
        threading.Thread(target=self._buscar, daemon=True, name="teles").start()
        return self

    def parar(self):
        self.fin.set()
        self.ya.set()
        with self.lock:
            for x in [*self.grupos.values(), *self.saludos.values()]:
                x.cerrar()

    def _atender_a(self, tid, ip):
        grupo = self.grupos.get(tid)
        if not grupo or grupo.fin.is_set():
            grupo = self.grupos[tid] = _Grupo(self, tid, ip)
            grupo.start()
        elif ip and ip != grupo.ip:
            grupo.ip = ip
            grupo.ya.set()

    def _buscar(self):
        while not self.fin.is_set():
            try:
                desde = time.time()
                for tid, nombre, espera, ip in self._preguntar():
                    self._encontrada(tid, nombre, espera, ip, desde)
                self._latir_saludos()
            except Exception as e:  # sin red, o una respuesta rara: se prueba en la proxima vuelta
                self.anotar("buscando teles:", repr(e))
            # con la pantalla de la tele abierta en la PC o en el celular se busca seguido; si no, cada tanto
            self.ya.wait(1.0 if time.time() - self.interes < 15 else LATIDO if self.saludos else 20.0)
            self.ya.clear()

    def _preguntar(self):
        """Pregunta en la red y junta las respuestas: [(id, nombre, espera, ip)]."""
        ahora = time.time()
        a_mano = [ip for ip, hasta in list(self.a_mano.items()) if hasta > ahora]
        if self.destinos is not None:
            salidas = [("127.0.0.1", self.destinos)]
        else:
            mias = (os.name != "nt" and linux.addresses()) or {a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
            mias = [ip for ip in mias if any(ipaddress.ip_address(ip) in red for red in CASA)]
            salidas = [(ip, ["255.255.255.255", ip.rsplit(".", 1)[0] + ".255", *a_mano]) for ip in mias]
        enchufes, vistas = [], {}
        try:
            for ip, destinos in salidas:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                enchufes.append(s)
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                    s.bind((ip, 0))
                except OSError:
                    continue
                for d in destinos:
                    try:
                        s.sendto(b"ZIMU1 buscar", (d, self.puerto))
                    except OSError:  # esa placa de red no tiene salida
                        pass
            fin = time.time() + RESPUESTAS
            while enchufes and time.time() < fin:
                for s in select.select(enchufes, [], [], max(0.01, fin - time.time()))[0]:
                    try:
                        dato, (ip, _p) = s.recvfrom(600)
                        zimu, que, tid, nombre, espera = dato.decode("utf-8", "replace").split(" ")
                        if (zimu, que) == ("ZIMU1", "tele") and tid.isalnum() and len(tid) < 40:
                            vistas[tid] = (tid, _de_hex(nombre), espera == "1", ip)
                    except (OSError, ValueError):  # Windows avisa asi que ahi no habia nadie escuchando
                        continue
        finally:
            for s in enchufes:
                s.close()
        return list(vistas.values())

    def _encontrada(self, tid, nombre, espera, ip, desde):
        with self.lock:
            conocida = (self.leer().get("conectadas") or {}).get(tid)
            if conocida and not espera:
                if conocida.get("ip") != ip:
                    todo = self.leer()
                    self.guardar({**todo, "conectadas": {**todo["conectadas"], tid: {**conocida, "ip": ip}}})
                self._atender_a(tid, ip)
                return
            if not espera or tid in self.saludos or len(self.saludos) >= 8 or self._conectada(tid) or self.tratos.get(tid, 0) >= desde:
                return
        try:
            saludo = _Saludo(self, tid, ip)
        except (OSError, ValueError):
            return
        with self.lock:
            self.saludos[tid] = saludo

    def _latir_saludos(self):
        with self.lock:
            for tid, s in list(self.saludos.items()):
                if self._conectada(tid) or not s.sigue():
                    s.cerrar()
                    del self.saludos[tid]


class _Saludo:
    """Una tele nueva que ya mostro su numero y espera que el usuario toque Conectar."""

    def __init__(self, teles, tid, ip):
        self.ip = ip
        self.s = socket.create_connection((ip, teles.puerto), timeout=2)
        try:
            self.s.settimeout(5)
            secreto = secrets.randbits(256) | 1
            publico = f"{pow(2, secreto, P):x}"
            # primero va la huella: asi nadie puede elegir su clave despues de ver las otras, y el numero sirve para comparar
            _decir(self.s, "ZIMU1", "conocer", teles.pc, _en_hex(teles.nombre), hashlib.sha256(publico.encode()).hexdigest())
            que, quien, nombre, de_la_tele = _escuchar(self.s)
            if que != "tele" or quien != tid:
                raise ValueError("no es la tele que contesto")
            self.clave = cuenta(secreto, int(de_la_tele, 16))
            self.nombre = _de_hex(nombre)
            self.numero = numero(self.clave)
            _decir(self.s, "clave", publico)
        except BaseException:
            self.s.close()
            raise

    def sigue(self):
        try:
            if select.select([self.s], [], [], 0)[0]:  # la tele no manda nada hasta el final: si hay algo, es que corto
                return False
            self.s.sendall(b"\n")
            return True
        except OSError:
            return False

    def cerrar_trato(self):
        try:
            _decir(self.s, "listo", prueba(self.clave, "pc"))
            que, suya = _escuchar(self.s)
            return que == "listo" and hmac.compare_digest(suya, prueba(self.clave, "tele"))
        except (OSError, ValueError):
            return False
        finally:
            self.cerrar()

    def cerrar(self):
        self.s.close()


class _Grupo(threading.Thread):
    """Las conexiones listas con una tele. Si la app esta cerrada, prueba cada tanto hasta que la abran."""

    def __init__(self, teles, tid, ip):
        super().__init__(daemon=True, name="tele")
        self.teles, self.tid, self.ip = teles, tid, ip
        self.viva = False
        self.fin, self.ya = threading.Event(), threading.Event()

    def cerrar(self):
        self.fin.set()
        self.ya.set()

    def run(self):
        libres, latido, sin_ella = [], time.time(), time.time()
        try:
            while not self.fin.is_set():
                while len(libres) < LISTAS and not self.fin.is_set():
                    s = self._abrir()
                    if not s:
                        break
                    libres.append(s)
                if bool(libres) != self.viva:
                    self.viva = bool(libres)
                    self.teles.anotar(f"La tele {'se conectó' if self.viva else 'se fue'}")
                if not libres:  # la app esta cerrada o la tele apagada
                    self.ya.wait(2.0 if time.time() - sin_ella < 300 else 5.0)
                    self.ya.clear()
                    continue
                sin_ella = time.time()
                falta = len(libres) < LISTAS
                for s in select.select(libres, [], [], 0.5 if falta else max(0.05, latido + LATIDO - time.time()))[0]:
                    libres.remove(s)
                    self._pedido(s)
                if time.time() >= latido + LATIDO:
                    latido = time.time()
                    libres = [s for s in libres if self._late(s)]
        finally:
            self.viva = False
            for s in libres:
                s.close()

    def _abrir(self):
        tele = (self.teles.leer().get("conectadas") or {}).get(self.tid)
        if not tele or not self.ip:
            return None
        clave = bytes.fromhex(tele["clave"])
        s = None
        try:
            s = socket.create_connection((self.ip, self.teles.puerto), timeout=1.5)
            s.settimeout(4)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            azar = secrets.token_hex(16)
            _decir(s, "ZIMU1", "servir", self.teles.pc, azar)
            que, quien, suyo, suya = _escuchar(s)
            if que != "tele" or quien != self.tid or not hmac.compare_digest(suya, prueba(clave, "tele", azar, suyo)):
                raise ValueError("no es esta tele")
            _decir(s, "pc", prueba(clave, "pc", azar, suyo))
            s.settimeout(None)
            return s
        except (OSError, ValueError):
            if s:
                s.close()
            return None

    def _late(self, s):
        try:
            s.settimeout(2)
            s.sendall(b"\n")
            s.settimeout(None)
            return True
        except OSError:
            s.close()
            return False

    def _pedido(self, s):
        try:
            hay = s.recv(1, socket.MSG_PEEK)
        except OSError:
            hay = b""
        if not hay:  # la tele la cerro
            s.close()
            return
        threading.Thread(target=self.teles.atender, args=(s, (self.ip, 0), self.tid), daemon=True).start()
