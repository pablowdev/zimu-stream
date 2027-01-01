"""
Avisa que alguien usa Zimu Stream: una vez por dia como mucho, y sin decir quien es ni que mira. Sirve para saber cuanta gente la usa, y se apaga
en la configuracion. El celular y la tele avisan por su cuenta (Uso.kt), y le hacen caso a lo que se eligio en la PC.

Se manda que aparato es, la version, el idioma del sistema, si se instalo de cero, y dos dias: el primero y el ultimo en que se conto. Esos dias se los
dice zimu.stream al contestarle y quedan anotados aca (uso.json): asi no se cuenta dos veces el mismo aparato, sin ponerle un numero que lo siga.
`n` sirve para un solo aviso: si la respuesta no llega hay que mandarlo otra vez, y con el se reconoce que es el mismo.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import threading
import time
import urllib.request
from pathlib import Path

URL = "https://zimu.stream/uso"
RETRY_S = (60, 300, 1800)  # si no hubo internet
KEEP_S = 3600  # hasta cuando se insiste despues de la ultima vez que alguien la uso
MAX_WAIT_S = 2 * 86400
DAY = re.compile(r"20\d\d-\d\d-\d\d")
NUMBER = re.compile(r"[0-9a-f]{16}")
EMPTY = {"nueva": False, "primera": "", "antes": "", "aparte": False, "n": "", "enviado": 0, "vence": 0}


def address(conf: dict, folder: Path | str) -> str:
    """Adonde avisa este Zimu Stream. Nada en una carpeta de trabajo (git) ni en la PC de quien lo hace, que es la que tiene una direccion propia."""
    if trial := os.environ.get("ZIMU_USO"):  # las pruebas: a otro lado, o a ninguno
        return trial if trial.startswith("http") else ""
    return "" if conf.get("direccion_fija") or (Path(folder) / ".git").exists() else URL


def counted(conf: dict, folder: Path | str) -> bool:
    """Si se cuentan este Zimu Stream y los aparatos vinculados."""
    return conf.get("avisar_uso") is not False and bool(address(conf, folder))


class Use:
    def __init__(self, file: Path, to: str, who: dict, new: bool) -> None:
        """`who`: {"que", "version", "idioma"}. `new`: si recien se instala; solo importa la primera vez."""
        self.file, self.to, self.who, self.on = file, to, who, True
        self._next = self._seen = float("-inf")
        self._fails = 0
        try:
            saved = json.loads(file.read_text(encoding="utf-8"))
            self.data = {k: saved[k] if type(saved.get(k)) is type(v) else v for k, v in EMPTY.items()}
        except (OSError, ValueError, AttributeError):
            self.data = {**EMPTY, "nueva": new}
        if not NUMBER.fullmatch(self.data["n"]):
            self._save({**self.data, "n": secrets.token_hex(8)})

    def _save(self, data: dict) -> None:
        self.data = data
        tmp = self.file.with_name(self.file.name + ".tmp")
        try:
            self.file.parent.mkdir(parents=True, exist_ok=True)
            tmp.write_text(json.dumps(data), encoding="utf-8")
            os.replace(tmp, self.file)
        except OSError:  # no se pudo anotar: la proxima vez se vuelve a contar
            pass

    def due(self) -> bool:
        """Si falta avisar. Con el reloj atrasado avisa de mas, y se le contesta que hoy ya se conto."""
        return self.on and bool(self.to) and not self.data["enviado"] <= time.time() < self.data["vence"]

    def used(self) -> None:
        self._seen = time.monotonic()

    def report(self) -> None:
        """Lo manda, si falta y alguien la esta usando. Se llama cada tanto."""
        now = time.monotonic()
        if self.due() and now - self._seen < KEEP_S and now >= self._next:
            self._next = float("inf")  # de a uno
            threading.Thread(target=self._send, daemon=True).start()

    def _send(self) -> None:
        d = self.data
        body = {**self.who, **{k: d[k] for k in ("n", "primera", "antes", "nueva", "aparte")}}
        request = urllib.request.Request(self.to, data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "User-Agent": f"ZimuStream/{self.who['version']}"})
        try:
            with urllib.request.urlopen(request, timeout=15) as r:
                answer = json.loads(r.read(2000))
            day, aside, wait = answer["dia"], answer["aparte"] is True, int(answer["espera"])
            if not (day == "" or DAY.fullmatch(day)) or not 0 < wait <= MAX_WAIT_S:
                raise ValueError(day)
        except Exception:  # noqa: BLE001  (pase lo que pase, se prueba mas tarde)
            self._next = time.monotonic() + RETRY_S[min(self._fails, len(RETRY_S) - 1)]
            self._fails += 1
            return
        now = int(time.time())
        self._save({**d, "antes": day, "aparte": aside, "primera": d["primera"] or ("" if aside else day), "n": secrets.token_hex(8), "enviado": now, "vence": now + wait})
        self._next, self._fails = float("-inf"), 0
