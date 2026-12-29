"""
Copias de los videos que la ventana, el navegador o el celular no pueden mostrar tal como estan: peliculas con sonido Dolby o DTS, con la
imagen en HEVC en un equipo que no la entiende, o archivos .avi, .ts y .wmv. La pagina la pide al abrir el video (web/formatos.js) y se
hace una sola vez. El original no se toca: Stremio lo usa siempre, y la app de la tele casi siempre.

Hay dos: 1, con la imagen como esta y el sonido en AAC (un par de minutos por pelicula), y 2, tambien con la imagen en H.264 a 1080p, que
la entiende cualquiera (tarda bastante mas).
"""
import hashlib
import os
import re
import shutil
import subprocess
import threading

import fuente

MAX_GB = 40  # si entre todas ocupan mas, se borran las que hace mas que nadie mira
LIBRE_GB = 3  # lo que tiene que quedar libre en el disco
DE_FONDO = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
# en la placa de video, si se puede; si no, en el procesador
CON_QUE = (("h264_nvenc", ["-preset", "p4", "-rc", "vbr", "-cq", "23", "-b:v", "0", "-maxrate", "12M", "-bufsize", "24M"]),
           ("h264_qsv", ["-global_quality", "23"]), ("h264_amf", ["-rc", "cqp", "-qp_i", "22", "-qp_p", "24"]),
           ("libx264", ["-preset", "veryfast", "-crf", "22", "-threads", str(max(2, (os.cpu_count() or 4) // 2))]))
A_1080 = "scale=w='min(1920,iw)':h='min(1080,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2"
SIN_HDR = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv"


class SinLugar(Exception):
    pass


def formato(path):
    """Lo que hace falta para saber si un equipo lo puede mostrar."""
    f = fuente.ficha(path)
    sonido = fuente.principal(f)
    return {"archivo": os.path.splitext(path)[1].lower().lstrip("."), "imagen": f["imagen"].get("tipo", ""), "bits": f["imagen"].get("bits", 8),
            "sonido": sonido["tipo"] if sonido else ""}


class Copias:
    def __init__(self, carpeta, log):
        self.carpeta, self._log = carpeta, log
        self._candado, self._de_a_una = threading.Lock(), threading.Lock()
        self._ayuda = ["-hwaccel", "auto"]  # que la placa de video tambien lea el original
        self._haciendo, self._fallo = {}, {}  # (video, cual) -> la parte que lleva, de 0 a 1; por que no se pudo
        os.makedirs(carpeta, exist_ok=True)
        for x in os.listdir(carpeta):  # quedo por la mitad
            if x.endswith(".parte"):
                self._borrar(x)

    def _borrar(self, nombre):
        try:
            os.remove(os.path.join(self.carpeta, nombre))
        except OSError:  # la estan mirando
            pass

    def _nombre(self, vid, path):
        st = os.stat(path)  # si el video cambia, la copia ya no sirve
        return f"{vid}.{hashlib.sha1(f'{st.st_size}|{int(st.st_mtime)}'.encode()).hexdigest()[:8]}"

    def lista(self, vid, path, cual):
        """El archivo de esa copia, si ya esta hecha."""
        p = os.path.join(self.carpeta, f"{self._nombre(vid, path)}.{cual}.mp4")
        return p if os.path.exists(p) else ""

    def cuales(self, vid, path):
        return [n for n in (1, 2) if path and self.lista(vid, path, n)]

    def haciendo(self):
        return [vid for vid, _ in self._haciendo]

    def estado(self, vid, path, cual):
        """error: "lugar" si no entra en el disco."""
        return {"lista": bool(self.lista(vid, path, cual)), "progreso": min(99, int(100 * self._haciendo.get((vid, cual), 0))),
                "error": self._fallo.get((vid, cual), "")}

    def pedir(self, vid, path, cual):
        """La empieza a hacer, si hace falta, y dice como va."""
        with self._candado:
            if not self.lista(vid, path, cual) and (vid, cual) not in self._haciendo:
                self._fallo.pop((vid, cual), None)
                self._haciendo[(vid, cual)] = 0.0
                threading.Thread(target=self._hacer, args=(vid, path, cual), daemon=True).start()
        return self.estado(vid, path, cual)

    def _hacer(self, vid, path, cual):
        final = os.path.join(self.carpeta, f"{self._nombre(vid, path)}.{cual}.mp4")
        try:
            with self._de_a_una:
                f = fuente.ficha(path)
                pesa = os.path.getsize(path) if cual == 1 else f["dura"] / 3600 * 3e9
                if shutil.disk_usage(self.carpeta).free < pesa + LIBRE_GB * 1e9:
                    raise SinLugar
                self._log(f"Copia {cual} de {vid}: la empiezo ({f['imagen'].get('tipo')}, {[a['tipo'] for a in f['audio']]})")
                if not any(self._correr(path, como, final + ".parte", f["dura"], (vid, cual)) for como in self._recetas(f, cual)):
                    raise RuntimeError("ffmpeg no pudo")
                os.replace(final + ".parte", final)
                self._log(f"Copia {cual} de {vid}: lista, {os.path.getsize(final) / 1e6:.0f} MB")
        except Exception as e:
            self._fallo[(vid, cual)] = "lugar" if isinstance(e, SinLugar) else "error"
            self._log(f"Copia {cual} de {vid}: no pude:", repr(e)[:200])
            self._borrar(os.path.basename(final) + ".parte")
        finally:
            self._haciendo.pop((vid, cual), None)

    @staticmethod
    def _recetas(f, cual):
        """Lo que va despues del archivo de entrada, en el orden en que conviene probar."""
        imagen, sonido = f["imagen"], fuente.principal(f)
        if not imagen:
            return
        pistas = ["-map", f"0:{imagen['pista']}", *(["-map", f"0:{sonido['pista']}"] if sonido else []), "-sn", "-dn", "-map_chapters", "-1"]
        voz = (["-c:a", "copy"] if sonido["tipo"] in ("aac", "mp3") else ["-c:a", "aac", "-b:a", "192k", "-ac", "2"]) if sonido else []
        if cual == 1:
            yield [*pistas, "-c:v", "copy", *(["-tag:v", "hvc1"] if imagen["tipo"] == "hevc" else []), *voz]
            return
        filtros = ",".join([A_1080, "bwdif=mode=send_frame:deint=interlaced", *([SIN_HDR] if imagen["hdr"] else []), "format=yuv420p"])
        for codec, opciones in CON_QUE:
            yield [*pistas, "-vf", filtros, "-c:v", codec, *opciones, *voz]

    def _correr(self, path, como, salida, dura, clave):
        p = subprocess.Popen([fuente._programa("ffmpeg"), "-nostdin", "-v", "error", "-y", *self._ayuda, "-fflags", "+genpts", "-i", path, *como,
                              "-max_muxing_queue_size", "4096", "-movflags", "+faststart", "-progress", "pipe:1", "-f", "mp4", salida],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", creationflags=fuente.SIN_VENTANA | DE_FONDO)
        dijo = ""
        for linea in p.stdout:
            m = re.match(r"out_time_us=(\d+)", linea)
            if m and dura:
                self._haciendo[clave] = max(self._haciendo.get(clave, 0), min(1.0, int(m[1]) / 1e6 / dura))
            elif linea.strip() and not re.match(r"\w+=", linea):
                dijo = linea.strip()
        if p.wait() < 0 and self._ayuda:  # en Linux, si falta la biblioteca de alguna placa, ffmpeg no sigue sin ella: se corta
            self._ayuda = []
            return self._correr(path, como, salida, dura, clave)
        if p.returncode and como[como.index("-c:v") + 1] in ("copy", CON_QUE[-1][0]):  # que esta PC no tenga cierta placa no es un error
            self._log(f"Copia {clave[1]} de {clave[0]}: ffmpeg dijo: {dijo[:300]}")
        return p.returncode == 0

    def limpiar(self, videos):
        """videos: {id: archivo} de los que siguen en la lista."""
        sirven = {self._nombre(vid, path) for vid, path in videos.items() if path and os.path.exists(path)}
        for x in os.listdir(self.carpeta):
            if x.endswith(".mp4") and x.rsplit(".", 2)[0] not in sirven:
                self._borrar(x)
        quedan = sorted((os.stat(x.path).st_atime, x.stat().st_size, x.name) for x in os.scandir(self.carpeta) if x.name.endswith(".mp4"))
        total = sum(pesa for _, pesa, _ in quedan)
        for _, pesa, nombre in quedan[:-1]:
            if total > MAX_GB * 1024 ** 3:
                self._borrar(nombre)
                total -= pesa
