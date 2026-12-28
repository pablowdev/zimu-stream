"""Muestra una pagina adentro de una ventana del programa, con el visor web que ya trae Windows (WebView2, el motor de Edge).

Se le habla directo con ctypes: no hay que instalar ni bajar nada. Si la PC no lo tiene o algo falla, avisa con `on_fail`
y el Panel abre la pagina en el navegador. Todo corre en el hilo de la ventana, que es el que atiende los mensajes.

Los avisos del visor llegan en medio del trabajo de Tk, y Tk cierra el programa si se lo usa en ese momento: por eso se
guardan y los entrega `WebPane.attend`, que la ventana llama cada tanto.
"""
import collections
import ctypes
import functools
import os
import uuid
import winreg
from ctypes import wintypes
from typing import Callable

RUNTIME_KEY = "SOFTWARE\\Microsoft\\EdgeUpdate\\ClientState\\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
ARCH = {"AMD64": "x64", "ARM64": "arm64", "X86": "x86"}
E_NOINTERFACE = -2147467262
IID_UNKNOWN = uuid.UUID("00000000-0000-0000-c000-000000000046")
# Las dos primeras respuestas las pide por su nombre; las demas, nunca
IID_ENVIRONMENT_READY = uuid.UUID("4e8a3389-c9d8-4bd2-b6b5-124fee6cc14d")
IID_CONTROLLER_READY = uuid.UUID("6c4819f3-c9b7-4260-8127-c9f5bde7f68c")
IID_CONTROLLER_2 = uuid.UUID("c979903e-d4ca-4228-92eb-47ee3fa96eab")

# Lugar de cada funcion en las tablas de WebView2.h: no cambian nunca, las nuevas van en otra interfaz
ENV_CREATE_CONTROLLER = 3
CTL_PUT_VISIBLE, CTL_PUT_BOUNDS, CTL_MOVE_FOCUS, CTL_CLOSE, CTL_GET_WEBVIEW, CTL2_PUT_BACKGROUND = 4, 6, 12, 24, 25, 27
WV_GET_SETTINGS, WV_NAVIGATE, WV_ON_NAVIGATED, WV_ON_PROCESS_FAILED, WV_RUN_SCRIPT = 3, 5, 15, 25, 29
WV_ON_PERMISSION, WV_ON_MESSAGE, WV_ON_NEW_WINDOW, WV_ON_FULLSCREEN, WV_IS_FULLSCREEN = 23, 34, 44, 52, 54
SET_STATUS_BAR, SET_DEVTOOLS, SET_ERROR_PAGE = 10, 12, 20
READ_CLIPBOARD, ALLOW = 6, 1

_keep_alive: list = []  # el visor puede soltar estos objetos despues de cerrado: no se liberan nunca (son unos pocos bytes)


def runtime_dll() -> str | None:
    """El programa del visor que instalo Windows, o None si esta PC no lo tiene."""
    arch = ARCH.get(os.environ.get("PROCESSOR_ARCHITECTURE", "").upper(), "x64")
    for root, view in ((winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY), (winreg.HKEY_CURRENT_USER, 0)):
        try:
            with winreg.OpenKey(root, RUNTIME_KEY, 0, winreg.KEY_READ | view) as key:
                folder = str(winreg.QueryValueEx(key, "EBWebView")[0])
        except OSError:
            continue
        dll = os.path.join(folder, "EBWebView", arch, "EmbeddedBrowserWebView.dll")
        if folder and os.path.isfile(dll):
            return dll
    return None


def _method(obj: int, index: int, *types):
    """La funcion `index` de un objeto del visor. Si falla, levanta OSError."""
    table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    return functools.partial(ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *types)(table[index]), obj)


def _reference(obj: int, add: bool) -> None:
    table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(table[1 if add else 2])(obj)


def _object(obj: int, index: int) -> int:
    """Pide otro objeto: `obj` tiene en `index` una funcion que lo entrega."""
    out = ctypes.c_void_p()
    _method(obj, index, ctypes.POINTER(ctypes.c_void_p))(ctypes.byref(out))
    return out.value or 0


def _text(obj: int, index: int) -> str:
    out = ctypes.c_void_p()
    _method(obj, index, ctypes.POINTER(ctypes.c_void_p))(ctypes.byref(out))
    text = ctypes.wstring_at(out.value) if out.value else ""
    ctypes.windll.ole32.CoTaskMemFree(out)
    return text


def _flag(obj: int, index: int) -> bool:
    out = wintypes.BOOL()
    _method(obj, index, ctypes.POINTER(wintypes.BOOL))(ctypes.byref(out))
    return bool(out.value)


class _Answer:
    """Lo minimo para que el visor nos llame: un objeto con tres funciones de rigor y una nuestra."""

    def __init__(self, call: Callable, iid: uuid.UUID | None = None, first=ctypes.c_void_p) -> None:
        known = {i.bytes_le for i in (IID_UNKNOWN, iid) if i}

        def query(this, wanted, out):
            ok = ctypes.string_at(wanted, 16) in known
            out[0] = this if ok else None
            return 0 if ok else E_NOINTERFACE

        def invoke(_this, a, b):
            call(a, b)
            return 0

        count = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
        self.functions = (
            ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(query),
            count(lambda _this: 1),
            count(lambda _this: 1),
            ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, first, ctypes.c_void_p)(invoke),
        )
        self.table = (ctypes.c_void_p * 4)(*(ctypes.cast(f, ctypes.c_void_p).value for f in self.functions))
        self.body = (ctypes.c_void_p * 1)(ctypes.addressof(self.table))
        self.address = ctypes.addressof(self.body)
        _keep_alive.append(self)


class WebPane:
    """Una pagina que ocupa toda la ventana `hwnd`. Los avisos llegan cuando se llama a `attend`."""

    def __init__(
        self,
        hwnd: int,
        data_dir: str,
        on_loaded: Callable[[bool], None],
        on_fail: Callable[[str], None],
        on_message: Callable[[str], None] = lambda _text: None,
        on_link: Callable[[str], None] = lambda _url: None,
        on_fullscreen: Callable[[bool], None] = lambda _on: None,
        background: tuple[int, int, int] = (38, 38, 36),
    ) -> None:
        self.hwnd, self.background = hwnd, background
        self.notices: collections.deque = collections.deque()
        self.on_loaded, self.on_fail, self.on_message = self._later(on_loaded), self._later(on_fail), self._later(on_message)
        self.on_link, self.on_fullscreen = self._later(on_link), self._later(on_fullscreen)
        self.controller = self.view = 0
        self.closed = False
        self.pending_url = ""
        self.size = (0, 0)
        try:
            dll = runtime_dll()
            if not dll:
                raise OSError("esta PC no tiene el visor web de Windows")
            ctypes.windll.ole32.CoInitializeEx(None, 2)
            create = ctypes.WinDLL(dll).CreateWebViewEnvironmentWithOptionsInternal
            create.restype = ctypes.HRESULT
            create.argtypes = [ctypes.c_bool, ctypes.c_int, ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_void_p]
            create(True, 0, data_dir, None, _Answer(self._environment_ready, IID_ENVIRONMENT_READY, ctypes.c_long).address)
        except (OSError, AttributeError) as exc:
            self._fail(str(exc))

    def _later(self, call: Callable) -> Callable:
        return lambda *args: self.notices.append((call, args))

    def attend(self) -> None:
        """Entrega los avisos que llegaron. Hay que llamarla seguido desde un evento de la ventana (`after`)."""
        while self.notices:
            call, args = self.notices.popleft()
            call(*args)

    def _fail(self, why: str) -> None:
        if not self.closed:
            self.close()
            self.on_fail(why)

    def _environment_ready(self, error: int, environment: int) -> None:
        if self.closed:
            return
        try:
            if error or not environment:
                raise OSError(f"el visor no arranco ({error & 0xFFFFFFFF:08x})")
            answer = _Answer(self._controller_ready, IID_CONTROLLER_READY, ctypes.c_long).address
            _method(environment, ENV_CREATE_CONTROLLER, wintypes.HWND, ctypes.c_void_p)(self.hwnd, answer)
        except OSError as exc:
            self._fail(str(exc))

    def _controller_ready(self, error: int, controller: int) -> None:
        if self.closed:
            if controller:
                _method(controller, CTL_CLOSE)()
            return
        try:
            if error or not controller:
                raise OSError(f"el visor no pudo abrirse en la ventana ({error & 0xFFFFFFFF:08x})")
            _reference(controller, add=True)
            self.controller = controller
            self.view = _object(controller, CTL_GET_WEBVIEW)
            self._set_background()
            settings = _object(self.view, WV_GET_SETTINGS)
            for index in (SET_STATUS_BAR, SET_DEVTOOLS, SET_ERROR_PAGE):
                _method(settings, index, wintypes.BOOL)(False)
            _reference(settings, add=False)
            self._listen(WV_ON_NAVIGATED, lambda _view, args: self.on_loaded(_flag(args, 3)))
            self._listen(WV_ON_PROCESS_FAILED, self._process_failed)
            self._listen(WV_ON_MESSAGE, lambda _view, args: self.on_message(_text(args, 5)))
            self._listen(WV_ON_PERMISSION, self._permission)
            self._listen(WV_ON_NEW_WINDOW, self._new_window)
            self._listen(WV_ON_FULLSCREEN, lambda view, _args: self.on_fullscreen(_flag(view, WV_IS_FULLSCREEN)))
            self.resize(*self.size)
            if self.pending_url:
                self.navigate(self.pending_url)
        except OSError as exc:
            self._fail(str(exc))

    def _set_background(self) -> None:
        """El color de la app desde el primer momento, para que no aparezca en blanco mientras carga."""
        out = ctypes.c_void_p()
        iid = (ctypes.c_ubyte * 16)(*IID_CONTROLLER_2.bytes_le)
        try:
            _method(self.controller, 0, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))(iid, ctypes.byref(out))
            red, green, blue = self.background
            _method(out.value, CTL2_PUT_BACKGROUND, ctypes.c_uint32)(255 | red << 8 | green << 16 | blue << 24)
            _reference(out.value, add=False)
        except OSError:
            pass  # un visor viejo: se ve blanco un instante

    def paint(self, background: tuple[int, int, int]) -> None:
        self.background = background
        if self.controller:
            self._set_background()

    def _listen(self, index: int, call: Callable) -> None:
        token = ctypes.c_int64()
        _method(self.view, index, ctypes.c_void_p, ctypes.c_void_p)(_Answer(call).address, ctypes.byref(token))

    def _process_failed(self, _view: int, args: int) -> None:
        kind = ctypes.c_int()
        _method(args, 3, ctypes.POINTER(ctypes.c_int))(ctypes.byref(kind))
        if kind.value in (0, 1):  # el visor entero o la pagina; de lo demas (la placa de video, por ejemplo) se recupera solo
            self._fail("el visor se cerro")

    def _permission(self, _view: int, args: int) -> None:
        """El boton «Pegar» lee lo que copiaste: es nuestra pagina, no hace falta preguntar. Lo demas lo pregunta el visor."""
        kind = ctypes.c_int()
        _method(args, 4, ctypes.POINTER(ctypes.c_int))(ctypes.byref(kind))
        if kind.value == READ_CLIPBOARD:
            _method(args, 7, ctypes.c_int)(ALLOW)

    def _new_window(self, _view: int, args: int) -> None:
        """Los enlaces que abren otra pagina van al navegador de siempre."""
        _method(args, 6, wintypes.BOOL)(True)
        self.on_link(_text(args, 3))

    def navigate(self, url: str) -> None:
        self.pending_url = url
        if self.view:
            _method(self.view, WV_NAVIGATE, ctypes.c_wchar_p)(url)

    def run(self, script: str, then: Callable[[str], None] = lambda _json: None) -> None:
        """Corre algo en la pagina. `then` recibe el resultado en JSON."""
        tell = self._later(then)
        answer = _Answer(lambda _error, text: tell(ctypes.wstring_at(text) if text else "null"), first=ctypes.c_long)
        _method(self.view, WV_RUN_SCRIPT, ctypes.c_wchar_p, ctypes.c_void_p)(script, answer.address)

    def resize(self, width: int, height: int) -> None:
        self.size = (width, height)
        if self.controller and width > 1 and height > 1:
            _method(self.controller, CTL_PUT_BOUNDS, wintypes.RECT)(wintypes.RECT(0, 0, width, height))

    def show(self, visible: bool) -> None:
        if self.controller:
            _method(self.controller, CTL_PUT_VISIBLE, wintypes.BOOL)(visible)

    def focus(self) -> None:
        if self.controller:
            _method(self.controller, CTL_MOVE_FOCUS, ctypes.c_int)(0)

    def close(self) -> None:
        """Cierra la pagina y libera su memoria. Se puede llamar mas de una vez."""
        self.closed = True
        self.notices.clear()
        controller, view, self.controller, self.view = self.controller, self.view, 0, 0
        try:
            if controller:
                _method(controller, CTL_CLOSE)()
        except OSError:
            pass
        for obj in (view, controller):
            if obj:
                _reference(obj, add=False)
