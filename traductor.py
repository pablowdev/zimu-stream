"""
El traductor con inteligencia artificial de Zimu Stream.

Traduce los subtitulos en la propia PC: es gratis, no pide cuenta y el texto no sale a internet. Este archivo se ocupa de:
  - elegir el modelo que puede correr en esta PC y bajarlo solo, una vez (si se corta, sigue donde quedo);
  - prenderlo cuando hay algo para traducir y apagarlo al terminar, para no ocupar la placa de video;
  - traducir de a tandas, con lo que se dijo antes como contexto, y devolver un renglon por cada renglon.
Que subtitulos se traducen y donde se guardan lo decide server.py.

Prueba a mano:  venv\\Scripts\\python.exe traductor.py <carpeta de modelos> [es|en]  < renglones.txt
"""
import ctypes
import glob
import hashlib
import os
import platform
import re
import secrets
import shutil
import socket
import subprocess
import sys
import sysconfig
import tarfile
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

import idiomas
import linux

GB = 1024 ** 3
WINDOWS = os.name == "nt"
# El programa que hace andar los modelos (llama.cpp, licencia MIT). Usa cualquier placa de video por Vulkan, o el procesador.
MOTORES = {  # sistema y procesador: (archivo, sha256)
    "Windows AMD64": ("win-vulkan-x64.zip", "77549767d85ad0fa04d8c5823394baad7b24ee032e2f444b065c65d51e125a07"),
    "Linux x86_64": ("ubuntu-vulkan-x64.tar.gz", "cf3808175fe69d93f2b5283a9585638603cb61a7b4e6bb7e03fc2f8994ebddd5"),
    "Linux aarch64": ("ubuntu-vulkan-arm64.tar.gz", "fc115b1915440b027e787cbeb323afca71c79f461ac3e264f0df744b0c4f31be"),
}
MOTORES["Windows ARM64"] = MOTORES["Windows AMD64"]  # Windows lo hace andar igual


def motor_para(sistema, procesador):
    archivo, sha256 = MOTORES.get(f"{sistema} {procesador}") or (None, None)
    return archivo and {
        "carpeta": "motor-b13368", "programa": "llama-server.exe" if sistema == "Windows" else "llama-server",
        "url": f"https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-{archivo}", "sha256": sha256,
    }


MOTOR = motor_para("Windows" if WINDOWS else platform.system(), platform.machine() or "AMD64")
# El de Linux pide OpenSSL 3 para abrir, aunque aca no lo use (habla solo con esta PC), y los Linux mas nuevos ya traen el 4.  Sale de un
# paquete de Python que lo trae adentro: (de donde, sha256).
CON_OPENSSL = {
    "x86_64": ("https://files.pythonhosted.org/packages/bd/e5/1ec6565ce3d36b7395be32b586bf83db3a3d0c544d71a5e0f127b0148f32/"
               "psycopg_binary-3.3.11-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl",
               "d641d30966b584e9569cb9b05caa15d00d5555e976adef2235e6cbd3f4b573ee"),
    "aarch64": ("https://files.pythonhosted.org/packages/3e/80/32813eced2ac2d29f37a9409c7c2cfe6c75c25729103abed7d13e17a9f6d/"
                "psycopg_binary-3.3.11-cp313-cp313-manylinux_2_27_aarch64.manylinux_2_28_aarch64.whl",
                "5bdf244a0d35ab4cf7b2223e5acacd787092bd6648faf90f2c0f256eb70e4abe"),
}
# De mejor a peor. Los dos estan hechos solo para traducir (licencia Apache 2.0): asi salen mejor que uno general del mismo tamano.
# `placa` y `memoria`: lo que hace falta para que ande bien, en GB. Como se eligieron: docs/PROYECTO.md, "Traduccion con IA".
MODELOS = {
    "grande": {
        "nombre": "Index-Translate-9B",
        "archivo": "Index-Translate-9B.Q4_K_M.gguf",
        "url": "https://huggingface.co/IndexTeam/Index-Translate-9B-GGUF/resolve/645939fbab839a656f1bc39975a872bc8ad749f8/Index-Translate-9B.Q4_K_M.gguf",
        "bytes": 5780090304,
        "sha256": "9cc6758b0007f4cbf42ea3400768cbff91ae74ef8d640e467158348426d33713",
        "placa": 5.5, "memoria": 12,
    },
    "chico": {
        "nombre": "Hy-MT3-1.8B",
        "archivo": "Hy-MT3-1.8B-Q4_K_M.gguf",
        "url": "https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/resolve/02969629feae5b30a9c084179517a5de188f8862/Hy-MT3-1.8B-Q4_K_M.gguf",
        "bytes": 1348432160,
        "sha256": "bae6e591103654ff43ef0de7d1492f6e6df1f955505f6bb2cc52e86fc399a942",
        "placa": 0, "memoria": 7,
    },
}
IDIOMAS = {i["codigo"]: i["chino"] for i in idiomas.TODOS}
CON_HAN = ("zh-cn", "ja")  # los que se escriben con caracteres chinos
TANDA = 15  # renglones por pedido: con mas se pierde alguno, con menos falta contexto
TRAMO = 4  # tandas seguidas que hace cada uno de los que traducen a la vez
ANTES = 6  # renglones ya traducidos que se le muestran, para que siga con los mismos nombres y tiempos verbales
A_LA_VEZ = 3  # pedidos juntos: la placa rinde el doble que de a uno, y con mas no gana nada
CONTEXTO = 4608

HAN = re.compile(r"[㐀-鿿]")


def memoria_de_video():
    """GB propios de la mejor placa de video. Las integradas al procesador no tienen."""
    if not WINDOWS:
        return linux.video_memory()
    mejor = 0
    try:
        import winreg

        base = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        for n in range(16):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"{base}\\{n:04d}") as k:
                    v = winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")[0]
                    mejor = max(mejor, int.from_bytes(v, "little") if isinstance(v, bytes) else int(v))
            except OSError:
                continue
    except ImportError:
        pass
    return mejor / GB


def memoria():
    """GB de memoria de la PC."""
    if not WINDOWS:
        return linux.memory()

    class Estado(ctypes.Structure):
        _fields_ = [("largo", ctypes.c_ulong), ("uso", ctypes.c_ulong)] + [(f"m{i}", ctypes.c_ulonglong) for i in range(7)]

    try:
        e = Estado()
        e.largo = ctypes.sizeof(e)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e))
        return e.m0 / GB
    except (AttributeError, OSError):
        return 0


def elegir(placa=None, ram=None):
    """El mejor modelo que anda bien en esta PC, o None si conviene quedarse con el traductor basico."""
    if not MOTOR:  # un procesador para el que no hay motor hecho
        return None
    placa = memoria_de_video() if placa is None else placa
    ram = memoria() if ram is None else ram
    return next((k for k, m in MODELOS.items() if placa >= m["placa"] and ram >= m["memoria"]), None)


def conexion_medida():
    """True si el sistema tiene marcada la conexion como de uso medido (datos del celular, por ejemplo)."""
    if not WINDOWS:
        return linux.metered_connection()
    ps = ("[void][Windows.Networking.Connectivity.NetworkInformation,Windows.Networking.Connectivity,ContentType=WindowsRuntime];"
          "[Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile().GetConnectionCost().NetworkCostType")
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=40, creationflags=SIN_VENTANA)
        return p.stdout.strip() in ("Fixed", "Variable")
    except (OSError, subprocess.SubprocessError):
        return False


SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SIN_APURO = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)  # que la PC se pueda seguir usando mientras traduce


def con_bateria():
    """True si es una notebook desenchufada: traducir es trabajo pesado y puede esperar."""
    if not WINDOWS:
        return linux.on_battery()
    b = ctypes.create_string_buffer(12)  # SYSTEM_POWER_STATUS: el primer byte dice si esta enchufada (0 = no)
    return bool(ctypes.windll.kernel32.GetSystemPowerStatus(b)) and b.raw[0] == 0


def _atar(proc):
    """Que el motor se cierre si se cierra Zimu Stream, aunque sea de golpe: suelto dejaria ocupada la placa de video."""
    if not WINDOWS:
        try:
            os.setpriority(os.PRIO_PROCESS, proc.pid, 5)  # como SIN_APURO
        except OSError:
            pass
        return linux.Leash(proc)

    class Basico(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("limites", ctypes.c_uint32), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t),
                    ("e", ctypes.c_uint32), ("f", ctypes.c_size_t), ("g", ctypes.c_uint32), ("h", ctypes.c_uint32)]

    class Extendido(ctypes.Structure):
        _fields_ = [("basico", Basico), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]

    try:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateJobObjectW.restype = ctypes.c_void_p
        trabajo = ctypes.c_void_p(k.CreateJobObjectW(None, None))
        datos = Extendido()
        datos.basico.limites = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k.SetInformationJobObject(trabajo, 9, ctypes.byref(datos), ctypes.sizeof(datos))
        k.AssignProcessToJobObject(trabajo, ctypes.c_void_p(int(proc._handle)))
        return trabajo  # mientras alguien lo guarde, sigue abierto
    except (AttributeError, OSError):
        return None


class Pausa(Exception):
    """Se corto porque lo pidieron, no por un error."""


class NoArranca(Exception):
    """El problema es de esta PC (la placa, el antivirus), no de lo que se estaba traduciendo."""


def bajar(url, destino, sha256, avance=lambda hecho, total: None, seguir=lambda: True, bytes_=0, suave=0.0):
    """Baja un archivo grande: sigue donde habia quedado y lo da por bueno solo si es identico al publicado.
    `suave`: cuanto descansa despues de cada pedazo, para dejarle conexion a lo demas (0,5 = usa dos tercios)."""
    parcial = destino + ".parte"
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    ya = os.path.getsize(parcial) if os.path.exists(parcial) else 0
    if not (bytes_ and ya == bytes_):
        with requests.get(url, headers={"Range": f"bytes={ya}-"} if ya else {}, stream=True, timeout=(20, 60)) as r:
            if r.status_code == 416:  # lo que habia no corresponde a este archivo
                os.remove(parcial)
                raise OSError("la parte bajada no servia: empiezo de nuevo")
            r.raise_for_status()
            if r.status_code != 206:
                ya = 0
            total = ya + int(r.headers.get("Content-Length") or 0)
            if bytes_ and total != bytes_:
                raise OSError(f"el archivo publicado mide {total} y no {bytes_}")
            with open(parcial, "ab" if ya else "wb") as f:
                t = time.time()
                for pedazo in r.iter_content(1 << 20):
                    f.write(pedazo)
                    ya += len(pedazo)
                    avance(ya, total)
                    if not seguir():
                        raise Pausa()
                    if suave:
                        time.sleep(min(2.0, (time.time() - t) * suave))
                    t = time.time()
            if ya < total:
                raise OSError("se corto la conexion")
    huella = hashlib.sha256()
    with open(parcial, "rb") as f:
        for pedazo in iter(lambda: f.read(1 << 22), b""):
            huella.update(pedazo)
    if huella.hexdigest() != sha256:
        os.remove(parcial)
        raise OSError("el archivo llego mal: lo bajo de nuevo")
    os.replace(parcial, destino)


def desempacar(paquete, destino, programa):
    """Deja en `destino` la carpeta del paquete donde esta el programa: en algunos viene adentro de otra."""
    tmp = destino + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    if zipfile.is_zipfile(paquete):
        with zipfile.ZipFile(paquete) as z:
            z.extractall(tmp)
    else:
        with tarfile.open(paquete) as t:
            t.extractall(tmp, filter="data")
    aca = next((c for c, _, archivos in os.walk(tmp) if programa in archivos), None)
    if not aca:
        raise OSError(f"el paquete no trae {programa}")
    shutil.rmtree(destino, ignore_errors=True)
    os.replace(aca, destino)
    shutil.rmtree(tmp, ignore_errors=True)


class Traductor:
    def __init__(self, carpeta, log=print, modelo=None):
        self.carpeta, self.log = carpeta, log
        self._modelo = modelo  # None: el que elija esta PC
        self._proc = self._trabajo = None
        self._url = self._clave = ""
        self._no_hasta = 0.0
        self.no_abre = False  # el motor no es para este sistema
        self._turno = threading.Lock()
        self.bajada = {}  # {"hecho", "total"} mientras baja

    # ---------------------------------------------------------------- que modelo y si esta
    @property
    def modelo(self):
        if self._modelo is None:
            self._modelo = elegir() or ""
        return MODELOS.get(self._modelo)

    @property
    def motor(self):
        return os.path.join(self.carpeta, MOTOR["carpeta"], MOTOR["programa"])

    def archivo(self):
        return os.path.join(self.carpeta, self.modelo["archivo"]) if self.modelo else ""

    def listo(self):
        """Si esta bajado y se puede usar ahora."""
        return bool(self.bajado() and time.time() > self._no_hasta)

    def bajado(self):
        f = self.archivo()
        return bool(f and os.path.exists(self.motor) and os.path.exists(f) and os.path.getsize(f) == self.modelo["bytes"])

    def falta_lugar(self):
        """GB que faltan en el disco para bajarlo dejando 5 libres (0 si entra)."""
        os.makedirs(self.carpeta, exist_ok=True)
        parcial = self.archivo() + ".parte"
        resto = self.modelo["bytes"] - (os.path.getsize(parcial) if os.path.exists(parcial) else 0)
        return max(0.0, (resto + 5 * GB - shutil.disk_usage(self.carpeta).free) / GB)

    def preparar(self, seguir=lambda: True, suave=0.5):
        """Baja lo que falte. Devuelve True si quedo todo; si se corta, lanza el error y la proxima vez sigue donde quedo."""
        if not self.modelo:
            return False
        try:
            if not os.path.exists(self.motor):
                zip_ = os.path.join(self.carpeta, "motor.zip")
                bajar(MOTOR["url"], zip_, MOTOR["sha256"], seguir=seguir)
                desempacar(zip_, os.path.dirname(self.motor), MOTOR["programa"])
                os.remove(zip_)
            if not WINDOWS and not self._abre() and not self._completar(seguir):
                self._modelo, self.no_abre = "", True
                raise NoArranca("no es para este Linux; me quedo con el traductor basico")
            if not self.bajado():
                m = self.modelo
                avance = lambda hecho, total: self.bajada.update(hecho=hecho, total=total)
                bajar(m["url"], self.archivo(), m["sha256"], avance, seguir, m["bytes"], suave)
            return self.bajado()
        except Pausa:
            return False
        finally:
            self.bajada = {}

    def _abre(self):
        """Si el motor anda en este Linux: se mira antes de bajar el modelo, que es lo que pesa."""
        try:
            return subprocess.run([self.motor, "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  timeout=60).returncode == 0
        except (OSError, subprocess.SubprocessError):
            return False

    def _completar(self, seguir=lambda: True):
        """Le pone al lado las bibliotecas que pide y este Linux no trae. True si con eso abre; en uno de antes de 2022 no hay caso."""
        aca, mirar = os.path.dirname(self.motor), {**os.environ, "LD_TRACE_LOADED_OBJECTS": "1"}  # no lo prende: dice que encuentra y que no
        try:
            dijo = subprocess.run([self.motor], env=mirar, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=60).stdout.decode("utf-8", "replace")
        except (OSError, subprocess.SubprocessError) as e:
            dijo = repr(e)
        faltan = set(re.findall(r"^\s*(\S+) => not found", dijo, re.M))
        openssl = CON_OPENSSL.get(platform.machine())
        if "(required by" in dijo or not faltan or not faltan <= {"libgomp.so.1", "libssl.so.3", "libcrypto.so.3"} or not openssl:
            self.log("IA: el motor no abre en este Linux:", (re.findall(r"version .*? not found", dijo) or sorted(faltan) or [dijo.strip()[-200:]])[0])
            return False
        if "libgomp.so.1" in faltan:  # viene con el traductor rapido
            suyas = glob.glob(os.path.join(sysconfig.get_paths()["platlib"], "*.libs", "libgomp-*"))
            if suyas:
                shutil.copyfile(suyas[0], os.path.join(aca, "libgomp.so.1"))
        if faltan - {"libgomp.so.1"}:
            paquete = os.path.join(self.carpeta, "openssl.zip")
            bajar(openssl[0], paquete, openssl[1], seguir=seguir)
            with zipfile.ZipFile(paquete) as z:
                for dentro in z.namelist():
                    m = re.fullmatch(r"[^/]+/(lib(?:ssl|crypto))-\w+\.so\.3", dentro)
                    if m:  # con su nombre, que es como se buscan entre ellas, y con el que busca el motor
                        suya, pedida = os.path.join(aca, os.path.basename(dentro)), os.path.join(aca, m[1] + ".so.3")
                        for viejo in (suya, pedida):
                            if os.path.exists(viejo):
                                os.remove(viejo)
                        Path(suya).write_bytes(z.read(dentro))
                        os.link(suya, pedida)
            os.remove(paquete)
        return self._abre()

    # ---------------------------------------------------------------- prenderlo y apagarlo
    def abierto(self):
        p = self._proc
        return p is not None and p.poll() is None

    def abrir(self):
        """Prende el motor con el modelo cargado (unos segundos). El motor reparte solo entre la placa y el procesador."""
        with self._turno:  # si lo piden dos a la vez, el segundo espera que arranque: no se prenden dos
            if not self.abierto():
                self._prender()

    def _prender(self):
        chico = self._modelo == "chico"
        for extra in ([], ["--device", "none"]) if chico else ([],):  # si la placa no deja, el chico anda igual en el procesador
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                puerto = s.getsockname()[1]
            self._clave, self._url = secrets.token_urlsafe(24), f"http://127.0.0.1:{puerto}"
            args = [self.motor, "-m", self.archivo(), "-c", str(CONTEXTO), "-np", str(A_LA_VEZ), "-kvu", "-ub", "256", "-fa", "on",
                    "-ctk", "q8_0", "-ctv", "q8_0", "-fitt", "400", "--host", "127.0.0.1", "--port", str(puerto), "--jinja",
                    "--no-webui", "--offline", "--log-file", os.path.join(self.carpeta, "motor.log"), *extra]
            t0 = time.time()
            p = self._proc = subprocess.Popen(args, cwd=os.path.dirname(self.motor), env={**os.environ, "LLAMA_API_KEY": self._clave},
                                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                              creationflags=SIN_VENTANA | SIN_APURO)
            self._trabajo = _atar(p)
            while p.poll() is None and time.time() - t0 < 240:
                try:
                    if requests.get(self._url + "/health", timeout=3).ok:
                        self.log(f"Traductor con IA: {self.modelo['nombre']} listo en {time.time() - t0:.0f}s"
                                 + (" (sin la placa de video)" if extra else ""))
                        return
                except requests.RequestException:
                    pass
                time.sleep(0.3)
            if self._proc is not p:  # lo cerraron mientras arrancaba
                raise Pausa()
            self.cerrar()
        if not WINDOWS and not self._abre() and self._completar():  # se actualizo el sistema y ya no trae lo que el motor pedia
            return self._prender()
        if chico:
            self._no_hasta = time.time() + 6 * 3600
        else:
            self._modelo = "chico"
        raise NoArranca("ver motor.log" + ("" if chico else "; pruebo con el modelo chico"))

    def cerrar(self):
        """Lo apaga ya, aunque este traduciendo: el que estaba esperando la respuesta recibe Pausa."""
        p, self._proc = self._proc, None
        if p is not None:
            try:
                p.kill()
                p.wait(15)
            except (OSError, subprocess.SubprocessError):
                pass
            if isinstance(self._trabajo, linux.Leash):
                self._trabajo.release()

    # ---------------------------------------------------------------- traducir
    def _pedir(self, texto, maximo):
        p = self._proc
        try:
            r = requests.post(self._url + "/v1/chat/completions", timeout=(10, 600), headers={"Authorization": "Bearer " + self._clave},
                              json={"messages": [{"role": "user", "content": texto}], "temperature": 0, "max_tokens": maximo,
                                    "chat_template_kwargs": {"enable_thinking": False}})
        except requests.RequestException:
            if p is not None and self._proc is not p:
                raise Pausa()
            raise
        return r.json()["choices"][0]["message"]["content"] or "" if r.ok else ""  # no le entro esta tanda: se pide de nuevo en partes

    def _nombres(self, palabras, destino, titulo):
        """{nombre chino: como escribirlo}, para que cada persona se llame siempre igual. Van en un solo pedido, asi todos salen en el
        mismo estilo; lo que no es un nombre (童子军, "boy scouts") se descarta o queda bien traducido igual."""
        if self._modelo != "grande" or not palabras:  # con el chico no esta probado
            return {}
        palabras = palabras[:60]
        r = separar(self._pedir(armar([(z, "") for z in palabras], destino, titulo), 60 + 20 * len(palabras)), len(palabras))
        return {z: CONFUNDE.get(z, t.rstrip(".")) for z, t in zip(palabras, r) if z in CONFUNDE or es_nombre(t)}

    def _tanda(self, filas, destino, titulo, antes, nombres):
        """filas: [(texto, ingles o "")]; antes: [(texto, traduccion o "")]. Devuelve las traducciones; "" donde no sirvio."""
        r = separar(self._pedir(armar(filas, destino, titulo, antes, nombres), 60 + sum(12 + 4 * len(z) for z, _ in filas)), len(filas))
        if len(filas) > 1 and not r[-1]:  # contesto uno menos: junto dos ("Not" / "yet.") y los que siguen tienen la frase del de al lado
            return [""] * len(filas)
        return [revisar(z, t, destino) for (z, _), t in zip(filas, r)]

    def traducir(self, textos, destino, titulo="", ingles=None, cuales=None, ya=None, hecho=lambda i, t: None, seguir=lambda: True, nombres=()):
        """Traduce los renglones `cuales` (todos si no se dice) y avisa cada uno con hecho(posicion, traduccion), desde el principio
        hacia el final. ingles: lo mismo dicho en ingles por una persona, donde haya: ayuda a entender. ya: {posicion: traduccion} de
        los que no hace falta traducir, para el contexto. nombres: los de persona que se repiten. Lo que no salga bien no se avisa.
        Devuelve cuantos tradujo."""
        cuales = [i for i in (range(len(textos)) if cuales is None else cuales) if textos[i].strip()]
        listos = dict(ya or {})
        tandas = [cuales[k:k + TANDA] for k in range(0, len(cuales), TANDA)]

        def pasar(idx, n):
            """Una tanda; lo que falte se pide de nuevo en tandas mas chicas."""
            antes = [(textos[j], listos.get(j, "")) for j in range(max(0, idx[0] - ANTES), idx[0]) if textos[j].strip()]
            faltan = []
            for i, t in zip(idx, self._tanda([(textos[i], (ingles[i] if ingles else "") or "") for i in idx], destino, titulo, antes, fijos)):
                if t:
                    listos[i] = t
                    hecho(i, t)
                else:
                    faltan.append(i)
            if faltan and n > 1:
                n = max(1, n // 4)
                for k in range(0, len(faltan), n):
                    pasar(faltan[k:k + n], n)

        def tramo(grupo):  # tandas seguidas: cada una ve como quedo la anterior
            for idx in grupo:
                if not seguir():
                    return
                pasar(idx, TANDA)

        self.abrir()
        fijos = self._nombres(list(nombres), destino, titulo)
        with ThreadPoolExecutor(A_LA_VEZ) as p:
            list(p.map(tramo, [tandas[k:k + TRAMO] for k in range(0, len(tandas), TRAMO)]))
        return sum(i in listos for i in cuales)


    def palabras(self, texto):
        """Lo que alguien escribe en un buscador, en chino y como lo buscarian alla. "" si no salio algo que sirva."""
        self.abrir()
        r = self._pedir("把下面这个视频网站的搜索词翻译成简体中文，用中国人在B站搜索时会用的说法。原文是拉丁美洲西班牙语或英语。"
                        "专有名词用中国通行的译名，没有通行译名的保留原文。只输出搜索词，不要解释。\n"
                        "例：juegos para chicos → 儿童游戏；cómo hacer pan → 面包做法\n\n" + texto, 60)  # sin ejemplo, "chicos" eran varones
        r = re.sub(r"<(pot|think)>.*?(</\1>|$)", "", r, flags=re.S).strip(" \n\t\"'“”。.「」《》")
        return r if HAN.search(r) and "\n" not in r and len(r) <= 40 else ""


CONFUNDE = {"蒋中正": "Chiang Kai-shek"}  # es su otro nombre: la IA escribia el de su hijo


def es_nombre(t):
    """"Eddie Peng" si, "bisabuelo" no."""
    return 2 <= len(t.split()) <= 4 and all(w[0].isupper() for w in t.split())


def armar(filas, destino, titulo="", antes=(), nombres=None):
    """El pedido, en chino porque asi lo entrenaron. Los numeros son para saber cual es cual a la vuelta."""
    partes = ["【背景信息】"]
    fijos = [f"{z} = {t}" for z, t in (nombres or {}).items() if any(z in f or z[1:] in f for f, _ in filas)]  # tambien sin el apellido
    if fijos:
        partes.append("人名写法（只在确实是人名时使用，前后保持一致）：" + "；".join(fijos))
    partes.append("视频字幕" + (f"，标题：{titulo}" if titulo else ""))
    if antes:
        partes += ["前文及译文："] + [f"{z} → {t}" if t else z for z, t in antes]
    if any(e for _, e in filas):
        partes += ["对应的英文字幕（供参考）："] + [f"[{k}] {e}" for k, (_, e) in enumerate(filas, 1) if e]
    partes += ["", f"请结合背景信息将以下字幕翻译为{IDIOMAS[destino]}，保留每行开头的编号，每个编号一行，只输出译文。", "", "【待翻译文本】"]
    return "\n".join(partes + [f"[{k}] {z}" for k, (z, _) in enumerate(filas, 1)])


def separar(respuesta, n):
    """De la respuesta "[1] ... [2] ..." a una lista de n textos ("" el que falte)."""
    respuesta = re.sub(r"<(pot|think)>.*?(</\1>|$)", "", respuesta, flags=re.S)  # a veces piensa en voz alta
    out, ultimo = {}, 0
    for linea in respuesta.split("\n"):
        m = re.match(r"\s*\[(\d+)\]\s*(.*)", linea)
        if m and int(m[1]) not in out:
            ultimo = int(m[1])
            out[ultimo] = m[2].strip()
        elif not m and ultimo and linea.strip():
            out[ultimo] = f"{out[ultimo]} {linea.strip()}".strip()
    return [out.get(k, "") for k in range(1, n + 1)]


COMILLAS = re.compile(r'^["“«](.*)["”»][.,]?$')
RAYA = re.compile(r"^[-–—]\s*")


def revisar(original, texto, destino="es"):
    """Arregla detalles y descarta lo que no es una traduccion."""
    t = re.sub(r"\s+", " ", texto).strip()
    if not RAYA.match(original):  # cuando alguien cuenta lo que dijo otro, agrega rayas y comillas que en el original no estan
        t = RAYA.sub("", t)
    m = COMILLAS.match(t)
    if m and not re.search(r"[“”\"「」『』《》]", original) and '"' not in m[1]:
        t = m[1].strip()
    t = re.sub(r"([!?…])\.$", r"\1", t)
    if (HAN.search(t) and destino not in CON_HAN) or len(t) > 40 + 9 * len(original) or re.search(r"</?\w+>|\[\d+\]", t):
        return ""
    return t


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    tr = Traductor(sys.argv[1])
    renglones = [x.rstrip("\n") for x in sys.stdin]
    try:
        tr.traducir(renglones, (sys.argv[2:] or ["es"])[0], hecho=lambda i, t: print(f"{renglones[i]}  ->  {t}", flush=True))
    finally:
        tr.cerrar()
