/* La pantalla de la app de Android TV: los videos y el reproductor con los tres subtitulos, para el control remoto. La manda la PC, asi se
   actualiza con ella. El video lo reproduce la app (window.ZimuTele), debajo de esta pagina; en un navegador comun, un <video>.
   Todo entra por dos funciones: tecla(), lo que toca el usuario, y teleAviso(), lo que cuenta la app.
   Sin ?. ni ??: hay teles con navegadores de 2019. */
(() => {
  "use strict";
  const app = window.ZimuTele || null;
  const BASE = location.pathname.replace(/\/tv\/.*$/, ""); // la app le pone adelante una clave
  const ingles = !/^es/i.test(new URLSearchParams(location.search).get("idioma") || navigator.language || "es"); // ?idioma=es: para probar
  const $ = (id) => document.getElementById(id);

  const TEXTOS = {
    es: {
      buscar: "Buscar un video", colores: "Colores claros u oscuros", actualizar: "Actualizar la app", bajando: "Actualizando {x} %", seguir: "Seguir viendo", todos: "Tus videos",
      vacioTitulo: "Todavía no tenés videos", vacioTexto: "Buscá uno acá, en la PC o desde el celular: en YouTube, Bilibili y más sitios.",
      bajaAhora: "Bajando en tu PC", preparando: "Preparando", error: "No se pudo", noEsta: "Este video todavía se está preparando en tu PC.",
      sinSubs: "Los subtítulos se están preparando. Aparecen solos.", cargando: "Cargando…", esperando: "Esperando a tu PC…",
      noAnda: "La tele no pudo reproducir este video.", nadieHabla: "En este video nadie habla: no lleva subtítulos.",
      copia: "Tu PC lo está adaptando para esta tele: {x} %", sinLugar: "No queda lugar en el disco de tu PC para preparar este video.", traduciendo: "Traduciendo al inglés…", sinRed: "Tu PC no contesta. Fijate que esté prendida.",
      buscarTexto: "Escribí en español qué querés mirar y te traigo videos hablados en chino, de YouTube, Bilibili y otros sitios.", escribir: "Escribir", volver: "Volver", queBuscar: "¿Qué querés mirar?",
      celular: "O desde el celular", conQr: "Apuntale con la cámara. Lo que busques o pegues ahí aparece acá.", sinQr: "También desde el celular: abrí un video, tocá Compartir y elegí Zimu Stream. Aparece acá solo.",
      resultados: "Resultados de «{x}»", buscandoEn: "Buscando en {x}…", buscado: "buscado como {x}", otra: "Buscar otra cosa", otraVez: "Probar de nuevo",
      soloChino: "Videos hablados en chino", cualquiera: "Videos en cualquier idioma", aTodos: "Buscar en cualquier idioma", aChino: "Buscar solo en chino", dePc: "Video de tu PC",
      nadaEnChino: "No encontré videos hablados en chino con esas palabras. Probá con otras, o buscá en cualquier idioma.", nada: "No encontré videos con esas palabras. Probá con otras.", fallo: "No pude buscar en {x}.", falloTodo: "No pude buscar. Fijate que tu PC tenga internet.",
      agregar: "Agregar", yaEsta: "En tus videos", ver: "Ver", vistas: "{x} vistas", mil: " mil", millon: " M", agregado: "Listo. Tu PC lo está preparando y va a aparecer en tus videos.",
      permiso: "La primera vez, la tele te pide permiso. En la lista que se abre, buscá Zimu Stream, activala y volvé con el botón Atrás.", permisoSi: "Abrir la lista", permisoNo: "Ahora no",
      opciones: "Opciones", subtitulos: "Subtítulos", traduccion: "Traducción", tamano: "Tamaño", velocidad: "Velocidad", principio: "Ver desde el principio",
      sigue: "Seguís desde {x}. Para verlo desde el principio, apretá ↓",
      modos: { completo: "Los tres", pinyin: "Chino y pinyin", espanol: "Chino y {x}", hanzi: "Solo chino", nada: "Apagados" },
      modosOtro: { trad: "En {x}", ambos: "Original y {x}", original: "Solo original", nada: "Apagados" }, // los videos que no están en chino
      tamanos: { chico: "Chico", normal: "Normal", grande: "Grande", enorme: "Muy grande" }, lugar: "Posición", lugares: { abajo: "Abajo", alto: "Más arriba" }, es: "Español", en: "Inglés", noDice: "Sin significado en el diccionario",
      ayuda: "<b>OK</b>pausa y palabras<b>←</b>repetir la frase<b>→</b>frase siguiente<b>↓</b>opciones",
      ayudaPausa: "<b>←</b><b>→</b>palabra por palabra<b>OK</b>seguir<b>↓</b>opciones",
      ayudaOtro: "<b>OK</b>pausa<b>←</b>repetir la frase<b>→</b>frase siguiente<b>↓</b>opciones",
      ayudaPausaOtro: "<b>←</b><b>→</b>frase por frase<b>OK</b>seguir<b>↓</b>opciones",
    },
    en: {
      buscar: "Search for a video", colores: "Light or dark colors", actualizar: "Update the app", bajando: "Updating {x}%", seguir: "Continue watching", todos: "Your videos",
      vacioTitulo: "You don't have any videos yet", vacioTexto: "Search for one here, on your PC or from your phone: YouTube, Bilibili and more sites.",
      bajaAhora: "Downloading on your PC", preparando: "Getting ready", error: "It didn't work", noEsta: "Your PC is still getting this video ready.",
      sinSubs: "Subtitles are being prepared. They will show up on their own.", cargando: "Loading…", esperando: "Waiting for your PC…",
      noAnda: "The TV could not play this video.", nadieHabla: "Nobody speaks in this video, so it has no subtitles.",
      copia: "Your PC is adapting it for this TV: {x}%", sinLugar: "There isn't enough disk space on your PC to prepare this video.", traduciendo: "Translating to English…", sinRed: "Your PC is not answering. Make sure it is on.",
      buscarTexto: "Type what you want to watch in English and I'll find videos spoken in Chinese on YouTube, Bilibili and other sites.", escribir: "Type", volver: "Back", queBuscar: "What do you want to watch?",
      celular: "Or from your phone", conQr: "Point your camera at it. Whatever you search for or paste there shows up here.", sinQr: "Also from your phone: open a video, tap Share and pick Zimu Stream. It shows up here on its own.",
      resultados: "Results for “{x}”", buscandoEn: "Searching {x}…", buscado: "searched as {x}", otra: "New search", otraVez: "Try again",
      soloChino: "Videos spoken in Chinese", cualquiera: "Videos in any language", aTodos: "Search in any language", aChino: "Search in Chinese only", dePc: "Video from your PC",
      nadaEnChino: "I couldn't find videos spoken in Chinese with those words. Try different ones, or search in any language.", nada: "I couldn't find videos with those words. Try different ones.", fallo: "I couldn't search {x}.", falloTodo: "I couldn't search. Make sure your PC is online.",
      agregar: "Add", yaEsta: "In your videos", ver: "Watch", vistas: "{x} views", mil: "K", millon: "M", agregado: "Done. Your PC is getting it ready and it will show up in your videos.",
      permiso: "The first time, your TV asks for permission. In the list that opens, find Zimu Stream, turn it on and press the Back button.", permisoSi: "Open the list", permisoNo: "Not now",
      opciones: "Options", subtitulos: "Subtitles", traduccion: "Translation", tamano: "Size", velocidad: "Speed", principio: "Watch from the beginning",
      sigue: "Resuming at {x}. To watch from the beginning, press ↓",
      modos: { completo: "All three", pinyin: "Chinese and pinyin", espanol: "Chinese and {x}", hanzi: "Chinese only", nada: "Off" },
      modosOtro: { trad: "In {x}", ambos: "Original and {x}", original: "Original only", nada: "Off" },
      tamanos: { chico: "Small", normal: "Normal", grande: "Large", enorme: "Extra large" }, lugar: "Position", lugares: { abajo: "Bottom", alto: "Higher" }, es: "Spanish", en: "English", noDice: "No meaning in the dictionary",
      ayuda: "<b>OK</b>pause and words<b>←</b>repeat the line<b>→</b>next line<b>↓</b>options",
      ayudaPausa: "<b>←</b><b>→</b>word by word<b>OK</b>resume<b>↓</b>options",
      ayudaOtro: "<b>OK</b>pause<b>←</b>repeat the line<b>→</b>next line<b>↓</b>options",
      ayudaPausaOtro: "<b>←</b><b>→</b>line by line<b>OK</b>resume<b>↓</b>options",
    },
  };
  const T = TEXTOS[ingles ? "en" : "es"];
  document.documentElement.lang = ingles ? "en" : "es";

  // ---- Cosas chicas
  const leer = (k, si_no) => { try { return JSON.parse(localStorage.getItem("zimu-tele-" + k)) || si_no; } catch (e) { return si_no; } };
  const guardar = (k, v) => { try { localStorage.setItem("zimu-tele-" + k, JSON.stringify(v)); } catch (e) { /* sin lugar: no se guarda */ } };
  const nuevo = (tag, clase, texto) => {
    const e = document.createElement(tag);
    if (clase) e.className = clase;
    if (texto !== undefined) e.textContent = texto;
    return e;
  };
  const llenar = (lugar, ...cosas) => { lugar.textContent = ""; lugar.append(...cosas); };
  const reloj = (ms) => {
    const s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), dos = (n) => String(n).padStart(2, "0");
    return h ? `${h}:${dos(Math.floor(s / 60) % 60)}:${dos(s % 60)}` : `${Math.floor(s / 60)}:${dos(s % 60)}`;
  };
  const entre = (x, min, max) => Math.max(min, Math.min(max, x));

  async function pedir(ruta, cuerpo) {
    const r = await fetch(BASE + ruta, cuerpo ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo) } : { cache: "no-store" });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || T.sinRed);
    return d;
  }

  let avisoTimer = 0;
  function avisar(texto) {
    clearTimeout(avisoTimer);
    $("aviso").textContent = texto;
    $("aviso").hidden = false;
    avisoTimer = setTimeout(() => { $("aviso").hidden = true; }, 5000);
  }

  const ajustes = Object.assign({ modo: "completo", modoOtro: "trad", tamano: "normal", lugar: "abajo", velocidad: 1, idioma: "" }, leer("ajustes", {}));
  const mandarVistos = (vistos) => pedir("/api/web/vistos", { vistos }); // hasta donde vio cada video (vistos.js)
  let general = { videos: [] }, conectada = true, act = {};

  // ---- La biblioteca
  let filas = []; // cada una, una lista de { el, id, hacer }: por donde se mueve el control
  let foco = { fila: 0, col: 0, id: "" }, pintado = "";

  function boton(texto, id, hacer) {
    return { el: nuevo("div", "boton", texto), id, hacer };
  }
  // Los mismos dibujos que en la PC, el celular y la página. tv.css muestra uno: el sol lleva a los colores claros y la luna a los oscuros
  const SOL_Y_LUNA = '<svg class="sol" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg><svg class="luna" viewBox="0 0 24 24"><path d="M20 14.2A8.2 8.2 0 0 1 9.8 4a8.2 8.2 0 1 0 10.2 10.2z"/></svg>';

  /** De dónde salió: "YouTube · 李子柒". */
  const deDonde = (v) => [v.sitio, v.sitio ? v.canal : T.dePc].filter(Boolean).join(" · ");

  function tarjeta(v) {
    const el = nuevo("div", "video"), foto = nuevo("div", "foto");
    if (v.thumb_url) foto.style.backgroundImage = `url("${encodeURI(v.thumb_url.charAt(0) === "/" ? BASE + v.thumb_url : v.thumb_url)}")`;
    if (v.estado !== "listo") foto.append(nuevo("span", "estado", v.estado === "error" ? T.error : (ingles ? T.preparando : v.estado_texto || T.preparando) + (v.progreso ? ` ${v.progreso} %` : "")));
    if (v.duracion) foto.append(nuevo("span", "tiempo", reloj(v.duracion * 1000)));
    if (Vistos.parte(v.id)) {
      const barra = nuevo("div", "visto");
      barra.style.width = `${entre(100 * Vistos.parte(v.id), 2, 100)}%`;
      foto.append(barra);
    }
    el.append(foto, nuevo("div", "nombre", v.titulo || ""), nuevo("div", "canal", deDonde(v)));
    return { el, id: v.id, hacer: () => abrir(v) };
  }

  function pintarBiblioteca() {
    const baja = general.downloader && general.downloader.current;
    // solo se redibuja si cambio algo que se ve
    const huella = JSON.stringify([general.videos.map((v) => [v.id, v.titulo, v.canal, v.estado, v.progreso, v.thumb_url, v.has_video, Vistos.de(v.id)]), act.stage, act.pct, baja && [baja.title, Math.round(baja.progress || 0)]]);
    if (huella === pintado) return;
    pintado = huella;

    const arriba = [];
    if (act.latest && (act.stage === "downloading" || act.stage === "installing") && act.asked) arriba.push(boton(T.bajando.replace("{x}", act.pct || 0), "actualizar", () => {}));
    else if (act.latest && ["available", "downloading", "ready", "failed", "cut"].indexOf(act.stage) >= 0) arriba.push(boton(T.actualizar, "actualizar", () => (act.allowed ? app.actualizar() : cuadroPermiso())));
    const tema = boton("", "tema", () => window.ZimuTema.cambiar());
    tema.el.classList.add("dibujo");
    tema.el.title = T.colores;
    tema.el.innerHTML = SOL_Y_LUNA;
    arriba.push(tema, boton(T.buscar, "buscar", cuadroBuscar)); // buscar va al final: es donde cae el control al subir
    llenar($("botones"), ...arriba.map((b) => b.el));

    const lugar = $("filas");
    llenar(lugar);
    filas = [arriba];
    const poner = (titulo, videos) => {
      if (!videos.length) return;
      lugar.append(nuevo("h2", "", titulo));
      for (let i = 0; i < videos.length; i += 4) {
        const fila = nuevo("div", "fila"), cosas = videos.slice(i, i + 4).map(tarjeta);
        fila.append(...cosas.map((c) => c.el));
        lugar.append(fila);
        filas.push(cosas);
      }
    };
    if (baja) lugar.append(nuevo("h2", "", `${T.bajaAhora}: ${baja.title || baja.url || ""} · ${Math.round(baja.progress || 0)} %`));
    const empezados = Vistos.empezados(general.videos.filter((v) => v.has_video)).slice(0, 4);
    poner(T.seguir, empezados);
    poner(T.todos, general.videos.filter((v) => empezados.indexOf(v) < 0));
    if (!general.videos.length) {
      const vacio = nuevo("div", "vacio");
      vacio.append(nuevo("strong", "", T.vacioTitulo), T.vacioTexto);
      lugar.append(vacio);
    }
    // el foco sigue en lo mismo que antes, aunque se haya corrido de lugar
    let esta = null;
    filas.forEach((f, i) => f.forEach((c, j) => { if (c.id === foco.id) esta = [i, j]; }));
    if (esta) enfocar(esta[0], esta[1]);
    else enfocar(foco.id && foco.fila < filas.length ? foco.fila : Math.min(1, filas.length - 1), foco.col);
  }

  function enfocar(fila, col) {
    fila = entre(fila, 0, filas.length - 1);
    col = entre(col, 0, filas[fila].length - 1);
    const antes = document.querySelector("#biblioteca .foco");
    if (antes) antes.classList.remove("foco");
    const cosa = filas[fila][col];
    cosa.el.classList.add("foco");
    foco = { fila, col, id: cosa.id };
    if (busca && fila) correr(cosa, col);
    const lugar = $("filas"), alto = lugar.parentNode.clientHeight;
    const y = fila < 2 ? 0 : cosa.el.parentNode.offsetTop - alto * 0.18;
    lugar.style.transform = `translateY(${-Math.round(entre(y, 0, Math.max(0, lugar.offsetHeight - alto)))}px)`;
  }

  function teclaBiblioteca(t) {
    if (!filas.length) return;
    if (busca) busca.movio = true;
    if (t === "izquierda" || t === "derecha") enfocar(foco.fila, foco.col + (t === "derecha" ? 1 : -1));
    else if (t === "arriba" || t === "abajo") {
      const otra = foco.fila + (t === "abajo" ? 1 : -1);
      if (otra >= 0 && otra < filas.length) enfocar(otra, otra === 0 ? 9 : corrida(otra) + (foco.fila === 0 ? 0 : foco.col - corrida(foco.fila))); // los botones estan a la derecha
    } else if (t === "ok" || t === "andar") filas[foco.fila][foco.col].hacer();
    else if (t === "atras") {
      if (foco.fila > 1 || (busca && foco.fila && foco.col)) enfocar(1, 0);
      else if (busca) cerrarBusqueda();
      else if (app) app.salir();
    }
  }

  // ---- El buscador: una fila por sitio, que se corre para el costado. Cada sitio aparece apenas contesta (buscador.py)
  const SITIOS = { youtube: "YouTube", bilibili: "Bilibili", cctv: "CCTV", archive: "Internet Archive", odysee: "Odysee", rtve: "RTVE Play", niconico: "Niconico" };
  const SIN_CHINO = ["rtve", "niconico"]; // estos, solo cuando se busca en cualquier idioma
  let busca = null; // { texto, todos, sitios, cabeza, movio }

  function buscar(texto, todos) {
    cerrarCuadro();
    busca = {
      texto, todos, movio: false, cabeza: nuevo("h2"),
      sitios: Object.keys(SITIOS).filter((id) => todos || SIN_CHINO.indexOf(id) < 0).map((id) => ({ id, el: nuevo("div"), tira: nuevo("div", "fila"), cosas: [], pagina: 0, mas: false, buscado: "", va: false, fallo: false })),
    };
    llenar($("filas"), busca.cabeza, ...busca.sitios.map((s) => s.el));
    busca.sitios.forEach(traer);
    pintarBusqueda();
  }
  function cerrarBusqueda() {
    busca = null;
    pintado = "";
    foco = { fila: 0, col: 0, id: "buscar" };
    pintarBiblioteca();
  }

  async function traer(s) {
    const b = busca, pagina = s.pagina + 1;
    s.va = true;
    s.fallo = false;
    let d = null;
    try { d = await pedir(`/api/web/buscar?sitio=${s.id}&q=${encodeURIComponent(b.texto)}&pagina=${pagina}&lang=${ingles ? "en" : "es"}${b.todos ? "&idiomas=todos" : ""}`); } catch (e) { /* la PC no contesto */ }
    s.va = false;
    if (b !== busca) return; // mientras tanto busco otra cosa
    if (d && !d.fallo) {
      const nuevas = d.videos.filter((v) => !s.cosas.some((c) => c.v.url === v.url)).map((v) => hallado(s, v));
      s.pagina = pagina;
      s.mas = d.mas && (pagina === 1 || nuevas.length > 0);
      s.buscado = d.buscado;
      s.cosas = s.cosas.concat(nuevas);
      s.tira.append(...nuevas.map((c) => c.el));
      if (pagina === 1 && nuevas.length) llenar(s.el, nuevo("h2", "", SITIOS[s.id] + (b.todos && d.buscado ? ` · ${T.buscado.replace("{x}", d.buscado)}` : "")), s.tira);
      nuevas.slice(0, 5).forEach((c) => c.verFoto());
    } else if (pagina === 1) s.fallo = true;
    else s.mas = false;
    if (!actual) pintarBusqueda();
  }

  function pintarBusqueda() {
    const b = busca, faltan = b.sitios.filter((s) => s.va && !s.pagina), fallaron = b.sitios.filter((s) => s.fallo), arriba = [];
    const nombres = (l) => l.map((s) => SITIOS[s.id]).join(", "), chino = b.sitios.filter((s) => s.buscado)[0], hay = b.sitios.some((s) => s.cosas.length);
    if (!faltan.length && fallaron.length) {
      arriba.push(boton(T.otraVez, "otraVez", () => {
        b.movio = hay; // si todavia no habia nada, el foco va al primer resultado que llegue
        fallaron.forEach(traer);
        pintarBusqueda();
      }));
    }
    arriba.push(boton(b.todos ? T.aChino : T.aTodos, "idiomas", () => buscar(b.texto, !b.todos)));
    arriba.push(boton(T.otra, "buscar", cuadroBuscar));
    llenar($("botones"), ...arriba.map((x) => x.el));
    llenar(b.cabeza, nuevo("strong", "", T.resultados.replace("{x}", b.texto)), nuevo("span", "", faltan.length ? T.buscandoEn.replace("{x}", nombres(faltan))
      : fallaron.length === b.sitios.length ? T.falloTodo : fallaron.length ? T.fallo.replace("{x}", nombres(fallaron)) : hay ? `${b.todos ? T.cualquiera : T.soloChino}${chino && !b.todos ? ` · ${T.buscado.replace("{x}", chino.buscado)}` : ""}`
        : b.todos ? T.nada : T.nadaEnChino));
    filas = [arriba].concat(b.sitios.filter((s) => s.cosas.length).map((s) => s.cosas));
    let esta = null;
    if (b.movio) filas.forEach((f, i) => f.forEach((c, j) => { if (c.id === foco.id) esta = [i, j]; }));
    if (esta) enfocar(esta[0], esta[1]);
    else enfocar(b.movio ? foco.fila : Math.min(1, filas.length - 1), b.movio ? foco.col : hay || !faltan.length ? 0 : 9); // hasta que toque algo, en el primer resultado
  }

  /** Cuantas tarjetas de esa fila quedaron corridas a la izquierda. */
  const corrida = (fila) => (fila && filas[fila][0].el.parentNode.corrida) || 0;
  function correr(cosa, col) {
    const tira = cosa.el.parentNode, s = busca.sitios.filter((x) => x.tira === tira)[0];
    tira.corrida = entre(tira.corrida || 0, Math.max(0, col - 3), col);
    tira.style.transform = `translateX(${-25 * tira.corrida}%)`;
    s.cosas.slice(tira.corrida, tira.corrida + 9).forEach((c) => c.verFoto());
    if (s.mas && !s.va && col > s.cosas.length - 6) traer(s);
  }

  /** La foto de un video que está en otro sitio. Va como imagen y no de fondo: en un fondo Android dice de qué página sale el pedido, y Bilibili la niega. */
  function ponerFoto(foto, link) {
    const img = nuevo("img");
    img.referrerPolicy = "no-referrer";
    img.onerror = () => img.remove(); // sin foto queda el fondo liso
    img.src = link;
    foto.insertBefore(img, foto.firstChild);
  }

  function hallado(s, v) {
    const el = nuevo("div", "video"), foto = nuevo("div", "foto"), vistas = v.vistas || 0;
    const cuantas = vistas >= 1e6 ? `${(vistas / 1e6).toFixed(1).replace(".", ingles ? "." : ",")}${T.millon}` : vistas >= 1000 ? `${Math.round(vistas / 1000)}${T.mil}` : vistas;
    const c = {
      el, id: `${s.id} ${v.id}`, v, hacer: () => cuadroVideo(c),
      datos: [v.canal, vistas ? T.vistas.replace("{x}", cuantas) : ""].filter(Boolean).join(" · "),
      verFoto() { if (v.foto && !c.pedida) { c.pedida = true; ponerFoto(foto, v.foto); } },
      marcar() { v.esta = true; foto.append(nuevo("span", "estado ya", T.yaEsta)); },
    };
    if (v.duracion) foto.append(nuevo("span", "tiempo", reloj(v.duracion * 1000)));
    if (v.esta) c.marcar();
    el.append(foto, nuevo("div", "nombre", v.titulo), nuevo("div", "canal", c.datos));
    return c;
  }

  /** Si la red se cortó justo mientras cargaba, la pantalla puede quedar sin su diseño: así no se entiende nada. */
  const conDiseno = () => { try { return document.styleSheets[0].cssRules.length > 0; } catch (e) { return false; } };

  let pidiendo = false, version = "";
  async function refrescar() {
    if (pidiendo || (actual && !(actual.abierto && actual.pausa)) || document.hidden) return;
    pidiendo = true;
    try {
      general = await pedir("/api/web/overview");
      if (app && app.avisaUso) app.avisaUso(general.contar_uso);
      const deOtros = Vistos.juntar(general.videos, mandarVistos);
      if (actual) { // en pausa: si mientras tanto lo siguió en otro aparato, va hasta ahí
        const desde = Vistos.desde(actual.v.id);
        if (desde && actual.pausa && deOtros.indexOf(actual.v.id) >= 0) { ir(desde); avisarDesde(desde); }
        return;
      }
      const otra = version && version !== general.version;
      version = general.version; // ya: hasta la 3.0.1 la app no la deja recargarse, y ahí sigue con la pantalla que tiene
      if (otra || !conDiseno()) return location.reload(); // la PC se actualizó: esta pantalla también
      if (!busca) pintarBiblioteca();
      if (app) app.lista();
    } catch (e) { /* sin la PC: la app muestra su propia pantalla de espera */ } finally { pidiendo = false; }
  }

  // ---- Los cuadros
  let cuadro = null;
  function abrirCuadro(titulo, texto, botones, col) {
    const dice = nuevo("div", "dice");
    dice.append(nuevo("h2", "", titulo), nuevo("p", "", texto), ...botones.map((b) => b.el));
    llenar($("cuadro"), dice);
    $("cuadro").hidden = false;
    cuadro = { botones, col };
    botones[col].el.classList.add("foco");
    return dice;
  }
  function cuadroBuscar() {
    pedir("/api/web/buscar?sitio=preparar").catch(() => {}); // escribir con el control lleva un rato: el traductor se va prendiendo
    const dice = abrirCuadro(T.buscar, T.buscarTexto, [boton(T.escribir, "escribir", () => {
      if (app) app.escribir(T.queBuscar);
      else llego(window.prompt(T.queBuscar) || "");
    }), boton(T.volver, "volver", cerrarCuadro)], 0);
    // El codigo abre la app del celular en su buscador. Lo da la pagina publica, asi solo aparece si el link anda; no lleva ninguna clave
    const qr = nuevo("img"), lado = nuevo("div", "celular"), otra = nuevo("p", "chico", T.sinQr);
    lado.append(nuevo("h2", "", T.celular), qr, nuevo("p", "", T.conQr));
    dice.append(otra);
    qr.onload = () => { otra.remove(); dice.parentNode.append(lado); };
    qr.src = "https://zimu.stream/agregar/qr.svg";
  }
  /** Lo que escribio: un link se agrega, y lo demas se busca. */
  function llego(texto) {
    if (/https?:\/\/|^\S+\.[a-z]{2,}\/\S+$/i.test(texto)) agregar(texto);
    else if (texto) buscar(texto);
  }
  /** Un video de los que encontro. */
  function cuadroVideo(c) {
    const v = c.v, ver = () => {
      const mio = general.videos.filter((x) => x.id === v.id)[0];
      if (!mio || !mio.has_video) return avisar((mio && mio.error) || T.noEsta);
      cerrarCuadro();
      abrir(mio);
    };
    const dice = abrirCuadro(v.titulo, [SITIOS[c.id.split(" ")[0]], v.duracion ? reloj(v.duracion * 1000) : "", c.datos].filter(Boolean).join(" · "),
      [v.esta ? boton(T.ver, "ver", ver) : boton(T.agregar, "agregar", () => agregar(v.url, c)), boton(T.volver, "volver", cerrarCuadro)], 0);
    const foto = nuevo("div", "foto");
    if (v.foto) ponerFoto(foto, v.foto);
    dice.insertBefore(foto, dice.firstChild);
  }
  /** La primera vez, Android abre una lista con todas las apps, sin decir qué hay que hacer. */
  function cuadroPermiso() {
    abrirCuadro(T.actualizar, T.permiso, [boton(T.permisoSi, "si", () => { cerrarCuadro(); app.actualizar(); }), boton(T.permisoNo, "no", cerrarCuadro)], 0);
  }
  function cerrarCuadro() {
    cuadro = null;
    $("cuadro").hidden = true;
  }
  function teclaCuadro(t) {
    if (t === "atras") return cerrarCuadro();
    if (t === "ok") return cuadro.botones[cuadro.col].hacer();
    if (t !== "izquierda" && t !== "derecha") return;
    cuadro.botones[cuadro.col].el.classList.remove("foco");
    cuadro.col = entre(cuadro.col + (t === "derecha" ? 1 : -1), 0, cuadro.botones.length - 1);
    cuadro.botones[cuadro.col].el.classList.add("foco");
  }
  async function agregar(texto, hallada) {
    try {
      await pedir("/api/web/add", { url: texto, idioma: ingles ? "en" : "es" });
      if (hallada) hallada.marcar();
      cerrarCuadro();
      avisar(T.agregado);
      refrescar();
    } catch (e) { avisar(e.message); }
  }

  // ---- Los dos reproductores: el de Android y, donde no esta o no puede, el del navegador
  const nativo = {
    abrir: (url, ms, vel) => app.abrir(url, Math.round(ms), vel),
    andar: () => app.andar(), pausar: () => app.pausar(), ir: (ms) => app.ir(Math.round(ms)), velocidad: (x) => app.velocidad(x), cerrar: () => app.cerrar(),
    estado: () => { try { return JSON.parse(app.estado()); } catch (e) { return {}; } },
  };
  const video = $("video");
  const comun = {
    abrir(url, ms, vel) {
      video.hidden = false;
      video.src = BASE + url;
      video.currentTime = ms / 1000;
      video.defaultPlaybackRate = video.playbackRate = vel;
      comun.andar();
    },
    andar: () => { const p = video.play(); if (p) p.catch(() => {}); },
    pausar: () => video.pause(), ir: (ms) => { video.currentTime = ms / 1000; }, velocidad: (x) => { video.playbackRate = x; },
    cerrar: () => { video.removeAttribute("src"); video.load(); video.hidden = true; },
    estado: () => ({ pos: video.currentTime * 1000, dur: (video.duration || 0) * 1000, va: !video.paused, carga: video.seeking || video.readyState < 3 }),
  };
  video.addEventListener("ended", () => teleAviso("video", { que: "fin" }));
  video.addEventListener("error", () => { if (video.getAttribute("src")) teleAviso("video", { que: "error" }); });

  // Lo que la app dice que la tele sabe reproducir. Si a un video le falta algo, la PC le hace una copia (copias.py)
  const TIPOS = {
    h264: "video/avc", hevc: "video/hevc", av1: "video/av01", vp9: "video/x-vnd.on2.vp9", vp8: "video/x-vnd.on2.vp8", mpeg2video: "video/mpeg2", mpeg4: "video/mp4v-es",
    aac: "audio/mp4a-latm", mp3: "audio/mpeg", ac3: "audio/ac3", eac3: "audio/eac3", flac: "audio/flac", opus: "audio/opus", vorbis: "audio/vorbis",
  };
  const EN_MP4 = ["h264", "hevc", "av1", "vp9"];
  const sabe = (() => { try { return JSON.parse(app.codecs()); } catch (e) { return null; } })();
  function copiaNecesaria(f) {
    if (!sabe || !f || !f.imagen) return 0;
    if (sabe.indexOf(TIPOS[f.imagen]) < 0) return 2;
    return !f.sonido || f.sonido.indexOf("pcm_") === 0 || sabe.indexOf(TIPOS[f.sonido]) >= 0 ? 0 : EN_MP4.indexOf(f.imagen) >= 0 ? 1 : 2;
  }

  // ---- Ver un video
  const MODOS = { completo: [1, 1, 1], pinyin: [1, 1, 0], espanol: [1, 0, 1], hanzi: [1, 0, 0], nada: [0, 0, 0] };
  let actual = null; // el video abierto

  function abrir(v) {
    if (!v.has_video) return avisar(v.error || T.noEsta);
    actual = {
      v, motor: app ? nativo : comun, lineas: [], linea: -1, pos: Vistos.desde(v.id), dur: (v.duracion || 0) * 1000,
      pausa: false, salto: null, barraHasta: 0, ayudaHasta: 0, cargaDesde: 0, cortado: false, palabras: null,
      url: "", cual: 0, abierto: false, espera: "", otro: v.chino === false,
    };
    $("biblioteca").hidden = true;
    $("reproductor").hidden = false;
    $("titulo").textContent = v.titulo || "";
    $("origen").textContent = deDonde(v);
    const veces = leer("ayuda", 0);
    if (veces < 3) { // las primeras veces cuenta para que sirve cada tecla
      guardar("ayuda", veces + 1);
      actual.ayudaHasta = Date.now() + 12000;
    }
    mostrarBarra(5000);
    pintarLinea();
    traerLineas();
  }

  /** El original o, si la tele no lo entiende, una copia que prepara la PC. desde: cual, por lo menos. */
  async function verVideo(desde) {
    const a = actual, v = a.v, falta = Math.max(desde, copiaNecesaria(v.formato));
    a.cual = falta && ((v.copias || []).filter((n) => n >= falta)[0] || falta);
    let url = v.video_url;
    try {
      if (a.cual) {
        const ruta = `/api/web/video/${encodeURIComponent(v.id)}/copia/${a.cual}`;
        for (let c = await pedir(ruta, {}); !c.lista; c = await pedir(ruta)) {
          if (a !== actual) return;
          if (c.error) { cerrarVideo(); return avisar(c.error === "lugar" ? T.sinLugar : T.noAnda); }
          a.espera = T.copia.replace("{x}", c.progreso);
          await new Promise((listo) => setTimeout(listo, 1500));
        }
        url = `/youtube/copia/${v.id}.${a.cual}.mp4`;
      }
    } catch (e) {
      setTimeout(() => { if (a === actual) verVideo(desde); }, 4000);
      return;
    }
    if (a !== actual) return;
    a.espera = "";
    ponerVideo(url, app ? nativo : comun);
  }
  function ponerVideo(url, motor) {
    actual.url = url;
    actual.motor = motor;
    motor.abrir(url, actual.pos, ajustes.velocidad);
    actual.abierto = true;
  }

  async function traerLineas() {
    const a = actual, idioma = ajustes.idioma || general.idioma_traduccion || "es", ruta = `/api/web/video/${encodeURIComponent(a.v.id)}`;
    let tarda = 0;
    try {
      let d = await pedir(ruta); // contesta enseguida; la traducción al inglés puede tardar
      if (a !== actual) return;
      a.v = d.video;
      a.otro = d.video.chino === false;
      if (!a.empezo) {
        a.empezo = true;
        Vistos.juntar([d.video], mandarVistos); // recién lo pudo estar viendo en otro aparato
        a.pos = Vistos.desde(a.v.id);
        if (a.pos) avisarDesde(a.pos);
        verVideo(0);
      }
      if (idioma === "en" && !d.has_en && d.cues.length) {
        tarda = setTimeout(() => { if (a === actual) avisar(T.traduciendo); }, 900);
        d = await pedir(ruta + "?lang=en");
        if (a !== actual) return;
      }
      a.idioma = idioma;
      a.lineas = d.cues || [];
      a.linea = -2;
      if (!a.lineas.length) {
        if (!a.dijo) avisar(d.ready ? T.nadieHabla : T.sinSubs);
        a.dijo = true;
      }
      if (!d.ready || d.video.parcial) setTimeout(() => { if (a === actual) traerLineas(); }, 10000); // se estan escribiendo
    } catch (e) {
      setTimeout(() => { if (a === actual) traerLineas(); }, 4000);
    } finally { clearTimeout(tarda); }
  }

  const avisarDesde = (ms) => avisar(T.sigue.replace("{x}", reloj(ms)));

  /** La linea que se esta diciendo en ese momento, o -1. */
  function lineaEn(ms, laAnterior) {
    const l = actual.lineas;
    let a = 0, b = l.length;
    while (a < b) { const m = (a + b) >> 1; if (l[m].a <= ms) a = m + 1; else b = m; }
    return a && (laAnterior || ms < l[a - 1].b) ? a - 1 : -1;
  }

  function pintarLinea() {
    const l = actual.linea >= 0 ? actual.lineas[actual.linea] : null;
    const [zh, py, tr] = actual.pausa && !opciones ? MODOS.completo : MODOS[ajustes.modo]; // en pausa se ve todo, para estudiar la frase
    const traducida = l ? l[actual.idioma || "es"] || l.es || l.en || "" : "";
    if (actual.otro) { // no está en chino: un renglón, o dos si eligió ver también lo que se dice
      const modo = l ? ajustes.modoOtro : "nada", dos = modo === "ambos" && l.zh && traducida && l.zh !== traducida;
      $("zh").textContent = modo === "nada" ? "" : dos || modo === "original" ? l.zh || traducida : traducida || l.zh;
      $("py").textContent = "";
      $("tr").textContent = dos ? traducida : "";
      return;
    }
    $("zh").textContent = l && zh ? l.zh : "";
    $("py").innerHTML = l && py ? l.pyc_html || "" : ""; // lo arma la PC, con todo escapado
    $("tr").textContent = tr ? traducida : "";
  }

  function mostrarBarra(ms) { actual.barraHasta = Math.max(actual.barraHasta, Date.now() + ms); }

  function latir() {
    const a = actual;
    if (!a) return;
    const ahora = Date.now(), e = a.abierto ? a.motor.estado() : {};
    if (e.dur) a.dur = e.dur;
    if (a.salto !== null) {
      if (!a.saltoEn || ahora < a.saltoEn) a.pos = a.salto; // todavia esta eligiendo a donde ir
      else {
        a.motor.ir(a.salto);
        a.pos = a.salto;
        a.salto = null;
        a.quieto = ahora + 250; // lo que el reproductor cuenta justo despues es de antes del salto
        if (a.pausa) elegirLinea(lineaEn(a.pos, true), 0);
      }
    } else if (e.pos !== undefined && !(ahora < a.quieto)) a.pos = e.pos;

    // lo paró la tele (el asistente, otra app con sonido): acá también queda en pausa
    a.quietoDesde = !a.pausa && !a.cortado && e.dur && e.va === false && !e.carga ? a.quietoDesde || ahora : 0;
    if (a.quietoDesde && ahora - a.quietoDesde > 900) pausar();

    if (!a.pausa && !a.cortado) {
      const l = lineaEn(a.pos);
      if (l !== a.linea) { a.linea = l; pintarLinea(); }
    }
    const barra = !opciones && (a.pausa || ahora < a.barraHasta), ayuda = !opciones && (a.pausa || ahora < a.ayudaHasta);
    const clases = `${ajustes.tamano} ${ajustes.lugar}${opciones ? " con-opciones" : ""}${barra || ayuda ? " con-barra" : ""}${ayuda ? " con-teclas" : ""}${general.colores_tono === false ? " sin-colores" : ""}${a.otro ? " otro-idioma" : ""}`;
    if (clases !== a.clases) { a.clases = clases; $("reproductor").className = clases; }
    const teclas = T[(a.pausa ? "ayudaPausa" : "ayuda") + (a.otro ? "Otro" : "")];
    if (ayuda && a.ayuda !== teclas) { a.ayuda = teclas; $("teclas").innerHTML = teclas; }
    if (barra || ayuda) {
      $("va").textContent = reloj(a.pos);
      $("total").textContent = reloj(a.dur);
      $("lleno").style.width = `${a.dur ? entre(100 * a.pos / a.dur, 0, 100) : 0}%`;
    }
    a.cargaDesde = e.carga && !a.pausa ? a.cargaDesde || ahora : 0;
    const espera = a.cortado || !conectada ? T.esperando : T.cargando;
    $("centro").textContent = a.cortado || (a.cargaDesde && ahora - a.cargaDesde > 900) ? espera : a.espera;
    if (a.abierto && !a.cortado) anotarVisto();
  }

  const anotarVisto = (como) => Vistos.anotar(actual.v.id, actual.pos, actual.dur, Object.assign({ enviar: mandarVistos }, como));

  function cerrarVideo() {
    if (!actual) return;
    if (actual.abierto) anotarVisto({ ya: true });
    actual.motor.cerrar();
    actual = null;
    opciones = null;
    $("opciones").hidden = $("palabra").hidden = $("reproductor").hidden = true;
    $("biblioteca").hidden = false;
    pintado = "";
    if (busca) pintarBusqueda();
    else pintarBiblioteca();
    refrescar();
  }

  function ir(ms) {
    actual.salto = entre(ms, 0, actual.dur ? actual.dur - 500 : ms);
    actual.saltoEn = 1; // ya
    latir();
  }

  /** Mantener apretado: cada vez mas rapido. El video salta recien cuando suelta. */
  function arrastrar(hacia, n, paso) {
    const a = actual, ahora = Date.now();
    if (n && ahora - (a.ultimo || 0) < 90) return;
    a.ultimo = ahora;
    a.salto = entre((a.salto === null ? a.pos : a.salto) + hacia * (paso || (n < 12 ? 3000 : n < 40 ? 10000 : 30000)), 0, a.dur ? a.dur - 1000 : 1e9);
    a.saltoEn = ahora + 350;
    mostrarBarra(2500);
  }

  function pausar() {
    actual.pausa = true;
    anotarVisto({ ya: true });
    actual.motor.pausar();
    elegirLinea(lineaEn(actual.pos, true), 0);
  }
  function seguir() {
    actual.pausa = false;
    actual.palabras = null;
    actual.linea = -2;
    actual.barraHasta = 0;
    $("palabra").hidden = true;
    actual.motor.andar();
    latir();
  }

  // ---- En pausa: la frase palabra por palabra
  const buscadas = new Map();
  async function elegirLinea(k, palabra) {
    const a = actual;
    a.linea = k;
    a.palabras = null;
    $("palabra").hidden = true;
    pintarLinea();
    if (k < 0 || a.otro) return;
    const zh = a.lineas[k].zh;
    try {
      if (!buscadas.has(zh)) buscadas.set(zh, (await pedir(`/api/web/lookup?text=${encodeURIComponent(zh)}`)).tokens || []);
    } catch (e) { return; }
    if (a !== actual || !a.pausa || a.linea !== k) return;
    const partes = buscadas.get(zh);
    llenar($("zh"), ...partes.map((p) => nuevo("span", p.is_han ? "p" : "", p.hanzi)));
    a.palabras = partes.map((p, i) => i).filter((i) => partes[i].is_han);
    if (a.palabras.length) elegirPalabra(palabra < 0 ? a.palabras.length - 1 : 0);
  }
  function elegirPalabra(n) {
    const a = actual;
    a.palabra = n;
    const i = a.palabras[n], p = buscadas.get(a.lineas[a.linea].zh)[i], cuadro = $("palabra");
    Array.from($("zh").children).forEach((s, j) => s.classList.toggle("foco", j === i));
    cuadro.querySelector(".hanzi").textContent = p.hanzi;
    cuadro.querySelector(".py").innerHTML = (p.pinyin_html || "") + (p.nivel ? `<small>HSK ${Number(p.nivel)}</small>` : "");
    cuadro.querySelector(".que").textContent = (a.idioma === "en" ? p.significado_en : p.significado_es || p.significado_en) || T.noDice;
    cuadro.hidden = false;
  }
  function moverPalabra(hacia) {
    const a = actual;
    if (a.palabras && a.palabras[a.palabra + hacia] !== undefined) return elegirPalabra(a.palabra + hacia);
    const k = a.linea + hacia; // se acabo la frase: pasa a la de al lado, sin dejar la pausa
    if (k < 0 || k >= a.lineas.length) return;
    a.motor.ir(a.lineas[k].a);
    a.pos = a.lineas[k].a;
    a.quieto = Date.now() + 250;
    elegirLinea(k, hacia);
  }

  // ---- Las opciones
  let opciones = null;
  const VELOCIDADES = [0.5, 0.75, 0.9, 1, 1.25];
  function listaOpciones() {
    const idioma = actual.idioma || ajustes.idioma || general.idioma_traduccion || "es", nombre = ingles ? T[idioma] : T[idioma].toLowerCase();
    const cambia = (clave, valores, texto) => ({
      valor: texto(ajustes[clave]),
      mover: (hacia) => { const i = valores.indexOf(ajustes[clave]) + hacia; ajustes[clave] = valores[(i + valores.length) % valores.length]; },
    });
    const modos = actual.otro ? ["modoOtro", T.modosOtro] : ["modo", T.modos];
    return [
      Object.assign({ nombre: T.subtitulos }, cambia(modos[0], Object.keys(modos[1]), (m) => modos[1][m].replace("{x}", nombre))),
      { nombre: T.traduccion, valor: T[idioma], mover: () => {
        ajustes.idioma = idioma === "es" ? "en" : "es";
        actual.idioma = ajustes.idioma;
        traerLineas();
      } },
      Object.assign({ nombre: T.tamano }, cambia("tamano", Object.keys(T.tamanos), (x) => T.tamanos[x])),
      Object.assign({ nombre: T.lugar }, cambia("lugar", Object.keys(T.lugares), (x) => T.lugares[x])),
      Object.assign({ nombre: T.velocidad }, cambia("velocidad", VELOCIDADES, (x) => `${ingles ? x : String(x).replace(".", ",")}×`)),
      { nombre: T.principio, hacer: () => { Vistos.deNuevo(actual.v.id, mandarVistos); cerrarOpciones(); ir(0); if (actual.pausa) seguir(); } },
    ];
  }
  function abrirOpciones() {
    opciones = { n: 0 };
    pintarOpciones();
    $("opciones").hidden = false;
    $("aviso").hidden = true; // taparía el título
    $("palabra").hidden = true;
    pintarLinea(); // se ve cómo va quedando lo que elige, también en pausa
  }
  function pintarOpciones() {
    opciones.lista = listaOpciones();
    llenar($("opciones"), nuevo("h2", "", T.opciones), ...opciones.lista.map((o, i) => {
      const el = nuevo("div", "opcion" + (i === opciones.n ? " foco" : ""));
      el.append(nuevo("span", "", o.nombre));
      if (o.valor) el.append(nuevo("span", "valor", o.valor));
      return el;
    }));
  }
  function cerrarOpciones() {
    opciones = null;
    $("opciones").hidden = true;
    if (actual.pausa) elegirLinea(actual.linea, 0);
  }
  function teclaOpciones(t) {
    const o = opciones.lista[opciones.n];
    if (t === "atras" || t === "opciones") return cerrarOpciones();
    if (t === "arriba" || t === "abajo") opciones.n = entre(opciones.n + (t === "abajo" ? 1 : -1), 0, opciones.lista.length - 1);
    else if (o.hacer) { if (t === "ok") o.hacer(); return; }
    else if (t === "ok" || t === "derecha" || t === "izquierda") {
      o.mover(t === "izquierda" ? -1 : 1);
      guardar("ajustes", ajustes);
      actual.motor.velocidad(ajustes.velocidad);
      pintarLinea();
    }
    pintarOpciones();
  }

  function teclaVideo(t, n) {
    const a = actual, l = a.lineas, hacia = t === "izquierda" ? -1 : 1;
    if (t === "atras") cerrarVideo();
    else if (t === "abajo" || t === "opciones") abrirOpciones();
    else if (t === "arriba") mostrarBarra(4000);
    else if (t === "adelantar" || t === "retroceder") arrastrar(t === "adelantar" ? 1 : -1, n, 10000);
    else if (t === "ok" || t === "pausa") { if (a.pausa) seguir(); else pausar(); }
    else if (t === "andar") { if (a.pausa) seguir(); }
    else if (t === "parar") { if (!a.pausa) pausar(); }
    else if (t === "izquierda" || t === "derecha") {
      if (n) arrastrar(hacia, n);
      else if (a.pausa) moverPalabra(hacia);
      else otraLinea(hacia);
    } else if (t === "anterior" || t === "siguiente") {
      if (a.pausa) seguir();
      otraLinea(t === "anterior" ? -1 : 1);
    }
  }
  /** Para atras repite la frase; si recien empieza, va a la anterior. Para adelante, la que sigue. */
  function otraLinea(hacia) {
    const l = actual.lineas, pos = actual.salto === null ? actual.pos : actual.salto;
    if (!l.length) return arrastrar(hacia, 0, 10000);
    let k = lineaEn(pos, true);
    if (hacia > 0) k += 1;
    else if (k > 0 && pos - l[k].a < 1200) k -= 1;
    if (l[k]) ir(l[k].a);
    else if (k < 0) ir(0);
  }

  // ---- Lo que llega de afuera
  window.tecla = (t, n) => {
    if (n && ["ok", "atras", "opciones", "pausa"].indexOf(t) >= 0) return; // dejar apretado sirve solo para moverse
    if (cuadro) teclaCuadro(t);
    else if (actual && opciones) teclaOpciones(t);
    else if (actual) teclaVideo(t, n || 0);
    else teclaBiblioteca(t);
  };

  window.teleAviso = (que, d) => {
    if (que === "red") {
      conectada = d.conectada;
      if (conectada && actual && actual.cortado) { // volvio la PC: sigue por donde iba
        actual.cortado = false;
        if (actual.url) ponerVideo(actual.url, actual.motor);
        if (!actual.lineas.length) traerLineas();
      }
    } else if (que === "video" && actual) {
      if (d.que === "fin") { anotarVisto({ fin: true }); actual.pos = actual.dur; cerrarVideo(); }
      if (d.que === "error") {
        const a = actual;
        if (!conectada) a.cortado = true;
        else {
          a.motor.cerrar();
          a.abierto = false;
          if (a.motor === nativo && !a.cual) ponerVideo(a.url, comun); // lo que el reproductor de la tele no conoce, a veces el navegador si
          else if (a.cual < 2) verVideo(a.cual || EN_MP4.indexOf((a.v.formato || {}).imagen) < 0 ? 2 : 1); // y si no, una copia
          else { cerrarVideo(); avisar(T.noAnda); }
        }
      }
    } else if (que === "texto") llego(d.texto);
    else if (que === "actualizacion") { act = d; if (!actual && !busca && version) pintarBiblioteca(); } // antes de tener los videos no: el foco quedaría en el botón
    else if (que === "sale") cerrarVideo();
  };

  const TECLADO = {
    ArrowUp: "arriba", ArrowDown: "abajo", ArrowLeft: "izquierda", ArrowRight: "derecha", Enter: "ok", Escape: "atras", Backspace: "atras", " ": "pausa",
    MediaPlayPause: "pausa", MediaPlay: "andar", MediaPause: "parar", MediaRewind: "retroceder", MediaFastForward: "adelantar",
    MediaTrackPrevious: "anterior", MediaTrackNext: "siguiente", ContextMenu: "opciones",
  };
  let apretada = "", veces = 0;
  document.addEventListener("keydown", (e) => { // en la PC, con el teclado; en la tele las teclas las pasa la app
    const t = TECLADO[e.key];
    if (!t) return;
    e.preventDefault();
    veces = e.repeat && apretada === t ? veces + 1 : 0;
    apretada = t;
    window.tecla(t, veces);
  });

  if (app) { try { act = JSON.parse(app.actualizacion()); } catch (e) { act = {}; } }
  setInterval(latir, 70);
  setInterval(refrescar, 4000);
  refrescar();
})();
