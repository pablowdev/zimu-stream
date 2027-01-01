/* La configuración, adentro de la app. Lo que depende de la PC (el celular, la carpeta, si arranca con Windows) lo hace el programa
   (panel_control.py): la página se lo pide con `pedir` y él contesta cómo quedó todo llamando a zimuPC. En el navegador o en el celular
   no hay programa que conteste, y esas partes no se muestran (clase solo-pc). */
(() => {
  "use strict";

  const TEXTOS = {
    es: {
      settings: "Configuración",
      backBtn: "← Volver",
      navPhone: "Celular",
      navTv: "Tele",
      navSubs: "Subtítulos",
      navVideos: "Videos",
      navPc: "Esta PC",
      openBtn: "Abrir",
      changeBtn: "Cambiar",
      saveBtn: "Guardar",

      phoneTitle: "Conectá tu celular",
      phoneStep1: "En el celular, abrí",
      phoneStep1b: "e instalá la app para Android.",
      phoneStep2: "Abrila y tocá «Escanear código QR de tu PC».",
      phoneNote: "Se escanea una sola vez y anda desde cualquier lado, con Wi-Fi o con datos. La PC tiene que estar prendida.",
      phoneStates: {
        listo: "✓ Listo para escanear.",
        temporal: "✓ Listo. Este código sirve hasta que se reinicie la PC.",
        preparando: "Preparando el código...",
        reintentando: "Todavía no pude preparar el código. Vuelvo a probar solo.",
        pausado: "La conexión está pausada: el celular no puede entrar.",
        falta: "Falta una parte del programa. Volvé a pasar el instalador de zimu.stream y se arregla solo.",
      },
      phoneCopy: "Copiar enlace",
      phoneCopied: "Enlace copiado",
      phonePause: "Pausar conexión",
      phoneResume: "Activar conexión",
      phoneRenew: "Cambiar el código",
      phoneRenewAsk: "Los celulares que ya conectaste quedan afuera hasta que escaneen el código nuevo. Tus videos no se tocan. ¿Lo cambio?",
      phoneRenewYes: "Cambiarlo",

      teleTitle: "Zimu Stream en tu Android TV",
      teleHowPre: "En la tele, bajá la app «Downloader» de Google Play, abrila y escribí",
      teleHowPost: "Después abrí Zimu Stream en la tele y conectala acá.",
      teleHelp: "¿No aparece tu tele?",
      teleHelpText: "La tele y la PC tienen que estar en la misma red. Si igual no aparece, copiá la dirección que muestra la tele:",
      teleSearch: "Buscar",
      teleSame: "¿La tele muestra este número?",
      teleConnect: "Conectar",
      teleConnected: "Listo, la tele quedó conectada.",
      teleOn: "Conectada",
      teleOff: "Apagada, o con Zimu Stream cerrado",
      teleSearching: "Buscando… Si la tele muestra una dirección, fijate que sea la misma.",

      stremioTitle: "Zimu Stream también en Stremio",
      stremioHow: "Tus películas y series chinas, con chino, pinyin y español a la vez. Y las demás, con un subtítulo en tu idioma a tiempo con el video. Abrí Stremio con tu cuenta (la misma de tu tele) y tocá el botón. Es un solo addon y se instala una sola vez.",
      stremioQrNote: "O escaneá el código con el celular donde tenés Stremio abierto.",
      tvPillTime: "⏱️ A tiempo con el video",
      tvPillLangs: "🌍 42 idiomas",
      tvPillAi: "✨ Traducidos con IA si no hay",
      tvPillZh: "字 Chino con pinyin",
      tvPillRow: "🎬 Tu fila «Zimu Stream»",
      tvPrimaryBtn: "📺 Instalar Zimu Stream en Stremio",
      tvHadIt: "¿Ya lo tenías? Tocá el mismo botón y después «Actualizar».",
      tvFirstTitle: "Para que se prenda solo",
      tvFirstHow: "En los ajustes de Stremio de tu tele, poné tu idioma en «Idioma de subtítulos predeterminado».",
      tvOrderNote: "En la tele, abrí Subtítulos y elegí tu idioma: el de arriba es Zimu Stream. Los de chino están juntos en «Chino (Zimu)», siempre en este orden: los 3 juntos, chino y pinyin, chino y {x}, y solo chino. En tus videos se pone solo el de los 3 juntos.",
      tvOrderEs: "español",
      tvOrderEn: "inglés",
      tvAddrTemp: "Ojo: esta dirección cambia cada vez que se reinicia Zimu Stream en tu PC. Si la tele deja de encontrar el addon, volvé a instalarlo desde acá.",
      tvAddrLocal: "Este enlace sirve solo para Stremio en esta PC. Para la tele, abrí esta pantalla en el programa Zimu Stream de tu PC, con la conexión del celular activada.",
      onTimeTitle: "Cómo queda a tiempo",
      onTimeHow: "Cuando elegís Zimu Stream, tu PC busca el subtítulo que va con tu versión del video, lo acomoda si está corrido y lo traduce si no hay en tu idioma. Si le falta un rato, un cartel te avisa y mientras tanto ves el mejor que haya.",
      rdConnect: "Conectar RealDebrid",
      rdDisconnect: "Desconectar RealDebrid",
      rdCancel: "Cancelar",
      rdOff: "Opcional: si usás RealDebrid y lo conectás, tu PC puede escuchar la película. Así crea el subtítulo cuando no hay ninguno y acomoda los más difíciles.",
      rdWaiting: "Entrá con tu cuenta de RealDebrid y aceptá:",
      rdOpen: "Abrir RealDebrid (código {x})",
      rdOn: "✓ RealDebrid conectado.",
      rdExpired: "El código venció. Probá de nuevo.",
      rdCut: "RealDebrid se desconectó. Volvé a conectarlo.",

      tvLangLabel: "Traducción en la tele y en Anki",
      tvLangSaved: "Listo. En la tele, salí del video y volvé a entrar.",
      iaLabel: "Traducir con inteligencia artificial",
      tonesTitle: "Los colores del pinyin",
      tonesHelp: "Cada color es un tono del mandarín.",
      tone1: "1º", tone2: "2º", tone3: "3º", tone4: "4º", tone5: "neutro",

      folderTitle: "Tu carpeta de videos",
      folderHelp: "Todo video que guardes ahí aparece solo en tu biblioteca.",
      playlistTitle: "Una playlist de YouTube que se baja sola",
      playlistHelp: "Lo que le agregues desde YouTube aparece acá con sus subtítulos.",
      playlistPlaceholder: "Link de tu playlist pública u oculta",
      playlistSaved: "Playlist guardada",
      hdTitle: "Descargas en alta calidad",
      hdStates: { propio: "Los videos de YouTube se bajan en hasta 4K.", otro: "Prendido desde otro programa.", apagado: "Apagado: los de YouTube se bajan en calidad normal." },
      browserTitle: "Navegador para YouTube",
      browserNames: { "Ninguna (por defecto)": "Ninguno" },

      awakeTitle: "Mantener la PC despierta",
      awakeHelp: "Para que el celular y la tele no se queden sin videos. La pantalla se puede apagar igual.",
      startTitle: "Abrir Zimu Stream al prender la PC",
      startHelp: "Queda en segundo plano, con su ícono al lado del reloj.",
      startHelpLinux: "Queda en segundo plano, para el celular y la tele.",
      useTitle: "Ayudar a contar cuánta gente la usa",
      useHelp: "Una vez por día avisa que la usaste, sin decir quién sos ni qué mirás. Si lo apagás, tampoco avisan el celular y la tele.",
      useHelpOff: "Esta PC, su celular y su tele no se cuentan.",
      quitTitle: "Cerrar Zimu Stream del todo",
      quitHelp: "El celular y la tele no ven tus videos hasta que lo vuelvas a abrir.",
      quitBtn: "Cerrar",
      quitDone: "Zimu Stream se cerró. Ya podés cerrar esta ventana.",
      version: "Versión {x}",
      versionAuto: "Se actualiza sola.",
      versionNew: "Está lista la {x}. Se instala sola cuando no la estés usando.",
      versionNow: "Actualizando a la {x}: Zimu Stream se cierra y vuelve solo...",
      updateBtn: "Actualizar ahora",
      siteLink: "Página de Zimu Stream",
      browserLink: "Abrir en el navegador",
    },
    en: {
      settings: "Settings",
      backBtn: "← Back",
      navPhone: "Phone",
      navTv: "TV",
      navSubs: "Subtitles",
      navVideos: "Videos",
      navPc: "This PC",
      openBtn: "Open",
      changeBtn: "Change",
      saveBtn: "Save",

      phoneTitle: "Connect your phone",
      phoneStep1: "On your phone, open",
      phoneStep1b: "and install the Android app.",
      phoneStep2: "Open it and tap “Scan the QR code on your PC”.",
      phoneNote: "You scan it only once, and it works from anywhere, on Wi-Fi or mobile data. The PC has to be on.",
      phoneStates: {
        listo: "✓ Ready to scan.",
        temporal: "✓ Ready. This code works until the PC restarts.",
        preparando: "Preparing the code...",
        reintentando: "I couldn't prepare the code yet. I'll keep trying.",
        pausado: "The connection is paused: your phone can't get in.",
        falta: "A part of the program is missing. Run the installer from zimu.stream again and it fixes itself.",
      },
      phoneCopy: "Copy link",
      phoneCopied: "Link copied",
      phonePause: "Pause connection",
      phoneResume: "Turn on connection",
      phoneRenew: "Change the code",
      phoneRenewAsk: "Phones you already connected will be left out until they scan the new code. Your videos are not touched. Change it?",
      phoneRenewYes: "Change it",

      teleTitle: "Zimu Stream on your Android TV",
      teleHowPre: "On the TV, get the “Downloader” app from Google Play, open it and type",
      teleHowPost: "Then open Zimu Stream on the TV and connect it here.",
      teleHelp: "Can't see your TV?",
      teleHelpText: "The TV and the PC have to be on the same network. If it still doesn't show up, copy the address shown on the TV:",
      teleSearch: "Search",
      teleSame: "Does the TV show this number?",
      teleConnect: "Connect",
      teleConnected: "Done, the TV is connected.",
      teleOn: "Connected",
      teleOff: "Off, or Zimu Stream is closed on it",
      teleSearching: "Searching… If the TV shows an address, check that it is the same one.",

      stremioTitle: "Zimu Stream in Stremio too",
      stremioHow: "Your Chinese movies and shows, with Chinese, pinyin and English at once. And all the others, with a subtitle in your language, in sync with the video. Open Stremio with your account (the same one as your TV) and click the button. It's a single addon and you install it just once.",
      stremioQrNote: "Or scan the code with the phone where Stremio is open.",
      tvPillTime: "⏱️ In sync with the video",
      tvPillLangs: "🌍 42 languages",
      tvPillAi: "✨ Translated with AI if there are none",
      tvPillZh: "字 Chinese with pinyin",
      tvPillRow: "🎬 Your “Zimu Stream” row",
      tvPrimaryBtn: "📺 Install Zimu Stream in Stremio",
      tvHadIt: "Already have it? Click the same button and then “Upgrade”.",
      tvFirstTitle: "To have it turn on by itself",
      tvFirstHow: "In Stremio's settings on your TV, set “Default Subtitles Language” to yours.",
      tvOrderNote: "On your TV, open Subtitles and pick your language: the top one is Zimu Stream. The Chinese ones are together in “Chinese (Zimu)”, always in this order: all three lines, Chinese and pinyin, Chinese and {x}, and Chinese only. In your own videos, the one with all three turns on by itself.",
      tvOrderEs: "Spanish",
      tvOrderEn: "English",
      tvAddrTemp: "Heads up: this address changes every time Zimu Stream restarts on your PC. If your TV stops finding the addon, install it again from here.",
      tvAddrLocal: "This link only works for Stremio on this PC. For your TV, open this screen in the Zimu Stream program on your PC, with the phone connection turned on.",
      onTimeTitle: "How it gets in sync",
      onTimeHow: "When you pick Zimu Stream, your PC finds the subtitle that matches your version of the video, fixes it if it's out of sync and translates it if there are none in your language. If it needs a moment, a notice tells you, and you see the best one available meanwhile.",
      rdConnect: "Connect RealDebrid",
      rdDisconnect: "Disconnect RealDebrid",
      rdCancel: "Cancel",
      rdOff: "Optional: if you use RealDebrid and connect it, your PC can listen to the movie. That way it creates a subtitle when there are none and fixes the harder ones.",
      rdWaiting: "Sign in to your RealDebrid account and approve:",
      rdOpen: "Open RealDebrid (code {x})",
      rdOn: "✓ RealDebrid connected.",
      rdExpired: "The code expired. Try again.",
      rdCut: "RealDebrid got disconnected. Connect it again.",

      tvLangLabel: "Translation on TV and in Anki",
      tvLangSaved: "Done. On your TV, leave the video and open it again.",
      iaLabel: "Translate with AI",
      tonesTitle: "Pinyin colors",
      tonesHelp: "Each color is a Mandarin tone.",
      tone1: "1st", tone2: "2nd", tone3: "3rd", tone4: "4th", tone5: "neutral",

      folderTitle: "Your video folder",
      folderHelp: "Any video you save there shows up in your library by itself.",
      playlistTitle: "A YouTube playlist that downloads itself",
      playlistHelp: "Whatever you add to it on YouTube shows up here with its subtitles.",
      playlistPlaceholder: "Link to your public or unlisted playlist",
      playlistSaved: "Playlist saved",
      hdTitle: "High quality downloads",
      hdStates: { propio: "YouTube videos download in up to 4K.", otro: "Turned on by another program.", apagado: "Off: YouTube videos download in normal quality." },
      browserTitle: "Browser for YouTube",
      browserNames: {
        "Firefox (sesión del navegador)": "Firefox (your browser session)",
        "Chrome (sesión del navegador)": "Chrome (your browser session)",
        "Edge (sesión del navegador)": "Edge (your browser session)",
        "Brave (sesión del navegador)": "Brave (your browser session)",
        "Ninguna (por defecto)": "None",
      },

      awakeTitle: "Keep the PC awake",
      awakeHelp: "So your phone and TV don't run out of videos. The screen can still turn off.",
      startTitle: "Open Zimu Stream when the PC starts",
      startHelp: "It stays in the background, with its icon next to the clock.",
      startHelpLinux: "It stays in the background, for your phone and TV.",
      useTitle: "Help count how many people use it",
      useHelp: "Once a day it reports that you used it, without saying who you are or what you watch. If you turn it off, your phone and TV stop too.",
      useHelpOff: "This PC, its phone and its TV are not counted.",
      quitTitle: "Close Zimu Stream completely",
      quitHelp: "Your phone and TV can't play your videos until you open it again.",
      quitBtn: "Close",
      quitDone: "Zimu Stream has been closed. You can close this window.",
      version: "Version {x}",
      versionAuto: "It updates itself.",
      versionNew: "Version {x} is ready. It installs itself when you're not using it.",
      versionNow: "Updating to {x}: Zimu Stream closes and comes back on its own...",
      updateBtn: "Update now",
      siteLink: "Zimu Stream website",
      browserLink: "Open in the browser",
    },
  };

  window.ZimuAjustes = ({ $, t, state, textos, escapeHtml, showToast, apiGet, apiPost, ask, loadOverview, seAbre }) => {
    Object.keys(TEXTOS).forEach((lang) => Object.assign(textos[lang], TEXTOS[lang]));
    const enVentana = window.chrome && window.chrome.webview; // en Windows la página se ve adentro del programa
    const PUENTE = "/api/web/local/programa"; // en Linux la ventana es de un navegador: se hablan por el servidor (puente.py)
    let programa = !!enVentana;
    const pedir = (que, valor) => {
      if (enVentana) enVentana.postMessage(JSON.stringify({ pedir: que, valor }));
      else if (programa) apiPost(PUENTE, { pedir: que, valor }).catch(() => {});
    };
    let pc = null; // lo último que contó el programa
    let pagina = programa ? "celular" : "tele";

    // ---------------------------------------------------------------- la vista
    const abierta = () => $("settingsView").style.display !== "none";

    function ir(cual) {
      pagina = cual;
      document.querySelectorAll("#settingsNav [data-go]").forEach((b) => b.classList.toggle("active", b.dataset.go === cual));
      document.querySelectorAll(".settings-page").forEach((p) => { p.style.display = p.dataset.page === cual ? "" : "none"; });
      mirarTeles();
    }

    function abrir(cual = pagina) {
      seAbre();
      $("libraryView").style.display = $("playerView").style.display = "none";
      $("settingsView").style.display = "block";
      $("settingsBtn").classList.add("active-toggle");
      window.scrollTo({ top: 0, behavior: "instant" });
      ir(cual);
      pedir("estado");
    }

    function cerrar() {
      if (!abierta()) return;
      $("settingsView").style.display = "none";
      $("settingsBtn").classList.remove("active-toggle");
      $(state.activeVideoId ? "playerView" : "libraryView").style.display = "block";
    }

    // ---------------------------------------------------------------- lo que hace el programa de la PC
    function qr(id, filas) {
      const el = $(id);
      const clave = (filas || []).join("");
      if (el.dataset.qr === clave) return;
      el.dataset.qr = clave;
      const n = (filas || []).length;
      el.innerHTML = n ? `<svg viewBox="-2 -2 ${n + 4} ${n + 4}" shape-rendering="crispEdges"><path d="${
        filas.map((f, y) => [...f.matchAll(/1+/g)].map((m) => `M${m.index} ${y}h${m[0].length}v1h-${m[0].length}z`).join("")).join("")}"/></svg>` : "";
    }

    function mostrarPC() {
      if (!pc) return;
      const cel = pc.celular;
      qr("phoneQr", cel.qr);
      $("phoneQr").classList.toggle("vacio", !cel.qr);
      $("phoneStatus").textContent = t("phoneStates")[cel.estado];
      $("phoneStatus").classList.toggle("ok", ["listo", "temporal"].includes(cel.estado));
      $("phoneCopyBtn").disabled = !cel.qr;
      $("phonePauseBtn").textContent = t(cel.estado === "pausado" ? "phoneResume" : "phonePause");
      $("phonePauseBtn").disabled = cel.estado === "falta";

      $("localFolderCode").textContent = pc.carpeta;
      $("hdToggle").checked = pc.descargador !== "apagado";
      $("hdToggle").disabled = pc.descargador === "otro";
      $("hdStatus").textContent = t("hdStates")[pc.descargador];
      const nav = $("browserSelect");
      if (document.activeElement !== nav) {
        nav.innerHTML = pc.navegadores.map((x) => `<option value="${escapeHtml(x)}">${escapeHtml(t("browserNames")[x] || x)}</option>`).join("");
        nav.value = pc.navegador;
      }

      $("awakeToggle").checked = pc.despierta;
      $("startToggle").checked = pc.inicio;
      $("useToggle").checked = pc.avisa;
      $("useToggle").disabled = !pc.se_cuenta;
      $("useHelpText").textContent = t(pc.se_cuenta ? "useHelp" : "useHelpOff");
      const enLinux = pc.sistema === "linux"; // ahí no hay un ícono al lado del reloj: se cierra desde acá
      $("startHelpText").textContent = t(enLinux ? "startHelpLinux" : "startHelp");
      $("quitRow").style.display = enLinux ? "" : "none";
      $("versionText").textContent = t("version").replace("{x}", pc.version);
      $("versionHelp").textContent = t(pc.actualizando ? "versionNow" : pc.nueva ? "versionNew" : "versionAuto").replace("{x}", pc.nueva);
      $("updateBtn").style.display = pc.nueva && !pc.actualizando ? "" : "none";
      mostrarStremio();
    }

    window.zimuPC = (como) => { pc = como; mostrarPC(); };
    window.zimuConfig = abrir; // el ícono al lado del reloj

    function hayPrograma(hay) {
      programa = hay;
      document.documentElement.classList.toggle("en-pc", hay);
      if (hay) pedir("lista");
      else pc = null;
    }

    async function copiar(texto) {
      try {
        await navigator.clipboard.writeText(texto);
      } catch { // el navegador no deja: a la antigua
        const el = Object.assign(document.createElement("textarea"), { value: texto });
        document.body.append(el);
        el.select();
        document.execCommand("copy");
        el.remove();
      }
    }

    const LLAMADAS = { zimuConfig: (x) => window.zimuConfig(x), zimuArchivos: (x) => window.zimuArchivos(x), copiar };

    async function escucharPrograma() {
      const linux = /Linux/.test(navigator.userAgent) && !/Android/.test(navigator.userAgent);
      let desde = null;
      for (;;) {
        let d = null;
        try { d = await apiGet(desde === null ? PUENTE : `${PUENTE}?desde=${desde}`); } catch { /* el servidor está arrancando */ }
        if (d) {
          desde = d.n;
          if (d.programa !== programa) hayPrograma(d.programa);
          if (d.estado) window.zimuPC(d.estado);
          d.mensajes.forEach((m) => LLAMADAS[m.llama] && LLAMADAS[m.llama](m.con));
        }
        if (d && d.programa) continue;
        if (!linux) return;
        await new Promise((listo) => setTimeout(listo, 2000));
      }
    }

    // ---------------------------------------------------------------- Stremio y RealDebrid
    function mostrarStremio() {
      const suyo = ((state.overview || {}).stremio_addons || [])[0];
      const de = pc && pc.stremio && (!suyo || suyo.direccion === "esta_pc") ? { install_url: pc.stremio.enlace, direccion: pc.stremio.tipo } : suyo;
      if (!de) return;
      $("stremioPrimaryBtn").href = de.install_url;
      const nota = { temporal: "tvAddrTemp", esta_pc: "tvAddrLocal" }[de.direccion];
      $("stremioAddrNote").textContent = nota ? t(nota) : "";
      $("stremioAddrNote").style.display = nota ? "" : "none";
      if (pc && pc.stremio) qr("stremioQr", pc.stremio.qr);
    }

    // RealDebrid se conecta con un código que el usuario acepta en la página de RealDebrid: acá no se escribe ninguna clave
    let relojRD = null;
    function mostrarRealDebrid(rd) {
      state.realdebrid = rd;
      const espera = !rd.conectado && !!rd.codigo;
      $("rdBtn").textContent = t(rd.conectado ? "rdDisconnect" : espera ? "rdCancel" : "rdConnect");
      $("rdStatus").textContent = t(rd.conectado ? "rdOn" : espera ? "rdWaiting" : { vencido: "rdExpired", cortado: "rdCut" }[rd.aviso] || "rdOff");
      $("rdLink").style.display = espera ? "" : "none";
      clearTimeout(relojRD);
      if (!espera) return;
      $("rdLink").href = rd.enlace;
      $("rdLink").textContent = t("rdOpen").replace("{x}", rd.codigo);
      relojRD = setTimeout(async () => {
        try {
          const res = await fetch("/api/web/a-tiempo");
          mostrarRealDebrid(res.ok ? (await res.json()).realdebrid : rd);
        } catch { mostrarRealDebrid(rd); }
      }, 3000);
    }

    async function conectarRealDebrid() {
      const rd = state.realdebrid || {};
      $("rdBtn").disabled = true;
      try {
        mostrarRealDebrid((await apiPost(`/api/web/realdebrid/${rd.conectado || rd.codigo ? "desconectar" : "conectar"}`)).realdebrid);
      } catch (e) {
        showToast(e.message);
      } finally {
        $("rdBtn").disabled = false;
      }
    }

    // ---------------------------------------------------------------- la traducción: vale para todos los dispositivos
    function mostrarTraduccion(data) {
      const en = data.idioma_traduccion === "en";
      $("tvLangSelect").value = en ? "en" : "es";
      $("tvOrderNote").textContent = t("tvOrderNote").replace("{x}", t(en ? "tvOrderEn" : "tvOrderEs"));
      if (data.ia) {
        $("iaToggle").checked = data.ia.activa;
        $("iaStatus").textContent = data.ia.texto[state.uiLang] || data.ia.texto.es;
      }
      if (data.a_tiempo) mostrarRealDebrid(data.a_tiempo.realdebrid);
    }

    async function guardarTraduccion(cambio) {
      try {
        const res = await apiPost("/api/web/settings", cambio);
        Object.assign(state.overview || {}, { idioma_traduccion: res.idioma_traduccion, ia: res.ia });
        mostrarTraduccion(res);
        if (cambio.idioma_traduccion) showToast(t("tvLangSaved"));
      } catch (e) {
        showToast(e.message);
        if (state.overview) mostrarTraduccion(state.overview);
      }
    }

    // ---------------------------------------------------------------- las teles
    // Una nueva muestra un número: si es el mismo que se ve acá, el usuario toca Conectar
    const renglonTele = (x, nueva) => `
      <div class="tele-row${nueva ? " nueva" : ""}">
        ${nueva ? `<span class="tele-num">${escapeHtml(x.numero)}</span>` : "<span>📺</span>"}
        <div class="grow">
          <strong>${escapeHtml(x.nombre)}</strong>
          <div class="tiny ${x.conectada ? "tele-on" : "muted"}">${escapeHtml(t(nueva ? "teleSame" : x.conectada ? "teleOn" : "teleOff"))}</div>
        </div>
        ${nueva
          ? `<button type="button" class="btn btn-primary btn-sm" data-tele-connect="${escapeHtml(x.id)}">${escapeHtml(t("teleConnect"))}</button>`
          : `<button type="button" class="btn btn-ghost btn-sm" data-tele-remove="${escapeHtml(x.id)}">${escapeHtml(t("remove"))}</button>`}
      </div>`;

    function mostrarTeles(d) {
      if (!d) return;
      const nuevas = d.nuevas.map((x) => renglonTele(x, true)).join("");
      const poner = (id, html) => {
        const el = $(id);
        if (el.dataset.html === html) return; // sin cambios: no se le saca el botón al usuario mientras lo toca
        el.dataset.html = el.innerHTML = html;
        if (id === "teleBanner") el.style.display = html ? "block" : "none";
      };
      poner("teleBanner", nuevas);
      poner("teleList", nuevas + d.teles.map((x) => renglonTele(x, false)).join(""));
    }

    let relojTeles = null;
    async function mirarTeles() { // con esta página abierta la PC busca más seguido
      clearTimeout(relojTeles);
      if (!abierta() || pagina !== "tele") return;
      try { mostrarTeles(await apiGet("/api/web/teles")); } catch { /* sigue en la próxima */ }
      relojTeles = setTimeout(mirarTeles, 1000);
    }

    async function conTele(accion, id) {
      try {
        await apiPost(`/api/web/teles/${accion}`, { id });
        if (accion === "conectar") showToast(t("teleConnected"));
        mostrarTeles(await apiGet("/api/web/teles"));
      } catch (e) {
        showToast(e.message);
      }
    }

    // ---------------------------------------------------------------- cuando llega el estado del servidor o cambia el idioma
    function mostrar(data) {
      mostrarTeles(data.teles);
      if (!pc) $("localFolderCode").textContent = data.local_folder || "";
      if (document.activeElement !== $("playlistInput")) $("playlistInput").value = data.playlist || "";
      mostrarStremio();
      mostrarTraduccion(data);
      mostrarPC();
    }

    function conectarBotones() {
      document.documentElement.classList.toggle("en-pc", programa);
      $("settingsBtn").addEventListener("click", () => (abierta() ? cerrar() : abrir()));
      $("settingsBackBtn").addEventListener("click", cerrar);
      $("settingsNav").addEventListener("click", (e) => {
        const btn = e.target.closest("[data-go]");
        if (btn) ir(btn.dataset.go);
      });

      ["teleList", "teleBanner"].forEach((id) => $(id).addEventListener("click", (e) => {
        const btn = e.target.closest("button");
        if (!btn) return;
        btn.disabled = true;
        if (btn.dataset.teleConnect) conTele("conectar", btn.dataset.teleConnect);
        else conTele("quitar", btn.dataset.teleRemove);
      }));
      $("teleIpForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await apiPost("/api/web/teles/direccion", { ip: $("teleIp").value });
          showToast(t("teleSearching"));
        } catch (err) {
          showToast(err.message);
        }
      });
      $("tvLangSelect").addEventListener("change", (e) => guardarTraduccion({ idioma_traduccion: e.target.value }));
      $("iaToggle").addEventListener("change", (e) => guardarTraduccion({ traductor_ia: e.target.checked }));
      $("rdBtn").addEventListener("click", conectarRealDebrid);
      $("playlistForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
          await apiPost("/api/web/playlist", { playlist: $("playlistInput").value.trim() });
          showToast(t("playlistSaved"));
          loadOverview();
        } catch (err) {
          showToast(err.message);
        }
      });

      const alTocar = { phonePauseBtn: "celular", folderOpenBtn: "abrir_carpeta", folderChangeBtn: "cambiar_carpeta", addLocalBtn: "elegir_videos", updateBtn: "actualizar" };
      Object.entries(alTocar).forEach(([id, que]) => $(id).addEventListener("click", () => pedir(que)));
      $("phoneCopyBtn").addEventListener("click", () => { pedir("copiar_enlace"); showToast(t("phoneCopied")); });
      $("phoneRenewBtn").addEventListener("click", async () => { if (await ask(t("phoneRenewAsk"), t("phoneRenewYes"))) pedir("cambiar_codigo"); });
      const alCambiar = { hdToggle: "descargador", awakeToggle: "despierta", startToggle: "inicio", useToggle: "avisa" };
      Object.entries(alCambiar).forEach(([id, que]) => $(id).addEventListener("change", (e) => pedir(que, e.target.checked)));
      $("browserSelect").addEventListener("change", (e) => pedir("navegador", e.target.value));
      const video = $("videoEl"); // con un video andando no se actualiza
      video.addEventListener("playing", () => pedir("reproduce"));
      ["pause", "ended", "emptied"].forEach((ev) => video.addEventListener(ev, () => pedir("pausa")));
      // Alguien la está usando: la abrió recién, o tocó algo. El programa lo avisa una vez por día, si no lo apagaron (uso.py)
      let conto = 0;
      const usa = () => { if (Date.now() - conto > 60e3) { conto = Date.now(); pedir("uso"); } };
      setTimeout(() => document.hidden || usa(), 10e3);
      ["pointerdown", "keydown"].forEach((ev) => addEventListener(ev, (e) => e.isTrusted && usa(), true));
      pedir("estado");
      if (enVentana || !["127.0.0.1", "localhost"].includes(location.hostname)) return;
      $("quitBtn").addEventListener("click", () => { pedir("salir"); showToast(t("quitDone")); });
      // La ventana de Zimu Stream lo dice en su dirección. Ahí los enlaces de afuera van al navegador donde están las cuentas del usuario
      if (new URLSearchParams(location.search).has("ventana")) sessionStorage.setItem("zimu_ventana", "1");
      if (sessionStorage.getItem("zimu_ventana")) {
        document.addEventListener("click", (e) => {
          const a = e.target.closest('a[target="_blank"]');
          if (!a || !programa) return;
          e.preventDefault();
          pedir("abrir", a.href);
        });
      }
      escucharPrograma();
    }

    return { abrir, cerrar, abierta, mostrar, conectarBotones, lista: () => pedir("lista") };
  };
})();
