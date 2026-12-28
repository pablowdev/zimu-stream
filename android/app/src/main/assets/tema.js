/* Los colores de toda la app: oscuros o claros. Se carga en el <head>, así la pantalla ya aparece con los que elegiste.
   Lo usan la PC, la tele y la página para instalar en Stremio; el celular lleva una copia igual. Sin nada moderno: hay teles con
   navegadores de 2019. */
(function () {
  "use strict";
  var CLAVE = "zimu_tema", FONDO = { oscuro: "#262624", claro: "#f0eee6" };
  var elegido = null;
  try { elegido = localStorage.getItem(CLAVE); } catch (e) { /* sin lugar para guardar: quedan los oscuros */ }

  function pintar(tema) {
    document.documentElement.setAttribute("data-tema", tema);
    var barra = document.querySelector('meta[name="theme-color"]');
    if (barra) barra.setAttribute("content", FONDO[tema]);
    // La ventana de la PC y las apps de Android pintan igual lo que queda alrededor de la página
    var pc = window.chrome && window.chrome.webview, android = window.ZimuAndroid || window.ZimuTele;
    if (pc) pc.postMessage(JSON.stringify({ pedir: "tema", valor: tema }));
    if (android && android.tema) android.tema(tema);
  }

  window.ZimuTema = {
    actual: function () { return document.documentElement.getAttribute("data-tema"); },
    cambiar: function () {
      var nuevo = this.actual() === "claro" ? "oscuro" : "claro";
      try { localStorage.setItem(CLAVE, nuevo); } catch (e) { /* vale hasta cerrar */ }
      pintar(nuevo);
      return nuevo;
    },
  };
  pintar(elegido === "claro" ? "claro" : "oscuro");
})();
