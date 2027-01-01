(() => {
  "use strict";

  const I18N = {
    es: {
      brandTitle: "Volver al inicio",
      langTitle: "Cambiar a inglés",
      themeTitle: "Colores claros u oscuros",
      transBtn: (x) => `Traducción: ${x}`,
      tagline: "Aprendé chino mirando videos",
      pillPcOnline: "● PC conectada",
      pillPcOffline: "● PC sin conexión",
      pillYtReady: "● YouTube listo",
      pillPhoneOnly: "● Celular",
      heroTitle: "¿Qué querés mirar?",
      heroDesc: "Buscá videos hablados en chino o pegá un link, y miralos con subtítulos en chino, pinyin y español.",
      urlPlaceholder: "Buscá un video o pegá su link...",
      copiedOne: (s) => `Copiaste un link de ${s}`,
      copiedMany: (n) => `Copiaste ${n} links`,
      copiedAdd: "Agregar",
      copiedClose: "No agregar",
      paste: "Pegar",
      addVideo: "+ Agregar video",
      search: "Buscar",
      searchNoPc: "Con tu PC vinculada busca también en Bilibili y otros sitios.",
      searchForTv: "Vinculá este celular con tu PC: así lo que agregues acá aparece en la tele.",
      ytLoginPrompt: "YouTube pide una cuenta para este video. Si tenés Zimu Stream en tu PC no hace falta: vinculala y lo prepara ella.",
      linkPcBtn: "📷 Vincular mi PC",
      ytConnectBtn: "🔑 Conectar cuenta de YouTube",
      ytLogoutBtn: "Cerrar sesión",
      downloadingPc: "Descargando en tu PC",
      yourVideos: "Tus videos",
      continueTitle: "Seguir viendo",
      timeLeft: (x) => `${x === "1 min" ? "Falta" : "Faltan"} ${x}`,
      forgetTip: "Sacar de «Seguir viendo»",
      resumedAt: (x) => `Seguís desde ${x}`,
      startOver: "Ver desde el principio",
      filterAll: "Todos",
      filterOffline: "📱 Sin conexión",
      filterPc: "🖥️ PC",
      searchPlaceholder: "Buscar por título o canal...",
      emptyNoVideos: "Todavía no hay videos. Buscá uno arriba, pegá su link o compartilo desde la app donde lo estés viendo.",
      emptyNoMatch: "No encontré videos con ese filtro.",
      badgeOffline: "📱 Sin conexión",
      badgePc: "🖥️ PC",
      badgeYoutube: "▶ YouTube",
      watchBtn: "▶ Mirar",
      cardsBtn: "🃏 Tarjetas",
      saveOfflineTip: "Guardar en este teléfono para ver sin conexión",
      removeOfflineTip: "Guardado sin conexión (tocar para quitar copia local)",
      sendPcTip: "Enviar a tu PC para bajar en HD y ver en Stremio",
      delTooltip: "Quitar de la lista",
      confirmDeleteLocal: "¿Quitar este video del teléfono?",
      confirmDeletePc: "¿Quitar este video de tu lista? El archivo en tu PC no se borra.",
      deletedToast: "Video quitado",
      backToLib: "← Biblioteca",
      loadingVideo: "Cargando video...",
      ankiDone: "✓ En tu Anki",
      ankiPending: "⏳ Anki pendiente",
      ankiSend: "⚡ Mi Anki",
      ankiSentToast: "Anotado para agregar a tu Anki",
      ytEmbedBlocked: "El autor no permite reproducir este video fuera de YouTube.",
      sendToPcBtn: "🖥️ Enviar a mi PC",
      openInYtBtn: "▶ Abrir en YouTube",
      placeOverlay: "Sobre video",
      placeBelow: "Debajo",
      placeBoth: "Ambos",
      colorsBtn: "Colores",
      posBottom: "⬇ Abajo",
      posTop: "⬆ Arriba",
      posBtnTitle: "Mover subtítulos arriba o abajo",
      fullscreenShort: "Completa",
      fullscreenTitle: "Pantalla completa con subtítulos",
      inspectWords: "🔍 Ver palabras",
      playPrompt: "▶ Dale play al video para ver los subtítulos",
      lookupTitle: "Desglose de palabras (HSK)",
      closeBtn: "Cerrar ✕",
      analyzing: "Analizando palabras...",
      noHanziLine: "Esta línea no tiene caracteres chinos.",
      noHskEntry: "Sin entrada HSK",
      modeFull: "Completo",
      modeNoTrans: "Sin traducción",
      modeNoPinyin: "Sin pinyin",
      modeHanzi: "Solo chino",
      prevCue: "⏮ Anterior",
      repeatCue: "↺ Repetir",
      nextCue: "Siguiente ⏭",
      tabTranscript: "📝 Guion",
      tabVocab: "🃏 Tarjetas HSK",
      transcriptSearch: "Buscar en el guion...",
      followVideo: "Seguir",
      noTranscriptMatch: "No hay líneas que coincidan.",
      linesCount: (n) => `${n} líneas`,
      lineOf: (i, n, t) => `Línea ${i} de ${n} · ${t}`,
      viewList: "Lista",
      viewReview: "Repasar",
      vocabEmpty: "No hay palabras de ese nivel HSK en este video.",
      resetDeck: "Reiniciar mazo",
      tapToFlip: "Tocá para ver la respuesta",
      reviewLater: "Repasar después",
      iKnowIt: "✓ Ya la sé",
      listenScene: (t) => `▶ Escuchar (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} sabidas · ${r} pendientes`,
      fcNoCards: "Sin tarjetas",
      fcTryOther: "Probá eligiendo otro filtro HSK.",
      fcDoneBadge: "¡Completado!",
      fcDoneDesc: "Repasaste todas las palabras de este filtro.",
      moveReady: "Zimu Stream ahora tiene una app nueva. Tus videos guardados y la conexión con tu PC se pasan solos.",
      moveMetered: (mb) => `Pesa ${mb} MB.`,
      moveBtn: "Pasarme",
      moveInstalling: "Android te va a pedir que confirmes. Después se abre la app nueva.",
      moveGone: "Ya tenés la app nueva de Zimu Stream. Seguí desde ahí.",
      moveOpen: "Abrir la nueva",
      moveCopying: (p) => `Trayendo tus videos y la conexión con tu PC... ${p}%`,
      moveCopied: "Ya está todo en esta app. La anterior no hace falta más.",
      moveRemove: "Sacar la anterior",
      updAsk: "Zimu Stream puede actualizarse sola. Android te va a pedir que lo permitas, una única vez.",
      updAllow: "Permitir",
      updReady: (v) => `Ya está la versión nueva (${v}).`,
      updReadyAuto: (v) => `Ya está la versión nueva (${v}). Actualizala ahora, o se instala sola cuando cierres la app.`,
      updMetered: (v, mb) => `Hay una versión nueva (${v}). Pesa ${mb} MB: se baja sola cuando tengas Wi-Fi.`,
      updBtn: "Actualizar ahora",
      updDownloading: (p) => `Bajando la versión nueva... ${p}%`,
      updInstalling: "Zimu Stream se cierra un momento para actualizarse. Volvé a abrirla en unos segundos.",
      updCut: "No pude terminar de bajar la versión nueva. Fijate si tenés internet.",
      updRetry: "Probar otra vez",
      updFailed: "No pude instalar la versión nueva. Podés bajarla desde la página de Zimu Stream.",
      updPage: "Abrir la página",
      updLater: "Ahora no",
      updVersion: (v) => `Versión ${v}`,
      updVersionAuto: (v) => `Versión ${v} · se actualiza sola`,
      updVersionNext: (v, n) => `Versión ${v} · ya está la ${n}`,
      updVersionLast: (v) => `Versión ${v} · es la última`,
      settingsTitle: "⚙️ Configuración",
      ytSecTitle: "Cuenta de YouTube",
      ytSecDesc: "Solo hace falta si usás el celular sin una PC y YouTube te la pide. Queda guardada solo en tu teléfono.",
      ytStatusOn: "✓ Conectada",
      ytStatusOff: "Sin conectar",
      pcSecTitle: "Sincronizar con tu PC (opcional)",
      pcSecDesc: "Abrí Zimu Stream en tu PC y escaneá el código QR. Quedan vinculados al instante sin escribir claves.",
      pcStatusOn: "✓ Conectada",
      pcStatusOff: "No conectada",
      scanQrBtn: "📷 Escanear código QR de tu PC",
      scanQrAgainBtn: "📷 Escanear otro QR",
      pcConnectingQr: "Conectando y sincronizando con tu PC...",
      pcAutoSyncLabel: "Enviar automáticamente a mi PC los videos que agregue acá",
      useTitle: "Ayudar a contar cuánta gente la usa",
      useHelp: "Una vez por día avisa que la usaste, sin decir quién sos ni qué mirás.",
      useHelpPc: "Tu PC no avisa, así que este celular tampoco.",
      syncNowBtn: "🔄 Sincronizar",
      disconnectBtn: "Desconectar",
      pasteManualToast: "Mantené presionado y tocá Pegar",
      noLink: "Ahí no encontré el link de un video.",
      siteNo: (s) => `Por ahora no puedo con los videos de ${s}.`,
      listNo: "Ese link es de una lista entera. Abrí el video que querés y copiá su link.",
      stepFetchingYt: "Buscando subtítulos en YouTube...",
      stepToPc: "Pasándoselo a tu PC...",
      sentPc: "Tu PC lo está bajando y le pone los subtítulos. Cuando esté listo, lo ves acá.",
      waitingPc: (n) => `Tu PC no contesta. ${n === 1 ? "Anoté el video" : `Anoté ${n} videos`} y se ${n === 1 ? "lo" : "los"} paso cuando abras esta app con la PC prendida.`,
      pcFailed: (x) => `Tu PC no pudo bajar ${x ? `«${x}»` : "el video"}. En Zimu Stream de la PC dice qué pasó.`,
      needsPc: (s) => `Los videos de ${s} los prepara tu PC. Abrí Zimu Stream ahí, vinculado con este celular, y volvé a probar.`,
      stepBuildingPinyin: "Armando pinyin y diccionario HSK...",
      stepModelDl: "Descargando traductor local (solo la primera vez)...",
      stepTranslatingEs: (p) => `Traduciendo al español en tu teléfono (${p}%)...`,
      stepTranslatingEn: (p) => `Traduciendo al inglés en tu teléfono (${p}%)...`,
      noZhSubsNoPc: "Este video no trae subtítulos en chino. Si conectás Zimu Stream en tu PC, se los hace escuchándolo.",
      noZhSubsSentPc: "Este video no trae subtítulos en chino. Se lo mandé a tu PC, que se los hace escuchándolo.",
      subsPreparing: (st) => `Todavía no están los subtítulos (${st}). Aparecen solos.`,
      writing: (p) => `escribiendo los subtítulos: ${p} %`,
      noSpeech: "En este video nadie habla.",
      subsFrom: { autor: "Subtítulos del autor", adentro: "Subtítulos del archivo", archivo: "Tu archivo de subtítulos", internet: "Subtítulos de internet, a tiempo", escuchado: "Escritos escuchando el video" },
      fromPc: "Video de tu PC",
      seeOriginal: "Ver el original en {x} ↗",
      copying: (p) => `Tu PC está adaptando este video para el celular: ${p} %`,
      copyNoRoom: "No queda lugar en el disco de tu PC para preparar este video.",
      copyFailed: "No pude mostrar este video.",
      modeTrans: "Solo traducción",
      modeBoth: "Original y traducción",
      modeOriginal: "Solo original",
      sentToPcToast: "Video enviado a tu PC",
      savedOfflineToast: "Video guardado para ver sin conexión",
      removedOfflineToast: "Copia local eliminada",
      syncedToast: (pcN, pushedN) => pushedN > 0
        ? `Sincronizado con tu PC (${pcN} en PC · ${pushedN} enviados)`
        : `Sincronizado con tu PC (${pcN} videos)`,
      ytLoggedInToast: "✓ Cuenta de YouTube conectada",
      ytLoggedOutToast: "Sesión de YouTube cerrada",
      pcDisconnectedToast: "PC desconectada",
      playToInspectToast: "Reproducí el video hasta una línea con subtítulos",
      enReadyToast: "Subtítulos en inglés listos",
      preparing: "Preparando...",
    },
    en: {
      brandTitle: "Back to home",
      langTitle: "Switch to Spanish",
      themeTitle: "Light or dark colors",
      transBtn: (x) => `Translation: ${x}`,
      tagline: "Learn Chinese by watching videos",
      pillPcOnline: "● PC connected",
      pillPcOffline: "● PC offline",
      pillYtReady: "● YouTube ready",
      pillPhoneOnly: "● Phone",
      heroTitle: "What do you want to watch?",
      heroDesc: "Search for videos spoken in Chinese or paste a link, and watch them with Chinese, pinyin and English subtitles.",
      urlPlaceholder: "Search for a video or paste its link...",
      copiedOne: (s) => `You copied a link from ${s}`,
      copiedMany: (n) => `You copied ${n} links`,
      copiedAdd: "Add",
      copiedClose: "Don't add",
      paste: "Paste",
      addVideo: "+ Add video",
      search: "Search",
      searchNoPc: "Link your PC to search Bilibili and other sites too.",
      searchForTv: "Link this phone to your PC so that what you add here shows up on the TV.",
      ytLoginPrompt: "YouTube asks for an account for this video. If you have Zimu Stream on your PC you don't need one: link it and the PC prepares the video.",
      linkPcBtn: "📷 Link my PC",
      ytConnectBtn: "🔑 Connect YouTube account",
      ytLogoutBtn: "Sign out",
      downloadingPc: "Downloading on your PC",
      yourVideos: "Your videos",
      continueTitle: "Continue watching",
      timeLeft: (x) => `${x} left`,
      forgetTip: "Remove from “Continue watching”",
      resumedAt: (x) => `Resuming at ${x}`,
      startOver: "Watch from the beginning",
      filterAll: "All",
      filterOffline: "📱 Offline",
      filterPc: "🖥️ PC",
      searchPlaceholder: "Search by title or channel...",
      emptyNoVideos: "No videos yet. Search for one above, paste its link, or share it from the app you are watching it in.",
      emptyNoMatch: "No videos match this filter.",
      badgeOffline: "📱 Offline",
      badgePc: "🖥️ PC",
      badgeYoutube: "▶ YouTube",
      watchBtn: "▶ Watch",
      cardsBtn: "🃏 Cards",
      saveOfflineTip: "Save on this phone for offline viewing",
      removeOfflineTip: "Saved offline (tap to remove local copy)",
      sendPcTip: "Send to your PC for HD download & Stremio TV",
      delTooltip: "Remove from list",
      confirmDeleteLocal: "Remove this video from your phone?",
      confirmDeletePc: "Remove this video from the list? The file on your PC won't be deleted.",
      deletedToast: "Video removed",
      backToLib: "← Library",
      loadingVideo: "Loading video...",
      ankiDone: "✓ In your Anki",
      ankiPending: "⏳ Anki pending",
      ankiSend: "⚡ My Anki",
      ankiSentToast: "Queued to add to your Anki",
      ytEmbedBlocked: "The creator disabled embedded playback for this video.",
      sendToPcBtn: "🖥️ Send to my PC",
      openInYtBtn: "▶ Open in YouTube",
      placeOverlay: "On video",
      placeBelow: "Below",
      placeBoth: "Both",
      colorsBtn: "Colors",
      posBottom: "⬇ Bottom",
      posTop: "⬆ Top",
      posBtnTitle: "Move overlay subtitles top or bottom",
      fullscreenShort: "Fullscreen",
      fullscreenTitle: "Fullscreen with subtitles",
      inspectWords: "🔍 Break down words",
      playPrompt: "▶ Press play to see the subtitles",
      lookupTitle: "Word breakdown (HSK)",
      closeBtn: "Close ✕",
      analyzing: "Analyzing words...",
      noHanziLine: "This line has no Chinese characters.",
      noHskEntry: "Not in HSK list",
      modeFull: "Full (3 lines)",
      modeNoTrans: "No translation",
      modeNoPinyin: "No pinyin",
      modeHanzi: "Chinese only",
      prevCue: "⏮ Prev",
      repeatCue: "↺ Repeat",
      nextCue: "Next ⏭",
      tabTranscript: "📝 Transcript",
      tabVocab: "🃏 HSK Cards",
      transcriptSearch: "Search transcript...",
      followVideo: "Follow",
      noTranscriptMatch: "No lines match your search.",
      linesCount: (n) => `${n} lines`,
      lineOf: (i, n, t) => `Line ${i} of ${n} · ${t}`,
      viewList: "List",
      viewReview: "Study",
      vocabEmpty: "No words from this HSK level in this video.",
      resetDeck: "Reset deck",
      tapToFlip: "Tap to reveal answer",
      reviewLater: "Study again",
      iKnowIt: "✓ I know it",
      listenScene: (t) => `▶ Play scene (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} learned · ${r} left`,
      fcNoCards: "No cards",
      fcTryOther: "Try another HSK level filter.",
      fcDoneBadge: "All done!",
      fcDoneDesc: "You reviewed every word in this filter.",
      moveReady: "Zimu Stream has a new app. Your saved videos and the connection to your PC move by themselves.",
      moveMetered: (mb) => `It is ${mb} MB.`,
      moveBtn: "Switch to it",
      moveInstalling: "Android will ask you to confirm. Then the new app opens.",
      moveGone: "You already have the new Zimu Stream app. Continue there.",
      moveOpen: "Open the new one",
      moveCopying: (p) => `Bringing your videos and the connection to your PC... ${p}%`,
      moveCopied: "Everything is in this app now. You no longer need the previous one.",
      moveRemove: "Remove the previous one",
      updAsk: "Zimu Stream can update itself. Android will ask you to allow it, just once.",
      updAllow: "Allow",
      updReady: (v) => `A new version is ready (${v}).`,
      updReadyAuto: (v) => `A new version is ready (${v}). Update now, or it installs by itself when you close the app.`,
      updMetered: (v, mb) => `There is a new version (${v}). It is ${mb} MB: it downloads by itself once you are on Wi-Fi.`,
      updBtn: "Update now",
      updDownloading: (p) => `Downloading the new version... ${p}%`,
      updInstalling: "Zimu Stream closes for a moment to update. Open it again in a few seconds.",
      updCut: "I couldn't finish downloading the new version. Check your internet connection.",
      updRetry: "Try again",
      updFailed: "The new version could not be installed. You can get it from the Zimu Stream page.",
      updPage: "Open the page",
      updLater: "Not now",
      updVersion: (v) => `Version ${v}`,
      updVersionAuto: (v) => `Version ${v} · updates by itself`,
      updVersionNext: (v, n) => `Version ${v} · ${n} is out`,
      updVersionLast: (v) => `Version ${v} · up to date`,
      settingsTitle: "⚙️ Settings",
      ytSecTitle: "YouTube account",
      ytSecDesc: "Only needed if you use the phone without a PC and YouTube asks for it. Stored strictly on this phone.",
      ytStatusOn: "✓ Connected",
      ytStatusOff: "Not connected",
      pcSecTitle: "Sync with your PC (optional)",
      pcSecDesc: "Open Zimu Stream on your PC and scan its QR code. They link automatically with no passwords.",
      pcStatusOn: "✓ Connected",
      pcStatusOff: "Not connected",
      scanQrBtn: "📷 Scan your PC's QR code",
      scanQrAgainBtn: "📷 Scan another QR",
      pcConnectingQr: "Connecting and syncing with your PC...",
      pcAutoSyncLabel: "Automatically send videos added here to my PC",
      useTitle: "Help count how many people use it",
      useHelp: "Once a day it reports that you used it, without saying who you are or what you watch.",
      useHelpPc: "Your PC doesn't report it, so this phone doesn't either.",
      syncNowBtn: "🔄 Sync now",
      disconnectBtn: "Disconnect",
      pasteManualToast: "Long-press the box and tap Paste",
      noLink: "I couldn't find a video link there.",
      siteNo: (s) => `Videos from ${s} don't work for now.`,
      listNo: "That link is a whole playlist. Open the video you want and copy its link.",
      stepFetchingYt: "Fetching subtitles from YouTube...",
      stepToPc: "Sending it to your PC...",
      sentPc: "Your PC is downloading it and adding the subtitles. It will show up here when it's ready.",
      waitingPc: (n) => `Your PC isn't answering. I noted ${n === 1 ? "the video" : `${n} videos`}: ${n === 1 ? "it goes" : "they go"} to your PC when you open this app with the PC on.`,
      pcFailed: (x) => `Your PC couldn't download ${x ? `“${x}”` : "the video"}. Zimu Stream on the PC says what happened.`,
      needsPc: (s) => `${s} videos are prepared by your PC. Open Zimu Stream there, linked to this phone, and try again.`,
      stepBuildingPinyin: "Building pinyin & HSK dictionary...",
      stepModelDl: "Downloading local translator (first time only)...",
      stepTranslatingEs: (p) => `Translating to Spanish on your phone (${p}%)...`,
      stepTranslatingEn: (p) => `Translating to English on your phone (${p}%)...`,
      noZhSubsNoPc: "This video has no Chinese subtitles. Connect Zimu Stream on your PC and it makes the subtitles by listening to it.",
      noZhSubsSentPc: "This video has no Chinese subtitles. I sent it to your PC, which makes the subtitles by listening to it.",
      subsPreparing: (st) => `The subtitles aren't ready yet (${st}). They will show up on their own.`,
      writing: (p) => `writing the subtitles: ${p}%`,
      noSpeech: "Nobody speaks in this video.",
      subsFrom: { autor: "Author's subtitles", adentro: "Subtitles from the file", archivo: "Your subtitle file", internet: "Internet subtitles, on time", escuchado: "Written by listening to the video" },
      fromPc: "Video from your PC",
      seeOriginal: "See the original on {x} ↗",
      copying: (p) => `Your PC is adapting this video for your phone: ${p}%`,
      copyNoRoom: "There isn't enough disk space on your PC to prepare this video.",
      copyFailed: "I couldn't play this video.",
      modeTrans: "Translation only",
      modeBoth: "Original and translation",
      modeOriginal: "Original only",
      sentToPcToast: "Video sent to your PC",
      savedOfflineToast: "Video saved for offline viewing",
      removedOfflineToast: "Local copy removed",
      syncedToast: (pcN, pushedN) => pushedN > 0
        ? `Synced with your PC (${pcN} on PC · ${pushedN} sent)`
        : `Synced with your PC (${pcN} videos)`,
      ytLoggedInToast: "✓ YouTube account connected",
      ytLoggedOutToast: "Signed out of YouTube",
      pcDisconnectedToast: "PC disconnected",
      playToInspectToast: "Play the video to a line with subtitles",
      enReadyToast: "English subtitles ready",
      preparing: "Preparing...",
      stateMap: { "en cola": "Queued", "descargando": "Downloading", "subtitulos": "Preparing subtitles", "listo": "Ready", "error": "Error" },
      dlMap: { queued: "Queued", running: "Downloading", done: "Done", error: "Error", cancelled: "Cancelled" },
    },
  };

  // ---- Puente asincrono con Kotlin (window.ZimuAndroid) ----
  let nextCbId = 1;
  const pendingCbs = new Map();

  window.__zimuResolve = (cbId, ok, payload) => {
    const entry = pendingCbs.get(cbId);
    if (!entry) return;
    pendingCbs.delete(cbId);
    if (ok) entry.resolve(payload);
    else entry.reject(payload || { message: "Error" });
  };

  function nativeCall(method, ...args) {
    return new Promise((resolve, reject) => {
      if (!window.ZimuAndroid || typeof window.ZimuAndroid[method] !== "function") {
        reject({ message: `Bridge unavailable: ${method}` });
        return;
      }
      const id = nextCbId++;
      pendingCbs.set(id, { resolve, reject });
      try {
        window.ZimuAndroid[method](id, ...args);
      } catch (e) {
        pendingCbs.delete(id);
        reject({ message: String(e && e.message || e) });
      }
    });
  }

  // La primera vez, en el idioma del celular. La app de antes no lo miraba: quien viene de ahí sigue en español
  const firstLang = !location.hostname.endsWith("github.io") && !navigator.languages.some((x) => /^es/i.test(x)) ? "en" : "es";

  // Los ajustes de esta pantalla viajan con lo demás si la app cambia de identificador (Mudanza.kt)
  try {
    const brought = JSON.parse(window.ZimuAndroid.pageSettings());
    for (const [k, v] of Object.entries(brought)) if (localStorage.getItem(k) === null) localStorage.setItem(k, v);
    keepSettings();
  } catch { /* fuera de la app */ }

  function keepSettings() {
    window.ZimuAndroid.keepPageSettings(JSON.stringify({ zimu_ui_lang: firstLang, zimu_sub_lang: firstLang,
      ...Object.fromEntries(Object.entries(localStorage).filter(([k]) => k.startsWith("zimu_"))) }));
  }

  // ---- Estado ----
  const state = {
    env: { version: "2.7.0", media_base: "", media_token: "", yt_logged_in: false, pc: { pc_url: "", has_password: false, auto_sync_pc: true } },
    uiLang: (localStorage.getItem("zimu_ui_lang") || firstLang) === "en" ? "en" : "es",
    subLang: (localStorage.getItem("zimu_sub_lang") || firstLang) === "en" ? "en" : "es",
    pcOnline: false,
    pcOverview: null,
    localVideos: [],
    filter: "all",
    search: "",
    savingOfflineIds: new Map(),
    pendingRetryUrl: "",
    busyExtracting: false,

    activeVideoId: null,
    activeModeKind: "video", // "video" | "youtube"
    playback: null,
    vocab: null,
    activeCueIndex: -1,
    enLoadingFor: null,
    mode: localStorage.getItem("zimu_mode") || "completo",
    foreignMode: localStorage.getItem("zimu_foreign_mode") || "trad", // en los videos que no están en chino
    shown: null, // {cual}: la copia que se está mostrando, o 0 si es el video tal como está
    resumedAt: 0, // en qué segundo arrancó, si no fue desde el principio
    pollTimer: null,
    toneColors: localStorage.getItem("zimu_colors") !== "0",
    fontSize: localStorage.getItem("zimu_size") || "md",
    subPlace: localStorage.getItem("zimu_sub_place") || "overlay",
    overlayPos: localStorage.getItem("zimu_overlay_pos") === "top" ? "top" : "bottom",
    hskFilter: "all",
    vocabView: "list",
    fcDeck: [],
    fcIndex: 0,
    fcKnown: new Set(),
    fcFlipped: false,
    wasPlayingBeforeLookup: false,

    ytApiPromise: null,
    ytPlayer: null,
    ytTimer: null,
    ytFor: null,
  };

  const $ = (id) => document.getElementById(id);
  const t = (key, ...args) => {
    const dict = I18N[state.uiLang] || I18N.es;
    const val = dict[key] !== undefined ? dict[key] : I18N.es[key];
    return typeof val === "function" ? val(...args) : (val ?? key);
  };

  function escapeHtml(s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  function fmtDur(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    if (!s) return "";
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const r = s % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h ? `${h}:${pad(m)}:${pad(r)}` : `${m}:${pad(r)}`;
  }

  function fmtSize(bytes) {
    if (!bytes) return "";
    const mb = bytes / (1024 * 1024);
    return mb >= 1024 ? `${(mb / 1024).toLocaleString(state.uiLang, { maximumFractionDigits: 1 })} GB` : `${Math.round(mb)} MB`;
  }

  const channelOf = (v) => (v.canal === "Video de tu PC" ? t("fromPc") : v.canal);
  const subsFrom = (v) => (v.subs_de === undefined ? v.origen_chino : t("subsFrom")[v.subs_de]) || "";

  let toastTimer = null;
  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 3000);
  }

  // Los de Bilibili y los de tu carpeta no estan en YouTube (una PC con una version anterior no manda "url")
  const pageUrl = (v) => (v.url === undefined ? `https://www.youtube.com/watch?v=${v.id}` : v.url);
  const onYouTube = (v) => /youtube\.com/.test(pageUrl(v));
  const siteOf = (v) => (window.ZimuEnlaces.reconocer(pageUrl(v) || "") || {}).nombre || ""; // de dónde viene: YouTube, Bilibili…

  function parseYouTubeId(raw) {
    const s = String(raw || "").trim();
    const link = window.ZimuEnlaces.buscar(s).find((l) => l.id === "youtube");
    return link ? link.url.slice(-11) : (/^[A-Za-z0-9_-]{11}$/.test(s) ? s : "");
  }

  /** Algo de la PC, pasando por la app, que le pone la clave. */
  const pcMedia = (path) => `${state.env.media_base}/pc/${state.env.media_token}${path}`;

  function pcProxyThumb(thumbUrl) {
    return thumbUrl && thumbUrl.startsWith("/") ? pcMedia(thumbUrl) : thumbUrl || "";
  }

  function refreshEnvSync() {
    if (window.ZimuAndroid && typeof window.ZimuAndroid.getEnvSync === "function") {
      try {
        state.env = JSON.parse(window.ZimuAndroid.getEnvSync());
      } catch {}
    }
  }

  // ---- Idioma ----
  function applyUiLanguage() {
    document.documentElement.lang = state.uiLang;
    $("brandTagline").textContent = t("tagline");
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      el.title = t(el.dataset.i18nTitle);
      if (el.hasAttribute("aria-label")) el.setAttribute("aria-label", el.title); // lo que lee en voz alta el teléfono
    });
    document.querySelectorAll("[data-lang-now]").forEach((el) => { el.textContent = state.uiLang.toUpperCase(); });
    $("subLangBtn").textContent = t("transBtn", state.subLang.toUpperCase());
    $("overlayPosBtn").textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");
    renderStatusPills();
    renderUpdate();
    renderLibrary();
    nameSubmit();
    finder.repintar();
    if (state.activeVideoId && state.playback) {
      renderCurrentCueBox();
      renderTranscript();
      renderVocab();
    } else {
      $("stageZh").textContent = t("playPrompt");
    }
  }

  // ---- Version nueva de la app ----
  const DOWNLOAD_PAGE = "https://zimu.stream/";

  let moving = false;

  function renderUpdate() {
    const native = window.ZimuAndroid;
    const u = native && native.getUpdateState ? JSON.parse(native.getUpdateState()) : { version: state.env.version || "" };
    moving = u.move === "copying";
    const go = u.move === "go"; // la app con el identificador de antes: lo que hay para instalar es la de ahora
    const isNew = !go && Boolean(u.latest) && ["available", "downloading", "ready"].includes(u.stage);
    let msg = "";
    let btn = "";
    let act = "updateApp";
    if (u.move === "copying") msg = t("moveCopying", u.move_pct);
    else if (u.move === "copied") [msg, btn, act] = [t("moveCopied"), t("moveRemove"), "removeOldApp"];
    else if (u.move === "gone") [msg, btn, act] = [t("moveGone"), t("moveOpen"), "openNewApp"];
    else if (u.stage === "installing") msg = t(go ? "moveInstalling" : "updInstalling");
    else if (u.stage === "downloading" && u.asked) msg = t("updDownloading", u.pct);
    else if (u.stage === "cut") [msg, btn] = [t("updCut"), t("updRetry")];
    else if (u.stage === "failed") [msg, btn, act] = [t("updFailed"), t("updPage"), ""];
    else if (go && u.stage === "ready") [msg, btn] = [t("moveReady"), t("moveBtn")];
    else if (isNew && u.stage !== "available") [msg, btn] = [t(u.auto ? "updReadyAuto" : "updReady", u.latest), t("updBtn")]; // aunque todavía se esté bajando: si lo toca, sigue y la instala
    else if (u.stage === "available") [msg, btn] = go ? [`${t("moveReady")} ${t("moveMetered", u.mb)}`, t("moveBtn")] : [t("updMetered", u.latest, u.mb), t("updBtn")];
    else if (u.can_ask) [msg, btn] = [t("updAsk"), t("updAllow")];

    const key = u.move && !go ? u.move : u.latest || "permiso"; // "Ahora no" vale hasta la proxima version
    const hidden = Boolean(btn) && localStorage.getItem("zimu_update_later") === key;
    $("updateBanner").style.display = msg && !hidden ? "flex" : "none";
    $("updateActions").style.display = btn ? "flex" : "none";
    $("updateLaterBtn").dataset.key = key;
    $("settingsUpdate").style.display = msg ? "flex" : "none"; // en la configuración está siempre, aunque haya tocado "Ahora no"
    $("settingsUpdateBtn").style.display = btn ? "" : "none";
    for (const box of ["update", "settingsUpdate"]) {
      $(`${box}Msg`).textContent = msg;
      $(`${box}Btn`).textContent = btn;
      $(`${box}Btn`).dataset.act = act;
    }
    $("appVersionLine").textContent = isNew ? t("updVersionNext", u.version, u.latest)
      : t(u.checked && u.stage === "none" && !go ? "updVersionLast" : u.auto ? "updVersionAuto" : "updVersion", u.version);
  }

  function setUiLanguage(lang) {
    state.uiLang = lang === "en" ? "en" : "es";
    state.subLang = state.uiLang;
    localStorage.setItem("zimu_ui_lang", state.uiLang);
    localStorage.setItem("zimu_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishReady(state.activeVideoId);
    }
  }

  function setSubLanguage(lang) {
    state.subLang = lang === "en" ? "en" : "es";
    localStorage.setItem("zimu_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishReady(state.activeVideoId);
    }
  }

  function renderStatusPills() {
    refreshEnvSync();
    renderNotes();
    const hasPc = linkedPc();
    const pill = (text, color, short) => {
      $("statusPillBtn").textContent = t(text);
      $("statusPillBtn").className = `pill pill-${color} pill-btn`;
      $("statusPillBtn").dataset.short = short || t(text);
    };
    if (hasPc && state.pcOnline) pill("pillPcOnline", "green", "● PC");
    else if (hasPc) pill("pillPcOffline", "amber", "○ PC");
    else if (state.env.yt_logged_in) pill("pillYtReady", "green", "● YouTube");
    else pill("pillPhoneOnly", "blue");

    $("pcFilterChip").style.display = hasPc ? "inline-flex" : "none";
    $("syncNowQuickBtn").style.display = hasPc ? "inline-flex" : "none";

    // Modal de ajustes
    $("ytSection").style.display = !hasPc || state.env.yt_logged_in ? "block" : "none";
    const ytPill = $("ytSessionPill");
    if (state.env.yt_logged_in) {
      ytPill.textContent = t("ytStatusOn");
      ytPill.className = "pill pill-green";
      $("ytLogoutBtn").style.display = "inline-flex";
    } else {
      ytPill.textContent = t("ytStatusOff");
      ytPill.className = "pill pill-muted";
      $("ytLogoutBtn").style.display = "none";
    }

    const pcPill = $("pcConnPill");
    if (hasPc && state.pcOnline) {
      pcPill.textContent = t("pcStatusOn");
      pcPill.className = "pill pill-green";
    } else if (hasPc) {
      pcPill.textContent = t("pillPcOffline");
      pcPill.className = "pill pill-amber";
    } else {
      pcPill.textContent = t("pcStatusOff");
      pcPill.className = "pill pill-muted";
    }
    const scanBtn = $("scanQrBtn");
    if (scanBtn) {
      scanBtn.textContent = hasPc ? t("scanQrAgainBtn") : t("scanQrBtn");
      scanBtn.className = hasPc ? "btn btn-subtle btn-block" : "btn btn-primary btn-block";
    }
    $("pcConnectedControls").style.display = hasPc ? "block" : "none";
  }

  // ---- Biblioteca unificada (PC + Celular deduplicada por ID) ----
  function getUnifiedVideos() {
    const map = new Map();

    // 1. Videos locales del telefono (YouTube standalone o copias offline de PC)
    for (const loc of state.localVideos || []) {
      map.set(loc.id, {
        id: loc.id,
        titulo: loc.titulo || loc.id,
        canal: loc.canal || "",
        duracion: Number(loc.duracion || 0),
        tamano: Number(loc.tamano || 0),
        estado: "listo",
        has_mp4: Boolean(loc.has_mp4),
        has_subs: Boolean(loc.has_subs),
        on_local: true,
        on_pc: false,
        pc_ready: false,
        pc_has_video: false,
        source: loc.source || "youtube",
        origen_chino: loc.origen_chino || "",
        subs_de: loc.subs_de,
        chino: loc.chino,
        url: loc.url,
        thumb_url: loc.thumb_url || (loc.source === "youtube" ? `https://i.ytimg.com/vi/${loc.id}/hqdefault.jpg` : ""),
        saved_at: Number(loc.saved_at || 0),
        anki_estado: "",
      });
    }

    // 2. Videos de la PC conectada
    const pcVideos = (state.pcOverview && state.pcOverview.videos) || [];
    for (const pv of pcVideos) {
      const existing = map.get(pv.id);
      const thumb = pcProxyThumb(pv.thumb_url);
      if (existing) {
        existing.on_pc = true;
        existing.pc_ready = pv.estado === "listo";
        existing.pc_has_video = Boolean(pv.has_video);
        existing.anki_estado = pv.anki_estado || "";
        if (!existing.titulo || existing.titulo === pv.id) existing.titulo = pv.titulo || pv.id;
        if (!existing.canal && pv.canal) existing.canal = pv.canal;
        if (existing.url === undefined) existing.url = pv.url; // los guardados con una versión de antes no dicen de dónde son
        if (!existing.duracion && pv.duracion) existing.duracion = Number(pv.duracion || 0);
        if (!existing.tamano && pv.tamano) existing.tamano = Number(pv.tamano || 0);
        if (pv.has_subs) existing.has_subs = true;
        if (!existing.thumb_url) existing.thumb_url = thumb;
      } else {
        map.set(pv.id, {
          id: pv.id,
          titulo: pv.titulo || pv.id,
          canal: pv.canal || "",
          duracion: Number(pv.duracion || 0),
          tamano: Number(pv.tamano || 0),
          estado: pv.estado || "listo",
          estado_texto: pv.estado_texto || "",
          progreso: pv.progreso || 0,
          error: pv.error || "",
          has_mp4: false,
          has_subs: Boolean(pv.has_subs),
          on_local: false,
          on_pc: true,
          pc_ready: pv.estado === "listo",
          pc_has_video: Boolean(pv.has_video),
          source: "pc",
          url: pv.url,
          origen_chino: pv.origen_chino || "",
          subs_de: pv.subs_de,
          chino: pv.chino,
          thumb_url: thumb,
          saved_at: 0,
          anki_estado: pv.anki_estado || "",
        });
      }
    }

    return Array.from(map.values());
  }

  function renderPcDownloaderBar() {
    const card = $("dlActiveCard");
    const dl = state.pcOverview && state.pcOverview.downloader;
    if (state.pcOnline && dl && dl.available && dl.current) {
      card.style.display = "block";
      $("dlActiveStatus").textContent = dlText(dl.current);
      $("dlActiveMeta").textContent = dl.current.title || dl.current.url || "";
      const pct = Math.max(4, Math.min(100, Number(dl.current.progress || 0)));
      $("dlProgressFill").style.width = `${pct}%`;
    } else {
      card.style.display = "none";
    }
  }

  /** Cómo va un video en la PC, y una descarga: ella lo dice en español. */
  const stateText = (v) => (I18N[state.uiLang].stateMap || {})[v.estado] || v.estado_texto || t("preparing");
  const dlText = (d) => (state.uiLang === "es" ? d.status_text || t("preparing") : t("dlMap")[d.status] + (d.status === "running" && d.progress ? ` ${Math.round(d.progress)}%` : ""));

  const canWatch = (v) => v.has_mp4 || (v.on_local && v.has_subs) || (v.on_pc && state.pcOnline && (v.pc_has_video || v.has_subs));

  // ---- Seguir viendo (vistos.js)
  const seenBar = (id) => (Vistos.parte(id) ? `<div class="thumb-seen"><span style="width:${Math.max(2, Math.round(Vistos.parte(id) * 100))}%"></span></div>` : "");

  function fmtLeft(id) {
    const x = Vistos.de(id), min = Math.max(1, Math.round((x.dur - x.ms) / 60000));
    return min < 60 ? `${min} min` : `${Math.floor(min / 60)} h ${min % 60} min`;
  }

  /** Los que quedaron por la mitad, arriba de todos. */
  function renderContinue(videos) {
    $("continueRow").style.display = videos.length ? "block" : "none";
    $("continueList").innerHTML = videos.map((v) => `
      <article class="continue-card">
        <div class="thumb-wrap" data-open-video="${escapeHtml(v.id)}">
          ${v.thumb_url ? `<img src="${escapeHtml(v.thumb_url)}" alt="" loading="lazy">` : `<div class="thumb-none">🎬</div>`}
          ${seenBar(v.id)}
          <div class="thumb-play"><div class="thumb-play-circle">▶</div></div>
        </div>
        <button type="button" class="continue-x" data-forget-video="${escapeHtml(v.id)}" title="${escapeHtml(t("forgetTip"))}">✕</button>
        <div class="continue-title" data-open-video="${escapeHtml(v.id)}">${escapeHtml(v.titulo)}</div>
        <div class="continue-left">${escapeHtml(t("timeLeft", fmtLeft(v.id)))}</div>
      </article>
    `).join("");
  }

  /** Cuenta que no arrancó desde el principio, y deja volver. */
  function sayResumed(seconds) {
    state.resumedAt = seconds;
    $("resumeNote").style.display = seconds ? "flex" : "none";
    $("resumeText").textContent = seconds ? t("resumedAt", fmtDur(seconds)) : "";
  }

  function renderLibrary() {
    renderPcDownloaderBar();
    const videos = getUnifiedVideos();
    renderContinue(state.search || state.filter !== "all" ? [] : Vistos.empezados(videos.filter(canWatch)).slice(0, 8));
    $("videoCount").textContent = String(videos.length);

    const q = state.search.trim().toLowerCase();
    const filtered = videos.filter((v) => {
      if (state.filter === "offline" && !v.has_mp4) return false;
      if (state.filter === "pc" && !v.on_pc) return false;
      if (q) {
        const hay = `${v.titulo} ${siteOf(v)} ${channelOf(v)} ${subsFrom(v)}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const grid = $("videoGrid");
    if (!filtered.length) {
      grid.innerHTML = `<div class="empty-box">${escapeHtml(videos.length === 0 ? t("emptyNoVideos") : t("emptyNoMatch"))}</div>`;
      return;
    }

    grid.innerHTML = filtered.map((v) => {
      const topBadge = v.has_mp4
        ? `<span class="pill pill-blue thumb-status">${escapeHtml(t("badgeOffline"))}</span>`
        : (v.on_pc
          ? `<span class="pill ${v.pc_ready ? "pill-green" : "pill-blue"} thumb-status">${escapeHtml(v.pc_ready ? t("badgePc") : stateText(v) + (v.progreso ? ` ${v.progreso}%` : ""))}</span>`
          : `<span class="pill pill-green thumb-status">${escapeHtml(t("badgeYoutube"))}</span>`);

      const secondBadge = (v.has_mp4 && v.on_pc)
        ? `<span class="pill pill-green thumb-offline-pill">${escapeHtml(t("badgePc"))}</span>`
        : "";

      const dur = fmtDur(v.duracion);
      const size = fmtSize(v.tamano);
      const metaParts = [channelOf(v), size].filter(Boolean);
      const savingPct = state.savingOfflineIds.get(v.id);

      let offlineBtnHtml = "";
      if (v.on_pc && state.pcOnline && v.pc_ready && v.pc_has_video) {
        if (savingPct !== undefined) {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm" disabled>${savingPct}%</button>`;
        } else if (v.has_mp4) {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm active-toggle" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("removeOfflineTip"))}">📱</button>`;
        } else {
          offlineBtnHtml = `<button type="button" class="btn btn-subtle btn-sm" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("saveOfflineTip"))}">📥</button>`;
        }
      }

      const sendPcBtnHtml = (state.pcOnline && !v.on_pc && v.id.length === 11 && pageUrl(v))
        ? `<button type="button" class="btn btn-subtle btn-sm" data-send-pc="${escapeHtml(v.id)}" title="${escapeHtml(t("sendPcTip"))}">🖥️</button>`
        : "";

      return `
        <article class="video-card">
          <div class="thumb-wrap" data-open-video="${escapeHtml(v.id)}">
            ${v.thumb_url ? `<img src="${escapeHtml(v.thumb_url)}" alt="" loading="lazy">` : `<div class="thumb-none">🎬</div>`}
            ${topBadge}
            ${secondBadge}
            ${dur ? `<span class="thumb-dur">${escapeHtml(dur)}</span>` : ""}
            ${seenBar(v.id)}
            <div class="thumb-play"><div class="thumb-play-circle">▶</div></div>
          </div>
          <div class="video-card-body">
            <div class="video-card-title" data-open-video="${escapeHtml(v.id)}">${escapeHtml(v.titulo)}</div>
            <div class="video-card-meta">${siteOf(v) ? `<b>${escapeHtml(siteOf(v))}</b> · ` : ""}${escapeHtml(metaParts.join(" · ") || t("preparing"))}</div>
            ${v.error ? `<div class="video-card-err">${escapeHtml(v.error)}</div>` : ""}
            <div class="video-card-actions">
              <button type="button" class="btn btn-primary btn-sm" data-open-video="${escapeHtml(v.id)}" ${canWatch(v) ? "" : "disabled"}>${escapeHtml(t("watchBtn"))}</button>
              ${v.chino === false ? "" : `<button type="button" class="btn btn-subtle btn-sm" data-open-vocab="${escapeHtml(v.id)}" ${v.has_subs ? "" : "disabled"}>${escapeHtml(t("cardsBtn"))}</button>`}
              ${offlineBtnHtml}
              ${sendPcBtnHtml}
              <button type="button" class="btn btn-ghost btn-sm" data-delete-video="${escapeHtml(v.id)}" title="${escapeHtml(t("delTooltip"))}">🗑</button>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  async function refreshAll(silentSync = true) {
    refreshEnvSync();
    try {
      state.localVideos = await nativeCall("getLocalLibrary") || [];
    } catch {
      state.localVideos = [];
    }
    if (state.env.pc && state.env.pc.pc_url) {
      try {
        const res = await nativeCall("syncWithPc", Boolean(state.env.pc.auto_sync_pc));
        if (res && res.overview) {
          state.pcOnline = true;
          state.pcOverview = res.overview;
          followOthers(Vistos.juntar(res.overview.videos, sendSeen));
          followNotes(res.overview);
          if (!silentSync) {
            const pcN = (res.overview.videos || []).length;
            const pushedN = (res.queued_on_pc || []).length;
            showToast(t("syncedToast", pcN, pushedN));
          }
        }
      } catch (err) {
        state.pcOnline = false;
        if (!silentSync) showToast((err && err.message) || t("pillPcOffline"));
      }
    } else {
      state.pcOnline = false;
      state.pcOverview = null;
    }
    renderStatusPills();
    renderLibrary();
  }

  // ---- Agregar enlace de YouTube (subtitulos automaticos + traduccion local ML Kit) ----
  function setExtractProgress(title, pct) {
    const card = $("extractCard");
    if (!title) {
      card.style.display = "none";
      return;
    }
    card.style.display = "block";
    $("extractTitle").textContent = title;
    $("extractPct").textContent = pct ? `${pct}%` : "";
    $("extractFill").style.width = `${Math.max(8, Math.min(100, pct || 12))}%`;
  }

  function alignSecondaryCues(primaryCues, secondaryCues) {
    if (!secondaryCues || !secondaryCues.length) return primaryCues.map(() => "");
    return primaryCues.map((p) => {
      const mid = (p.a + p.b) / 2;
      let best = "";
      let bestOverlap = 0;
      for (const s of secondaryCues) {
        const ov = Math.min(p.b, s.b) - Math.max(p.a, s.a);
        if (ov > bestOverlap) {
          bestOverlap = ov;
          best = s.text;
        }
      }
      if (best) return best;
      // Fallback: mas cercano dentro de 1.5s
      let near = "";
      let minDist = 1500;
      for (const s of secondaryCues) {
        const d = Math.abs(((s.a + s.b) / 2) - mid);
        if (d < minDist) {
          minDist = d;
          near = s.text;
        }
      }
      return near;
    });
  }

  function showHint(text) {
    $("addHint").textContent = text;
    $("addHint").style.display = text ? "block" : "none";
  }

  // ---- Lo que prepara la PC: los de los demas sitios, y los de YouTube que el celular no puede traer solo (sin subtitulos en chino, o si
  // YouTube pide una cuenta). Asi, con una PC vinculada, la cuenta no hace falta en el celular. Si la PC no contesta queda anotado, y se le
  // pasa la proxima vez que conteste. La clave va sin «zimu_»: no tiene que volver de la copia que hace keepSettings.
  const linkedPc = () => Boolean(state.env.pc && state.env.pc.pc_url);
  const notes = () => { try { return JSON.parse(localStorage.getItem("para_pc")) || []; } catch { return []; } };
  const waitingNotes = () => notes().filter((n) => !n.sent);
  function keepNotes(list) {
    localStorage.setItem("para_pc", JSON.stringify(list.slice(-40)));
    renderNotes();
  }
  function renderNotes() {
    const n = waitingNotes().length;
    $("waitText").textContent = n ? `⏳ ${t("waitingPc", n)}` : "";
    $("waitBox").style.display = n && linkedPc() && !state.sendingNotes ? "flex" : "none";
  }

  /** Le pasa a la PC lo anotado, de a uno. Devuelve lo que explico la PC si no quiso alguno. */
  function sendNotes() {
    if (state.sendingNotes) return state.sendingNotes;
    const run = async () => {
      let refused = "";
      for (let n; (n = waitingNotes()[0]);) {
        const { url } = n;
        try {
          await nativeCall("sendVideoToPc", url, "Full HD 1080p (MP4 - Recomendado)");
          keepNotes(notes().map((x) => (x.url === url ? { url, sent: Date.now() } : x)));
        } catch (err) {
          if (err && (err.refused || err.auth_required)) refused = err.message;
          if (!err || !err.refused) break; // no contesta, o hay que escanear otra vez el codigo QR: queda para la proxima
          keepNotes(notes().filter((x) => x.url !== url));
        }
      }
      return refused;
    };
    state.sendingNotes = run().finally(() => { state.sendingNotes = null; renderNotes(); });
    return state.sendingNotes;
  }

  /** La PC contesto: avisa si no pudo bajar algo que le paso este celular, y le pasa lo que quedo anotado. */
  async function followNotes(overview) {
    const dl = overview.downloader || {}, there = new Set((overview.videos || []).map((v) => v.id));
    const isIt = (id) => (job) => Boolean(job) && parseYouTubeId(job.url) === id;
    keepNotes(notes().filter((n) => {
      const id = parseYouTubeId(n.url);
      if (!n.sent) return true;
      if (!id || there.has(id)) return false; // los de los demas sitios aparecen enseguida en la lista, con su estado
      if ([dl.current, ...(dl.queue || [])].some(isIt(id))) return true;
      const job = (dl.history || []).find(isIt(id));
      if (job && job.status === "error") showHint(t("pcFailed", job.title));
      return job ? job.status === "done" : Date.now() - n.sent < 864e5;
    }));
    if (waitingNotes().length && !state.sendingNotes) showHint((await sendNotes()) || (waitingNotes().length ? "" : t("sentPc")));
  }

  async function addOnPc(links, done = "sentPc") {
    $("ytLoginBanner").style.display = "none";
    showHint("");
    if (!linkedPc()) return showHint(t("needsPc", links[0].nombre));
    const urls = links.map((l) => l.url);
    if (urls.some((u) => $("urlInput").value.includes(u))) finder.cerrar();
    keepNotes([...notes().filter((n) => !urls.includes(n.url)), ...urls.map((url) => ({ url }))]);
    if (!finder.abierto()) $("urlInput").value = "";
    nameSubmit();
    state.pendingRetryUrl = "";
    setExtractProgress(t("stepToPc"), 90);
    const refused = await sendNotes();
    setExtractProgress("");
    const waits = waitingNotes().some((n) => urls.includes(n.url));
    showHint(refused || (waits ? "" : t(done)));
    if (!waits) refreshAll(true);
  }

  // ---- El buscador (buscador.js). Busca la PC; si no contesta, o no hay ninguna vinculada, el celular le pregunta solo a YouTube
  const finder = window.ZimuBuscador.crear({
    lugar: $("foundBox"),
    idioma: () => state.uiLang,
    sitios: () => (linkedPc() ? window.ZimuBuscador.SITIOS : ["youtube"]),
    aviso: () => (linkedPc() ? "" : t("searchNoPc")),
    async pedir(sitio, q, pagina, todos) {
      if (linkedPc()) {
        try {
          return await nativeCall("searchOnPc", sitio, q, pagina, state.uiLang, todos);
        } catch (err) {
          if (sitio !== "youtube" || pagina > 1) throw err;
        }
      }
      return searchAlone(q, todos);
    },
    async agregar(v) {
      if (!linkedPc()) { // lo prepara el celular, y lo abre
        finder.cerrar();
        addVideoFrom(v.url);
        return true;
      }
      await addOnPc([v]);
      const noted = notes().find((n) => n.url === v.url);
      if (!noted) showToast($("addHint").textContent); // la PC no lo quiso, y dijo por qué
      else if (!noted.sent) showToast($("waitText").textContent);
      return Boolean(noted);
    },
    ver(v) {
      if (canOpen(getUnifiedVideos().find((o) => o.id === v.id))) openVideo(v.id, "transcript", true);
      else finder.cerrar(); // todavía se está preparando: ahí se ve cómo va
    },
    abrir: (url) => window.ZimuAndroid.openExternalUrl(url),
    alCambiar(texto) {
      $("libraryView").classList.toggle("buscando", Boolean(texto));
      $("urlInput").value = texto;
      nameSubmit();
    },
  });

  const canOpen = (v) => Boolean(v && (v.has_subs || v.has_mp4 || (v.on_pc && v.pc_ready)));

  // Lo que parece hablado en chino: el título en chino, o de los que son para aprender. La PC mira más cosas (hablado, en buscador.py)
  const HAN = /[\u3400-\u9fff]/g, OTHER = /[\u3041-\u306d\u306f-\u3096\u30a1-\u30fa\uac00-\ud7a3]/;
  const LESSON = /\b(?:hsk|mandarin)\b|\b(?:slow|learn|learning|study|spoken|beginner|intermediate|in) chinese\b|\bchinese (?:listening|story|stories|podcast|lessons?|vlog|conversations?)\b/i;
  const inChinese = (v) => !OTHER.test(v.titulo + v.canal) && ((v.titulo.match(HAN) || []).length > 1 || LESSON.test(`${v.titulo} ${v.canal}`));

  /** Sin la PC: el celular pasa al chino lo que se escribió y le pregunta a YouTube. */
  async function searchAlone(q, todos) {
    const zh = todos || q.match(HAN) ? "" : await nativeCall("toChinese", q, state.uiLang).catch(() => "");
    const d = foundOnYouTube(await nativeCall("searchYouTube", zh || q, todos ? state.uiLang : "zh-CN"));
    return { ...d, buscado: zh, videos: todos ? d.videos : d.videos.filter(inChinese) };
  }

  /** Lo que contesta YouTube, como lo manda la PC (buscador.py). */
  function foundOnYouTube(d) {
    const says = (x) => (x ? x.simpleText || (x.runs || []).map((r) => r.text).join("") : "");
    const there = new Set(getUnifiedVideos().map((v) => v.id));
    const parts = d.contents.twoColumnSearchResultsRenderer.primaryContents.sectionListRenderer.contents;
    const found = parts.flatMap((p) => (p.itemSectionRenderer || {}).contents || []).map((x) => x.videoRenderer);
    return {
      mas: false,
      videos: found.filter((v) => v && v.videoId && v.lengthText).map((v) => ({ // los que están en vivo no dicen cuánto duran
        url: `https://www.youtube.com/watch?v=${v.videoId}`,
        id: v.videoId,
        esta: there.has(v.videoId),
        titulo: says(v.title),
        canal: says(v.ownerText),
        duracion: says(v.lengthText).split(":").reduce((n, x) => n * 60 + Number(x), 0),
        foto: `https://i.ytimg.com/vi/${v.videoId}/hqdefault.jpg`,
        vistas: Number(says(v.viewCountText).replace(/\D/g, "")),
      })),
    };
  }

  // El mismo lugar sirve para las dos cosas: el botón dice qué va a hacer con lo que está escrito
  function nameSubmit() {
    $("addSubmitBtn").textContent = t(window.ZimuEnlaces.hayLink($("urlInput").value) ? "addVideo" : "search");
  }

  function searchOrAdd(text) {
    if (window.ZimuEnlaces.hayLink(text)) return addVideoFrom(text);
    showHint("");
    if (!text.trim()) return $("urlInput").focus();
    $("urlInput").blur(); // guarda el teclado
    finder.buscar(text);
  }

  // ---- Lo que se copio en otra app: se ofrece una sola vez, y nunca se agrega solo
  let copied = [];
  const copiedSeen = () => { try { return JSON.parse(localStorage.getItem("zimu_copied")) || []; } catch { return []; } };
  function offerCopied(text) {
    const seen = new Set([...copiedSeen(), ...getUnifiedVideos().map(pageUrl)]);
    const links = window.ZimuEnlaces.buscar(text).filter((l) => !l.no && !seen.has(l.url));
    if (!links.length) return;
    copied = links;
    const title = links.length === 1 ? window.ZimuEnlaces.titulo(text) : "";
    $("copiedText").textContent = (links.length === 1 ? t("copiedOne", links[0].nombre) : t("copiedMany", links.length)) + (title ? `: ${title}` : "");
    $("copiedBox").style.display = "flex";
  }
  function closeCopied(links = copied) {
    localStorage.setItem("zimu_copied", JSON.stringify([...copiedSeen(), ...links.map((l) => l.url)].slice(-40)));
    if (copied.every((c) => copiedSeen().includes(c.url))) $("copiedBox").style.display = "none";
  }

  // Lo que se pego, se copio o se compartio: un link pelado o el mensaje entero que arma la app de donde viene
  async function addVideoFrom(text) {
    const found = window.ZimuEnlaces.buscar(text);
    const links = found.filter((l) => !l.no);
    if (links.length) closeCopied(links);
    if (links.length > 1 || (links.length && links[0].id !== "youtube")) return addOnPc(links);
    const vid = parseYouTubeId(text);
    if (!vid) return showHint(found.length ? (found[0].id === "lista" ? t("listNo") : t("siteNo", found[0].nombre)) : t("noLink"));
    if (state.busyExtracting) return;

    $("ytLoginBanner").style.display = "none";
    $("addHint").style.display = "none";

    // Si ya esta listo localmente o en la PC, abrir directo
    if (canOpen(getUnifiedVideos().find((v) => v.id === vid))) {
      $("urlInput").value = "";
      nameSubmit();
      openVideo(vid, "transcript");
      return;
    }

    state.busyExtracting = true;
    $("addSubmitBtn").disabled = true;
    setExtractProgress(t("stepFetchingYt"), 15);

    try {
      const ext = await nativeCall("extractYouTube", vid).catch((err) => err);

      if (!ext || !ext.ok) {
        const reason = (ext && ext.reason) || "ERROR";
        if (reason === "CANCELLED" || reason === "DESTROYED") return;
        const noZh = reason === "NO_ZH_SUBS" || reason === "EMPTY_TRACK";
        if (linkedPc()) return await addOnPc([{ url: `https://www.youtube.com/watch?v=${vid}` }], noZh ? "noZhSubsSentPc" : "sentPc");
        if (reason === "LOGIN_REQUIRED") {
          state.pendingRetryUrl = `https://www.youtube.com/watch?v=${vid}`;
          $("ytLoginBanner").style.display = "flex";
          return;
        }
        if (noZh) return showHint(t("noZhSubsNoPc"));
        showToast((ext && ext.message) || "No pude cargar los subtítulos de YouTube.");
        return;
      }

      setExtractProgress(t("stepBuildingPinyin"), 45);
      const dict = await window.ZimuOffline.loadDict("mandarin-dict.json");
      const rawZh = ext.zh_cues || [];
      const esAligned = alignSecondaryCues(rawZh, ext.es_cues || []);
      const enAligned = alignSecondaryCues(rawZh, ext.en_cues || []);

      // Construir cues con Chino Simplificado + Pinyin con colores
      const cues = rawZh.map((c, idx) => {
        const ann = window.ZimuOffline.annotateLine(c.text, dict);
        return {
          i: idx,
          a: Math.max(0, Number(c.a || 0)),
          b: Math.max(Number(c.a || 0) + 400, Number(c.b || 0)),
          zh: ann.zh,
          py: ann.py,
          pyc_html: ann.pyc_html,
          pyc: ann.pyc,
          es: esAligned[idx] || "",
          en: enAligned[idx] || "",
        };
      });

      const hasEs = cues.some((c) => c.es);
      let hasEn = cues.some((c) => c.en);

      // Si no venia traduccion en el idioma activo del usuario, traducir en el telefono con ML Kit (gratis, local)
      const wantLang = state.subLang === "en" ? "en" : "es";
      if ((wantLang === "es" && !hasEs) || (wantLang === "en" && !hasEn)) {
        setExtractProgress(t("stepModelDl"), 55);
        const zhLines = cues.map((c) => c.zh);
        const translated = await nativeCall("translateLines", JSON.stringify(zhLines), wantLang);
        if (Array.isArray(translated)) {
          for (let i = 0; i < cues.length && i < translated.length; i++) {
            if (translated[i]) {
              cues[i][wantLang] = translated[i];
            }
          }
          if (wantLang === "en") hasEn = cues.some((c) => c.en);
        }
      }

      const palabras = window.ZimuOffline.extractVocabFromCues(cues, { hskMax: 6, dict });
      const vocabObj = { video_id: vid, ready: true, total: palabras.length, palabras };

      const metaObj = {
        id: vid,
        titulo: ext.titulo || vid,
        canal: ext.canal || "",
        duracion: Number(ext.duracion || 0),
        thumb_url: `https://i.ytimg.com/vi/${vid}/hqdefault.jpg`,
        source: "youtube",
        origen_chino: ext.zh_auto ? "YouTube (auto)" : "YouTube",
        embeddable: ext.embeddable !== false,
        pending_pc_sync: true,
        saved_at: Date.now(),
      };
      const cuesPayload = { cues, has_en: hasEn, vocab: vocabObj };

      await nativeCall("saveLocalVideo", JSON.stringify(metaObj), JSON.stringify(cuesPayload));
      $("urlInput").value = "";
      nameSubmit();
      state.pendingRetryUrl = "";

      // Refrescar lista y sincronizar con PC en segundo plano si corresponde
      await refreshAll(true);
      await openVideo(vid, "transcript");
    } catch (err) {
      showToast((err && err.message) || "Error al procesar el video");
    } finally {
      state.busyExtracting = false;
      $("addSubmitBtn").disabled = false;
      setExtractProgress("", 0);
    }
  }

  // ---- Reproductor unificado (HTML5 <video> para MP4 offline/PC + YouTube IFrame Player) ----
  function loadYouTubeIframeApi() {
    if (window.YT && window.YT.Player) return Promise.resolve();
    if (state.ytApiPromise) return state.ytApiPromise;
    state.ytApiPromise = new Promise((resolve, reject) => {
      const prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        if (prev) prev();
        resolve();
      };
      const s = document.createElement("script");
      s.src = "https://www.youtube.com/iframe_api";
      s.onerror = () => reject(new Error("No pude cargar el reproductor de YouTube."));
      document.head.appendChild(s);
    });
    return state.ytApiPromise;
  }

  function destroyYtPlayer() {
    clearInterval(state.ytTimer);
    state.ytTimer = null;
    state.ytFor = null;
    if (state.ytPlayer) {
      try { state.ytPlayer.destroy(); } catch {}
      state.ytPlayer = null;
    }
    $("ytPlayerWrap").innerHTML = '<div id="ytPlayerHost"></div>';
    $("ytPlayerWrap").style.display = "none";
  }

  async function mountYouTubePlayer(vid) {
    destroyYtPlayer();
    state.ytFor = vid;
    $("videoEl").pause();
    $("videoEl").style.display = "none";
    $("ytEmbedFallback").style.display = "none";
    $("ytPlayerWrap").style.display = "block";
    state.activeModeKind = "youtube";

    try {
      await loadYouTubeIframeApi();
      if (state.activeVideoId !== vid) return;
      const at = Vistos.desde(vid) / 1000;
      sayResumed(at);
      state.ytPlayer = new window.YT.Player("ytPlayerHost", {
        videoId: vid,
        width: "100%",
        height: "100%",
        playerVars: {
          playsinline: 1,
          rel: 0,
          modestbranding: 1,
          cc_load_policy: 0,
          iv_load_policy: 3,
          origin: location.origin,
          start: Math.floor(at),
        },
        events: {
          onReady: (ev) => {
            try {
              const rate = Number($("speedSelect").value) || 1;
              ev.target.setPlaybackRate(rate);
            } catch {}
            startPlaying();
          },
          onStateChange: (ev) => {
            if (ev.data === window.YT.PlayerState.PAUSED) noteSeen({ ya: true });
            if (ev.data === window.YT.PlayerState.ENDED) noteSeen({ fin: true });
          },
          onError: (ev) => {
            // 101 / 150 / 153: el autor bloqueo reproduccion embebida
            $("ytPlayerWrap").style.display = "none";
            $("ytEmbedFallback").style.display = "grid";
            $("fallbackSendPcBtn").style.display = state.pcOnline ? "inline-flex" : "none";
          },
        },
      });

      state.ytTimer = setInterval(() => {
        if (state.activeModeKind === "youtube" && state.ytPlayer && typeof state.ytPlayer.getCurrentTime === "function") {
          updateActiveCue(false);
          noteSeen();
        }
      }, 120);
    } catch {
      $("ytPlayerWrap").style.display = "none";
      $("ytEmbedFallback").style.display = "grid";
      $("fallbackSendPcBtn").style.display = state.pcOnline ? "inline-flex" : "none";
    }
  }

  /** Un video que no está en chino: sin pinyin, palabras ni tarjetas, y se elige entre la traducción y lo que se dice. */
  const isForeign = () => Boolean(state.playback && state.playback.video.chino === false);

  function sayOverVideo(text) {
    $("videoMissingState").style.display = text ? "grid" : "none";
    $("videoMissingState").querySelector("p").textContent = text;
  }

  /** Una copia que este celular entienda, si le hace falta: la prepara la PC (formatos.js). */
  const playable = (v, atLeast, progress, waiting) =>
    Formatos.direccion(v, atLeast, (how, path) => nativeCall("pcCopy", path, how === "POST"), progress, waiting);

  async function showPcVideo(v, atLeast = 0) {
    const waiting = () => state.activeVideoId === v.id;
    if (state.shown && atLeast <= state.shown.cual) return; // ya está, o se está preparando
    state.shown = { cual: atLeast };
    try {
      const { url, cual } = await playable(v, atLeast, (p) => waiting() && sayOverVideo(t("copying", p)), waiting);
      if (!waiting() || !url) return;
      state.shown = { cual };
      sayOverVideo("");
      const at = $("videoEl").currentTime || 0;
      mountHtmlVideo(cual ? pcMedia(url) : url);
      if (!atLeast) {
        resume(v.id);
        startPlaying();
      } else if (at) $("videoEl").currentTime = at;
    } catch (err) {
      if (waiting()) sayOverVideo(t((err && err.message) === "lugar" ? "copyNoRoom" : "copyFailed"));
    }
  }

  /** Arranca donde quedó la última vez, en este celular o en otro aparato. */
  function resume(vid) {
    const at = Vistos.desde(vid) / 1000;
    if (at) $("videoEl").currentTime = at;
    sayResumed(at);
  }

  /** Mientras estaba en pausa lo siguió en otro aparato: va hasta ahí. */
  function followOthers(ids) {
    const at = Vistos.desde(state.activeVideoId);
    if (!at || !ids.includes(state.activeVideoId) || isCurrentlyPlaying() || !currentPlayMs()) return;
    jumpToMs(at, false);
    sayResumed(at / 1000);
  }

  const sendSeen = (vistos) => nativeCall("sendSeen", JSON.stringify(vistos));

  /** Anota por dónde va, para seguir desde ahí en cualquier aparato (vistos.js). */
  function noteSeen(how) {
    const v = state.playback && state.playback.video, yt = state.ytPlayer;
    if (!v) return;
    const seconds = state.activeModeKind === "youtube" ? (yt && yt.getDuration ? yt.getDuration() : 0) : $("videoEl").duration;
    const onPc = state.pcOnline && ((state.pcOverview || {}).videos || []).some((x) => x.id === v.id); // la PC pudo volver con el video ya abierto
    Vistos.anotar(v.id, currentPlayMs(), seconds * 1000, { ...how, enviar: onPc ? sendSeen : null });
    if (state.resumedAt && currentPlayMs() && Math.abs(currentPlayMs() / 1000 - state.resumedAt) > 30) sayResumed(0); // YouTube tarda en saber por dónde va
  }

  function mountHtmlVideo(srcUrl) {
    destroyYtPlayer();
    $("ytEmbedFallback").style.display = "none";
    const videoEl = $("videoEl");
    videoEl.style.display = "block";
    state.activeModeKind = "video";
    if (videoEl.getAttribute("src") !== srcUrl) {
      videoEl.src = srcUrl;
    }
    videoEl.playbackRate = Number($("speedSelect").value) || 1;
  }

  function currentPlayMs() {
    if (state.activeModeKind === "youtube") {
      if (state.ytPlayer && typeof state.ytPlayer.getCurrentTime === "function") {
        return (state.ytPlayer.getCurrentTime() || 0) * 1000;
      }
      return 0;
    }
    return ($("videoEl").currentTime || 0) * 1000;
  }

  function isCurrentlyPlaying() {
    if (state.activeModeKind === "youtube") {
      return Boolean(state.ytPlayer && typeof state.ytPlayer.getPlayerState === "function" && state.ytPlayer.getPlayerState() === 1);
    }
    return !$("videoEl").paused;
  }

  function pausePlayback() {
    if (state.activeModeKind === "youtube") {
      try { state.ytPlayer && state.ytPlayer.pauseVideo(); } catch {}
    } else {
      $("videoEl").pause();
    }
  }

  function resumePlayback() {
    if (state.activeModeKind === "youtube") {
      try { state.ytPlayer && state.ytPlayer.playVideo(); } catch {}
    } else {
      $("videoEl").play().catch(() => {});
    }
  }

  function startPlaying() {
    if (state.startPlaying && (state.playback.ready || state.playback.cues.length)) resumePlayback();
    state.startPlaying = false;
  }

  function jumpToMs(ms, autoPlay = true) {
    const sec = Math.max(0, ms / 1000);
    if (state.activeModeKind === "youtube") {
      if (state.ytPlayer && typeof state.ytPlayer.seekTo === "function") {
        state.ytPlayer.seekTo(sec, true);
        if (autoPlay) state.ytPlayer.playVideo();
      }
    } else {
      const videoEl = $("videoEl");
      videoEl.currentTime = sec;
      if (autoPlay) videoEl.play().catch(() => {});
    }
    setTimeout(() => updateActiveCue(true), 60);
  }

  /** `watch`: tocó para mirarlo, así que arranca solo (si ya tiene subtítulos). */
  async function openVideo(vid, initialTab = "transcript", watch = false) {
    clearTimeout(state.pollTimer);
    state.activeVideoId = vid;
    state.startPlaying = watch;
    state.playback = null;
    state.shown = null;
    state.vocab = null;
    state.activeCueIndex = -1;
    sayOverVideo("");
    state.enLoadingFor = null;
    state.fcKnown = new Set();

    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    $("playerTitle").textContent = t("loadingVideo");
    $("playerSubtitleMeta").textContent = "";
    $("playerSource").hidden = true;
    $("vocabTabCount").textContent = "";
    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });

    const unified = getUnifiedVideos();
    const item = unified.find((v) => v.id === vid);

    // Prioridad: 1) Copia offline MP4 en el telefono -> 2) Streaming HD desde PC -> 3) YouTube local
    let localRec = null;
    if (item && item.on_local) {
      try {
        localRec = await nativeCall("getLocalVideo", vid);
        if (localRec.summary.chino !== false) window.ZimuOffline.refreshReading(localRec, await window.ZimuOffline.loadDict("mandarin-dict.json"));
      } catch {}
      if (state.activeVideoId !== vid) return;
    }

    if (localRec && localRec.has_mp4 && localRec.media_url) {
      applyLoadedVideo({
        video: {
          id: vid,
          titulo: localRec.summary.titulo || vid,
          canal: localRec.summary.canal || "",
          url: item.url,
          duracion: localRec.summary.duracion || 0,
          tamano: localRec.summary.tamano || 0,
          origen_chino: t("badgeOffline"),
          chino: localRec.summary.chino,
          on_pc: Boolean(item && item.on_pc),
          has_mp4: true,
          anki_estado: (item && item.anki_estado) || "",
        },
        ready: (localRec.cues || []).length > 0,
        has_en: Boolean(localRec.has_en),
        cues: localRec.cues || [],
        vocab: localRec.vocab || null,
        kind: "video",
        mediaUrl: localRec.media_url,
      });
      return;
    }

    if (item && item.on_pc && state.pcOnline) {
      try {
        await loadFromPc(vid);
        return;
      } catch (err) {
        if (!localRec) {
          showToast((err && err.message) || "Error");
          closeVideo();
          return;
        }
      }
    }

    if (localRec) {
      applyLoadedVideo({
        video: {
          id: vid,
          titulo: localRec.summary.titulo || vid,
          canal: localRec.summary.canal || "",
          url: item.url,
          duracion: localRec.summary.duracion || 0,
          tamano: 0,
          origen_chino: localRec.summary.origen_chino || "YouTube",
          on_pc: Boolean(item && item.on_pc),
          has_mp4: false,
          anki_estado: (item && item.anki_estado) || "",
        },
        ready: (localRec.cues || []).length > 0,
        has_en: Boolean(localRec.has_en),
        cues: localRec.cues || [],
        vocab: localRec.vocab || null,
        kind: "youtube",
        mediaUrl: "",
      });
      return;
    }

    showToast("Video no disponible sin conexión.");
    closeVideo();
  }

  /** Trae de la PC el video y sus subtítulos. Mientras se estén escribiendo, vuelve solo a buscar más. */
  async function loadFromPc(vid) {
    const pcData = await nativeCall("fetchPcVideo", vid, state.subLang);
    if (state.activeVideoId !== vid) return;
    Vistos.juntar([pcData.video], sendSeen);
    const pv = pcData.video || {};
    const useHtmlVideo = Boolean(pv.has_video && pv.video_url);
    if (!useHtmlVideo && !onYouTube({ id: vid, url: pv.url })) {
      showToast(t("sentPc"));
      closeVideo();
      return;
    }
    applyLoadedVideo({
      video: Object.assign({}, pv, { id: vid, titulo: pv.titulo || vid, origen_chino: pv.origen_chino || t("badgePc"), on_pc: true, has_mp4: false }),
      ready: Boolean(pcData.ready),
      has_en: Boolean(pcData.has_en),
      cues: pcData.cues || [],
      vocab: null,
      kind: useHtmlVideo ? "video" : "youtube",
      mediaUrl: pv.video_url || "",
      fromPc: true,
    });
    if (pv.chino !== false) loadPcVocab(vid);
    if (!pcData.ready || pv.parcial) pollPc(vid, 4000);
  }

  function pollPc(vid, ms) {
    clearTimeout(state.pollTimer);
    state.pollTimer = setTimeout(() => {
      if (state.activeVideoId === vid) loadFromPc(vid).catch(() => pollPc(vid, 8000));
    }, ms);
  }

  /** El link a la página de donde salió. Los archivos propios no tienen. */
  function showSource(v) {
    const link = $("playerSource").querySelector("a"), site = siteOf(v);
    $("playerSource").hidden = !site;
    link.href = site ? pageUrl(v) : "#";
    link.textContent = site ? t("seeOriginal").replace("{x}", site) : "";
  }

  async function applyLoadedVideo(info) {
    const v = info.video;
    state.playback = {
      video: v,
      ready: info.ready,
      has_en: info.has_en,
      cues: info.cues || [],
      fromPc: Boolean(info.fromPc),
    };

    $("playerTitle").textContent = v.titulo;
    const meta = [channelOf(v), fmtDur(v.duracion), subsFrom(v), fmtSize(v.tamano)].filter(Boolean);
    $("playerSubtitleMeta").textContent = meta.join(" · ");
    showSource(v);

    $("playerView").classList.toggle("otro-idioma", isForeign());
    $("playerView").classList.toggle("sin-original", isForeign() && !state.playback.cues.some((c) => c.zh && c.zh !== cueTranslation(c)));
    if (isForeign()) setSideTab("transcript");

    // Botones de cabecera del reproductor
    const offBtn = $("playerOfflineBtn");
    if (v.on_pc && state.pcOnline) {
      offBtn.style.display = "inline-flex";
      offBtn.textContent = v.has_mp4 ? "📱" : "📥";
      offBtn.classList.toggle("active-toggle", Boolean(v.has_mp4));
    } else {
      offBtn.style.display = "none";
    }
    $("playerSendPcBtn").style.display = (state.pcOnline && !v.on_pc && v.id.length === 11 && pageUrl(v)) ? "inline-flex" : "none";

    const ankiBtn = $("sendAnkiBtn");
    if (v.on_pc && state.pcOnline && !isForeign()) {
      ankiBtn.style.display = "inline-flex";
      if (v.anki_estado === "hecho") ankiBtn.textContent = t("ankiDone");
      else if (v.anki_estado === "pendiente") ankiBtn.textContent = t("ankiPending");
      else ankiBtn.textContent = t("ankiSend");
    } else {
      ankiBtn.style.display = "none";
    }

    if (state.ytFor !== v.id) { // si no, ya lo está mirando: sigue igual aunque la PC termine de bajarlo
      if (info.kind !== "video" || !info.mediaUrl) mountYouTubePlayer(v.id);
      else if (info.fromPc) showPcVideo(v);
      else {
        mountHtmlVideo(info.mediaUrl);
        resume(v.id);
        startPlaying();
      }
    }

    applyStudyPrefs();
    if (state.playback.cues.length) {
      updateActiveCue(true);
    } else {
      const text = info.ready ? t("noSpeech") : t("subsPreparing", `${stateText(v)}${v.progreso ? ` ${v.progreso} %` : ""}`);
      $("cueCounter").textContent = "";
      for (const id of ["stageZh", "ovZh"]) $(id).textContent = id === "ovZh" ? "" : text;
      for (const id of ["stagePy", "stageEs", "ovPy", "ovEs"]) $(id).textContent = "";
      $("videoOverlaySubs").classList.add("empty");
      $("transcriptList").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(text)}</div>`;
    }

    if (info.vocab && info.vocab.ready) {
      state.vocab = info.vocab;
      $("vocabTabCount").textContent = `(${info.vocab.palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    } else if (!info.fromPc && info.cues && info.cues.length && !isForeign()) {
      const dict = await window.ZimuOffline.loadDict("mandarin-dict.json").catch(() => null);
      const palabras = window.ZimuOffline.extractVocabFromCues(info.cues, { hskMax: 6, dict });
      state.vocab = { video_id: v.id, ready: true, total: palabras.length, palabras };
      $("vocabTabCount").textContent = `(${palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    }

    if (state.subLang === "en" && !info.has_en && info.cues && info.cues.length) {
      ensureEnglishReady(v.id);
    }
  }

  async function loadPcVocab(vid) {
    try {
      const data = await nativeCall("fetchPcVocab", vid, state.subLang);
      if (state.activeVideoId !== vid) return;
      state.vocab = data;
      $("vocabTabCount").textContent = data.ready ? `(${data.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } catch {}
  }

  async function ensureEnglishReady(vid) {
    if (!state.playback || !state.playback.cues.length || state.activeVideoId !== vid) return;
    if (state.playback.has_en || state.enLoadingFor === vid) return;
    state.enLoadingFor = vid;
    try {
      if (state.playback.fromPc && state.pcOnline) {
        const res = await nativeCall("fetchPcVideoEn", vid);
        if (state.activeVideoId !== vid || !state.playback) return;
        const arr = res.en || [];
        state.playback.cues.forEach((c, idx) => { c.en = arr[idx] || c.en || ""; });
        state.playback.has_en = arr.some(Boolean);
      } else if (isForeign()) {
        return; // el traductor del celular solo sabe chino
      } else {
        showToast(t("stepModelDl"));
        const zhLines = state.playback.cues.map((c) => c.zh);
        const arr = await nativeCall("translateLines", JSON.stringify(zhLines), "en");
        if (state.activeVideoId !== vid || !state.playback) return;
        if (Array.isArray(arr)) {
          state.playback.cues.forEach((c, idx) => { if (arr[idx]) c.en = arr[idx]; });
          state.playback.has_en = arr.some(Boolean);
          // Persistir la traduccion al ingles en disco
          try {
            const loc = await nativeCall("getLocalVideo", vid);
            await nativeCall(
              "saveLocalVideo",
              JSON.stringify(loc.summary),
              JSON.stringify({ cues: state.playback.cues, has_en: true, vocab: state.vocab })
            );
          } catch {}
        }
      }
      renderCurrentCueBox();
      renderTranscript();
      showToast(t("enReadyToast"));
    } catch {} finally {
      if (state.enLoadingFor === vid) state.enLoadingFor = null;
    }
  }

  function closeVideo() {
    noteSeen({ ya: true });
    sayResumed(0);
    destroyYtPlayer();
    const videoEl = $("videoEl");
    videoEl.pause();
    videoEl.removeAttribute("src");
    videoEl.load();
    clearTimeout(state.pollTimer);
    state.activeVideoId = null;
    state.startPlaying = false;
    state.playback = null;
    state.shown = null;
    sayOverVideo("");
    $("playerView").style.display = "none";
    $("libraryView").style.display = "block";
    refreshAll(true);
  }

  // ---- Renderizado de subtitulos triples y guion ----
  function cueTranslation(c) {
    if (!c) return "";
    if (state.subLang === "en") return c.en || c.es || "";
    return c.es || c.en || "";
  }

  function showPyForMode() {
    return state.mode === "completo" || state.mode === "pinyin";
  }

  function showTransForMode() {
    return state.mode === "completo" || state.mode === "espanol";
  }

  /** Los renglones de una línea, según lo elegido: el grande, el pinyin (en HTML) y el de abajo. */
  function cueLines(c) {
    const tr = cueTranslation(c);
    if (isForeign()) {
      if (state.foreignMode === "original") return [c.zh || tr, "", ""];
      return state.foreignMode === "ambos" && c.zh && tr && tr !== c.zh ? [c.zh, "", tr] : [tr || c.zh, "", ""];
    }
    return [c.zh, showPyForMode() ? c.pyc_html || escapeHtml(c.py) : "", showTransForMode() ? tr : ""];
  }

  function applyStudyPrefs() {
    document.body.classList.toggle("no-tone-colors", !state.toneColors);
    $("toggleColorsBtn").classList.toggle("active-toggle", state.toneColors);
    $("subStage").dataset.size = state.fontSize;

    const showOverlay = state.subPlace === "overlay" || state.subPlace === "both";
    const showBelow = state.subPlace === "below" || state.subPlace === "both";
    const ov = $("videoOverlaySubs");
    ov.style.display = showOverlay ? "block" : "none";
    ov.dataset.size = state.fontSize;
    ov.dataset.pos = state.overlayPos;

    $("stageLines").style.display = showBelow ? "flex" : "none";
    $("subStage").classList.toggle("compact", !showBelow);

    const posBtn = $("overlayPosBtn");
    posBtn.style.display = showOverlay ? "inline-flex" : "none";
    posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");

    document.querySelectorAll("#subPlaceSwitch .seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.subPlace === state.subPlace);
    });
    document.querySelectorAll("#modeBar .mode-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.mode === state.mode);
    });
    document.querySelectorAll("#foreignModeBar .mode-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.foreignMode === state.foreignMode);
    });

    renderCurrentCueBox();
    renderTranscript();
  }

  function findCueIndex(ms) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return -1;
    let lo = 0, hi = cues.length - 1, ans = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (cues[mid].a <= ms) { ans = mid; lo = mid + 1; }
      else hi = mid - 1;
    }
    if (ans >= 0 && ms <= cues[ans].b + 250) return ans;
    return -1;
  }

  function renderCurrentCueBox() {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    const idx = state.activeCueIndex;
    const v = state.playback.video;
    const more = v.parcial ? ` · ${t("writing", v.progreso)}` : "";

    if (idx < 0 || !cues[idx]) {
      $("cueCounter").textContent = t("linesCount", cues.length) + more;
      $("stageZh").textContent = "···";
      $("stagePy").innerHTML = "";
      $("stageEs").textContent = "";
      $("ovZh").textContent = "";
      $("ovPy").innerHTML = "";
      $("ovEs").textContent = "";
      $("videoOverlaySubs").classList.add("empty");
      return;
    }

    const c = cues[idx];
    const [big, pinyin, below] = cueLines(c);
    $("cueCounter").textContent = t("lineOf", idx + 1, cues.length, fmtDur(c.a / 1000) || "0:00") + more;
    for (const where of ["stage", "ov"]) {
      $(`${where}Zh`).textContent = big;
      $(`${where}Py`).innerHTML = pinyin;
      $(`${where}Es`).textContent = below;
    }
    $("videoOverlaySubs").classList.toggle("empty", !big && !below);
  }

  function scrollTranscriptContainerOnly(curEl) {
    const list = $("transcriptList");
    if (!list || !curEl) return;
    const listRect = list.getBoundingClientRect();
    const itemRect = curEl.getBoundingClientRect();
    const delta = (itemRect.top - listRect.top) - (list.clientHeight / 2) + (itemRect.height / 2);
    list.scrollTop = Math.max(0, list.scrollTop + delta);
  }

  function updateActiveCue(force = false) {
    if (!state.playback || !state.playback.cues.length) return;
    const ms = currentPlayMs();
    const idx = findCueIndex(ms);
    if (!force && idx === state.activeCueIndex) return;
    const prev = state.activeCueIndex;
    state.activeCueIndex = idx;
    renderCurrentCueBox();

    if (prev >= 0) {
      const oldEl = document.querySelector(`.cue-item[data-cue="${prev}"]`);
      if (oldEl) oldEl.classList.remove("active");
    }
    if (idx >= 0) {
      const curEl = document.querySelector(`.cue-item[data-cue="${idx}"]`);
      if (curEl) {
        curEl.classList.add("active");
        if ($("autoScrollCheck").checked && $("transcriptTab").style.display !== "none") {
          scrollTranscriptContainerOnly(curEl);
        }
      }
    }
  }

  function stepCue(delta) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    let target = state.activeCueIndex;
    if (target < 0) {
      const ms = currentPlayMs();
      target = cues.findIndex((c) => c.a >= ms);
      if (target < 0) target = cues.length - 1;
      if (delta < 0) target = Math.max(0, target - 1);
    } else {
      target = Math.max(0, Math.min(cues.length - 1, target + delta));
    }
    jumpToMs(cues[target].a, true);
  }

  function renderTranscript() {
    const cues = state.playback && state.playback.cues;
    const list = $("transcriptList");
    if (!cues || !cues.length) {
      list.innerHTML = "";
      return;
    }
    const q = ($("transcriptSearch").value || "").trim().toLowerCase();
    const matched = q
      ? cues.filter((c) => `${c.zh} ${c.py} ${c.es} ${c.en}`.toLowerCase().includes(q))
      : cues;

    if (!matched.length) {
      list.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("noTranscriptMatch"))}</div>`;
      return;
    }

    list.innerHTML = matched.map((c) => {
      const [big, pinyin, below] = cueLines(c);
      return `
        <div class="cue-item ${c.i === state.activeCueIndex ? "active" : ""}" data-cue="${c.i}" data-seek="${c.a}">
          <div class="cue-item-head">
            <span>${fmtDur(c.a / 1000)}</span>
            <button type="button" class="btn-link tiny solo-chino" data-lookup-cue="${c.i}">🔍</button>
          </div>
          <div class="cue-item-zh">${escapeHtml(big)}</div>
          ${pinyin ? `<div class="cue-item-py">${pinyin}</div>` : ""}
          ${below ? `<div class="cue-item-es">${escapeHtml(below)}</div>` : ""}
        </div>
      `;
    }).join("");
  }

  // ---- Diccionario HSK palabra por palabra ----
  function wordMeaningsOrder(item) {
    if (state.subLang === "en") {
      return [item.significado_en || item.significado_es || "", item.significado_en ? (item.significado_es || "") : ""];
    }
    return [item.significado_es || item.significado_en || "", item.significado_es ? (item.significado_en || "") : ""];
  }

  async function inspectText(text) {
    const clean = (text || "").trim();
    if (!clean || clean === "···" || isForeign()) return;
    state.wasPlayingBeforeLookup = isCurrentlyPlaying();
    if (state.wasPlayingBeforeLookup) pausePlayback();

    const panel = $("lookupPanel");
    const body = $("lookupBody");
    panel.style.display = "block";
    body.innerHTML = `<span class="muted small">${escapeHtml(t("analyzing"))}</span>`;

    try {
      let data = null;
      if (state.pcOnline) {
        try { data = await nativeCall("lookupOnPc", clean); } catch {}
      }
      if (!data) {
        const dict = await window.ZimuOffline.loadDict("mandarin-dict.json");
        data = window.ZimuOffline.lookupWordOrChars(clean, dict);
      }
      const hanTokens = ((data && data.tokens) || []).filter((tok) => tok.is_han);
      if (!hanTokens.length) {
        body.innerHTML = `<span class="muted small">${escapeHtml(t("noHanziLine"))}</span>`;
        return;
      }
      body.innerHTML = hanTokens.map((tok) => {
        const [primary, secondary] = wordMeaningsOrder(tok);
        return `
          <div class="word-chip">
            <div class="word-chip-top">
              <span class="word-chip-hz">${escapeHtml(tok.hanzi)}</span>
              ${tok.nivel ? `<span class="hsk-pill">HSK ${tok.nivel >= 7 ? "7-9" : tok.nivel}</span>` : ""}
            </div>
            <div class="word-chip-py">${tok.pinyin_html || escapeHtml(tok.pinyin_plain)}</div>
            ${primary ? `<div class="word-chip-es">${escapeHtml(primary)}</div>` : ""}
            ${secondary ? `<div class="word-chip-en">${escapeHtml(secondary)}</div>` : (!primary ? `<div class="word-chip-en">${escapeHtml(t("noHskEntry"))}</div>` : "")}
          </div>
        `;
      }).join("");
    } catch (err) {
      body.innerHTML = `<span class="muted small">${escapeHtml(String((err && err.message) || err))}</span>`;
    }
  }

  function closeLookup() {
    $("lookupPanel").style.display = "none";
    if (state.wasPlayingBeforeLookup) {
      resumePlayback();
      state.wasPlayingBeforeLookup = false;
    }
  }

  // ---- Vocabulario y Tarjetas HSK ----
  function getFilteredVocab() {
    const all = (state.vocab && state.vocab.palabras) || [];
    if (state.hskFilter === "all") return all;
    const lv = Number(state.hskFilter);
    if (lv >= 4) return all.filter((w) => Number(w.nivel) >= 4);
    return all.filter((w) => Number(w.nivel) === lv);
  }

  function rebuildFlashcardDeck() {
    state.fcDeck = getFilteredVocab().slice();
    state.fcIndex = 0;
    state.fcFlipped = false;
  }

  function vocabContextTrans(w) {
    if (state.subLang === "en") return w.contexto_en || w.contexto_es || "";
    return w.contexto_es || w.contexto_en || "";
  }

  function renderVocab() {
    const listPane = $("vocabListPane");
    const fcPane = $("flashcardPane");
    if (!state.vocab || !state.vocab.ready) {
      listPane.style.display = "flex";
      fcPane.style.display = "none";
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabEmpty"))}</div>`;
      return;
    }
    const words = getFilteredVocab();
    if (state.vocabView === "flashcards") {
      listPane.style.display = "none";
      fcPane.style.display = "flex";
      renderFlashcard();
      return;
    }
    fcPane.style.display = "none";
    listPane.style.display = "flex";
    if (!words.length) {
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabEmpty"))}</div>`;
      return;
    }
    listPane.innerHTML = words.map((w) => {
      const [primary, secondary] = wordMeaningsOrder(w);
      return `
        <div class="vocab-card">
          <div class="vocab-card-top">
            <div>
              <span class="vocab-hanzi">${escapeHtml(w.hanzi)}</span>
              <span class="vocab-py">${w.pinyin_html}</span>
            </div>
            <span class="hsk-pill">HSK ${w.nivel >= 7 ? "7-9" : w.nivel}</span>
          </div>
          <div class="vocab-es">${escapeHtml(primary)}</div>
          ${secondary ? `<div class="vocab-en">${escapeHtml(secondary)}</div>` : ""}
          <div class="vocab-ctx">
            <div>${w.contexto_zh_html}</div>
            <div class="vocab-ctx-foot">
              <span class="muted small">${escapeHtml(vocabContextTrans(w))}</span>
              <button type="button" class="btn btn-subtle btn-xs" data-jump-ms="${w.tiempo_ms}">▶ ${escapeHtml(w.tiempo_str)}</button>
            </div>
          </div>
        </div>
      `;
    }).join("");
  }

  function currentFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    return remaining.length ? remaining[state.fcIndex % remaining.length] : null;
  }

  function renderFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    const total = state.fcDeck.length;
    const knownCount = total - remaining.length;
    $("fcProgressText").textContent = t("fcProgress", knownCount, total, remaining.length);
    if (!total) {
      $("fcHsk").textContent = "";
      $("fcHanzi").textContent = t("fcNoCards");
      $("fcCtxZh").textContent = t("fcTryOther");
      $("fcBack").style.display = "none";
      return;
    }
    if (!remaining.length) {
      $("fcHsk").textContent = t("fcDoneBadge");
      $("fcHanzi").textContent = "太棒了！";
      $("fcCtxZh").textContent = t("fcDoneDesc");
      $("fcBack").style.display = "none";
      return;
    }
    if (state.fcIndex >= remaining.length) state.fcIndex = 0;
    const w = remaining[state.fcIndex];
    const [primary, secondary] = wordMeaningsOrder(w);
    $("fcHsk").textContent = `HSK ${w.nivel >= 7 ? "7-9" : w.nivel}`;
    $("fcHanzi").textContent = w.hanzi;
    $("fcCtxZh").innerHTML = w.contexto_zh_html;
    $("fcPinyin").innerHTML = w.pinyin_html;
    $("fcMeaningPrimary").textContent = primary;
    $("fcMeaningSecondary").textContent = secondary;
    $("fcCtxPy").innerHTML = w.contexto_py_html;
    $("fcCtxTrans").textContent = vocabContextTrans(w);
    $("fcBack").style.display = state.fcFlipped ? "block" : "none";
    $("fcJumpBtn").dataset.jumpMs = String(w.tiempo_ms);
    $("fcJumpBtn").textContent = t("listenScene", w.tiempo_str);
  }

  function setSideTab(tab) {
    document.querySelectorAll(".side-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    $("transcriptTab").style.display = tab === "transcript" ? "flex" : "none";
    $("vocabTab").style.display = tab === "vocab" ? "flex" : "none";
  }

  // ---- Guardar copia offline desde PC ----
  async function toggleSaveOffline(vid) {
    if (state.savingOfflineIds.has(vid)) return;
    const item = getUnifiedVideos().find((v) => v.id === vid);
    if (item && item.has_mp4) {
      await nativeCall("deleteLocalVideo", vid, true);
      showToast(t("removedOfflineToast"));
      await refreshAll(true);
      if (state.activeVideoId === vid && state.playback) {
        state.playback.video.has_mp4 = false;
        $("playerOfflineBtn").textContent = "📥";
        $("playerOfflineBtn").classList.remove("active-toggle");
      }
      return;
    }
    const progress = (p) => { state.savingOfflineIds.set(vid, p); renderLibrary(); };
    progress(2);
    try {
      const { video } = await nativeCall("fetchPcVideo", vid, "es");
      const least = state.activeVideoId === vid && state.shown ? state.shown.cual : 0;
      const { cual } = await playable(video, least, progress, () => true); // sin conexión tiene que poder verse
      await nativeCall("downloadPcOffline", vid, cual);
      showToast(t("savedOfflineToast"));
      await refreshAll(true);
      if (state.activeVideoId === vid && state.playback) {
        state.playback.video.has_mp4 = true;
        $("playerOfflineBtn").textContent = "📱";
        $("playerOfflineBtn").classList.add("active-toggle");
      }
    } catch (err) {
      const why = (err && err.message) || "Error al guardar sin conexión";
      showToast(why === "lugar" ? t("copyNoRoom") : why === "error" ? t("copyFailed") : why);
    } finally {
      state.savingOfflineIds.delete(vid);
      renderLibrary();
    }
  }

  // ---- Modal de ajustes (YouTube + PC) ----
  function openSettingsModal() {
    refreshEnvSync();
    $("pcAutoSyncCheck").checked = !(state.env.pc && state.env.pc.auto_sync_pc === false);
    $("pcModalStatus").style.display = "none";
    renderUse();
    renderStatusPills();
    if (window.ZimuAndroid && window.ZimuAndroid.lookForUpdate) window.ZimuAndroid.lookForUpdate();
    $("settingsModal").style.display = "flex";
  }

  /** El aviso de que alguien la usa (Uso.kt). Si la PC no avisa, el celular tampoco. */
  function renderUse() {
    const pcSays = state.env.avisa_uso_pc !== false;
    $("useCheck").checked = pcSays && Boolean(state.env.avisa_uso);
    $("useCheck").disabled = !pcSays;
    $("useHelp").textContent = t(pcSays ? "useHelp" : "useHelpPc");
  }

  async function pairPcFromQr(qrValue) {
    const st = $("pcModalStatus");
    const scanBtn = $("scanQrBtn");
    $("settingsModal").style.display = "flex";
    st.style.display = "block";
    st.textContent = t("pcConnectingQr");
    if (scanBtn) scanBtn.disabled = true;
    try {
      const autoSync = $("pcAutoSyncCheck").checked;
      const res = await nativeCall("pairWithQr", qrValue, autoSync);
      if (res && res.connected && res.overview) {
        state.pcOnline = true;
        state.pcOverview = res.overview;
        const pcN = (res.overview.videos || []).length;
        const pushedN = (res.queued_on_pc || []).length;
        $("settingsModal").style.display = "none";
        st.style.display = "none";
        showToast(t("syncedToast", pcN, pushedN));
        refreshEnvSync();
        const stuck = window.ZimuEnlaces.buscar(state.pendingRetryUrl);
        await (stuck.length ? addOnPc(stuck) : refreshAll(true));
      } else {
        st.textContent = "No pude conectar con tu PC.";
      }
    } catch (err) {
      st.textContent = (err && err.message) || "No pude conectar con tu PC.";
    } finally {
      if (scanBtn) scanBtn.disabled = false;
    }
  }

  // ---- Eventos desde Kotlin ----
  window.__zimuEvent = (name, payload) => {
    if (name === "shared_link" && payload && payload.text) {
      if (state.activeVideoId) closeVideo();
      searchOrAdd(payload.text);
    } else if (name === "open_search") { // el código QR de la tele
      $("settingsModal").style.display = "none";
      if (state.activeVideoId) closeVideo();
      finder.cerrar();
      showHint(linkedPc() ? "" : t("searchForTv"));
      window.scrollTo(0, 0);
      $("urlInput").focus();
    } else if (name === "copied_text" && payload && payload.text) {
      offerCopied(payload.text);
    } else if (name === "yt_login_result") {
      refreshEnvSync();
      renderStatusPills();
      if (payload && payload.logged_in) {
        $("ytLoginBanner").style.display = "none";
        showToast(t("ytLoggedInToast"));
        if (state.pendingRetryUrl) {
          const retry = state.pendingRetryUrl;
          state.pendingRetryUrl = "";
          addVideoFrom(retry);
        }
      }
    } else if (name === "translate_progress" && payload) {
      if (state.busyExtracting) {
        if (payload.stage === "model") {
          setExtractProgress(t("stepModelDl"), 55);
        } else {
          const fn = payload.lang === "en" ? "stepTranslatingEn" : "stepTranslatingEs";
          setExtractProgress(t(fn, payload.pct || 60), Math.min(98, 55 + Math.round((payload.pct || 0) * 0.43)));
        }
      }
    } else if (name === "offline_dl_progress" && payload && payload.id) {
      state.savingOfflineIds.set(payload.id, Number(payload.pct || 0));
      if (!state.activeVideoId) renderLibrary();
    } else if (name === "qr_scanned" && payload && payload.value) {
      pairPcFromQr(payload.value);
    } else if (name === "qr_error" && payload && payload.message) {
      showToast(payload.message);
    } else if (name === "update_state") {
      const wasCopying = moving;
      renderUpdate();
      if (wasCopying && !moving) refreshAll(true); // ya está lo que se trajo de la app de antes
    }
  };

  // Boton Atras de Android
  window.__zimuHandleBack = () => {
    if ($("settingsModal").style.display !== "none") {
      $("settingsModal").style.display = "none";
      return true;
    }
    if ($("lookupPanel").style.display !== "none") {
      closeLookup();
      return true;
    }
    if (state.activeVideoId) {
      closeVideo();
      return true;
    }
    return finder.cerrar();
  };

  function bindEvents() {
    $("brandBtn").addEventListener("click", () => { if (state.activeVideoId) closeVideo(); });
    $("backToLibBtn").addEventListener("click", closeVideo);
    $("openSettingsBtn").addEventListener("click", openSettingsModal);
    $("statusPillBtn").addEventListener("click", openSettingsModal);

    document.querySelectorAll("[data-lang-btn]").forEach((b) => b.addEventListener("click", () => setUiLanguage(state.uiLang === "en" ? "es" : "en")));
    document.querySelectorAll("[data-theme-btn]").forEach((b) => b.addEventListener("click", () => window.ZimuTema.cambiar()));
    $("subLangBtn").addEventListener("click", () => setSubLanguage(state.subLang === "en" ? "es" : "en"));

    $("pasteBtn").addEventListener("click", async () => {
      try {
        const text = (await navigator.clipboard.readText()).trim();
        const links = window.ZimuEnlaces.buscar(text).filter((l) => !l.no);
        $("urlInput").value = links.length ? links.map((l) => l.url).join(" ") : text;
        nameSubmit();
        showHint("");
      } catch {
        $("urlInput").focus();
        showToast(t("pasteManualToast"));
      }
    });

    $("addForm").addEventListener("submit", (e) => {
      e.preventDefault();
      searchOrAdd($("urlInput").value);
    });
    $("urlInput").addEventListener("input", () => { nameSubmit(); finder.escribiendo($("urlInput").value); });
    $("copiedAddBtn").addEventListener("click", () => addVideoFrom(copied.map((l) => l.url).join(" ")));
    $("copiedCloseBtn").addEventListener("click", () => closeCopied());

    for (const btn of [$("updateBtn"), $("settingsUpdateBtn")]) btn.addEventListener("click", () => {
      const act = btn.dataset.act;
      keepSettings(); // si es para pasarse a la app nueva, se lleva también lo último que cambió
      if (act) window.ZimuAndroid[act]();
      else window.ZimuAndroid.openExternalUrl(DOWNLOAD_PAGE);
    });
    $("updateLaterBtn").addEventListener("click", () => {
      localStorage.setItem("zimu_update_later", $("updateLaterBtn").dataset.key);
      renderUpdate();
    });

    $("waitDropBtn").addEventListener("click", () => {
      keepNotes(notes().filter((n) => n.sent));
      showHint("");
    });
    $("linkPcBannerBtn").addEventListener("click", () => $("scanQrBtn").click());
    $("ytLoginBannerBtn").addEventListener("click", () => {
      window.ZimuAndroid && window.ZimuAndroid.openYouTubeLogin();
    });
    $("ytLoginBtn").addEventListener("click", () => {
      window.ZimuAndroid && window.ZimuAndroid.openYouTubeLogin();
    });
    $("ytLogoutBtn").addEventListener("click", async () => {
      await nativeCall("logoutYouTube");
      refreshEnvSync();
      renderStatusPills();
      showToast(t("ytLoggedOutToast"));
    });

    $("scanQrBtn").addEventListener("click", () => {
      window.ZimuAndroid && window.ZimuAndroid.scanQrForPc();
    });

    $("pcSyncNowBtn").addEventListener("click", () => refreshAll(false));
    $("syncNowQuickBtn").addEventListener("click", () => refreshAll(false));
    $("pcAutoSyncCheck").addEventListener("change", (e) => {
      window.ZimuAndroid && window.ZimuAndroid.setAutoSyncPc(Boolean(e.target.checked));
    });
    $("useCheck").addEventListener("change", (e) => {
      window.ZimuAndroid && window.ZimuAndroid.setReportsUse(Boolean(e.target.checked));
    });
    $("pcDisconnectBtn").addEventListener("click", async () => {
      await nativeCall("disconnectPc");
      state.pcOnline = false;
      state.pcOverview = null;
      $("pcModalStatus").style.display = "none";
      showToast(t("pcDisconnectedToast"));
      await refreshAll(true);
    });

    $("statusFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.filter = chip.dataset.filter;
      document.querySelectorAll("#statusFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      renderLibrary();
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderLibrary();
    });

    $("videoGrid").addEventListener("click", async (e) => {
      const openBtn = e.target.closest("[data-open-video]");
      if (openBtn) { openVideo(openBtn.dataset.openVideo, "transcript", true); return; }

      const vocabBtn = e.target.closest("[data-open-vocab]");
      if (vocabBtn) { openVideo(vocabBtn.dataset.openVocab, "vocab"); return; }

      const offBtn = e.target.closest("[data-toggle-offline]");
      if (offBtn) { toggleSaveOffline(offBtn.dataset.toggleOffline); return; }

      const sendPcBtn = e.target.closest("[data-send-pc]");
      if (sendPcBtn) {
        const vid = sendPcBtn.dataset.sendPc;
        try {
          const item = getUnifiedVideos().find((v) => v.id === vid) || { id: vid };
          await nativeCall("sendVideoToPc", pageUrl(item), "Full HD 1080p (MP4 - Recomendado)");
          showToast(t("sentToPcToast"));
          refreshAll(true);
        } catch (err) {
          showToast((err && err.message) || "Error");
        }
        return;
      }

      const delBtn = e.target.closest("[data-delete-video]");
      if (delBtn) {
        const vid = delBtn.dataset.deleteVideo;
        const item = getUnifiedVideos().find((v) => v.id === vid);
        if (!item) return;
        const msg = item.on_pc && state.pcOnline ? t("confirmDeletePc") : t("confirmDeleteLocal");
        if (!confirm(msg)) return;
        try {
          if (item.on_local) await nativeCall("deleteLocalVideo", vid, false);
          if (item.on_pc && state.pcOnline) await nativeCall("deleteOnPc", vid);
          showToast(t("deletedToast"));
          await refreshAll(true);
        } catch (err) {
          showToast((err && err.message) || "Error");
        }
      }
    });

    // Controles del reproductor
    const videoEl = $("videoEl");
    videoEl.addEventListener("timeupdate", () => { updateActiveCue(false); noteSeen(); });
    videoEl.addEventListener("pause", () => noteSeen({ ya: true }));
    videoEl.addEventListener("ended", () => noteSeen({ fin: true }));
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) noteSeen({ ya: true });
      else if (!isCurrentlyPlaying()) refreshAll(true);
    });
    $("startOverBtn").addEventListener("click", () => {
      Vistos.deNuevo(state.activeVideoId, state.pcOnline ? sendSeen : null);
      sayResumed(0);
      jumpToMs(0);
    });
    $("continueList").addEventListener("click", (e) => {
      const open = e.target.closest("[data-open-video]"), forget = e.target.closest("[data-forget-video]");
      if (open) openVideo(open.dataset.openVideo, "transcript", true);
      if (!forget) return;
      Vistos.deNuevo(forget.dataset.forgetVideo, state.pcOnline ? sendSeen : null);
      renderLibrary();
    });
    // En pausa, y un rato después de tocar o mover el mouse, el video muestra sus controles: los subtítulos suben para que no los tapen
    const shellEl = $("videoShell");
    let controlsTimer = 0;
    const hideControls = () => { if (!videoEl.paused) shellEl.classList.remove("con-controles"); };
    const showControls = () => {
      shellEl.classList.add("con-controles");
      clearTimeout(controlsTimer);
      controlsTimer = setTimeout(hideControls, 3200);
    };
    ["loadstart", "pause", "play"].forEach((x) => videoEl.addEventListener(x, showControls));
    ["pointermove", "pointerdown"].forEach((x) => shellEl.addEventListener(x, showControls));
    shellEl.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") hideControls(); });
    videoEl.addEventListener("seeked", () => updateActiveCue(true));

    $("stageZh").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
    });
    $("ovZh").addEventListener("click", (e) => {
      e.stopPropagation();
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
    });
    $("inspectCurrentBtn").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (cues && state.activeCueIndex >= 0) inspectText(cues[state.activeCueIndex].zh);
      else showToast(t("playToInspectToast"));
    });
    $("closeLookupBtn").addEventListener("click", closeLookup);

    $("modeBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".mode-btn");
      if (!btn) return;
      state.mode = btn.dataset.mode;
      localStorage.setItem("zimu_mode", state.mode);
      applyStudyPrefs();
    });

    $("foreignModeBar").addEventListener("click", (e) => {
      const btn = e.target.closest(".mode-btn");
      if (!btn) return;
      state.foreignMode = btn.dataset.foreignMode;
      localStorage.setItem("zimu_foreign_mode", state.foreignMode);
      applyStudyPrefs();
    });
    videoEl.addEventListener("error", () => { // este celular no lo entiende: se prueba con una copia
      const v = state.playback && state.playback.video;
      if (!v || !state.shown || !videoEl.getAttribute("src") || ![3, 4].includes((videoEl.error || {}).code)) return;
      const next = Formatos.siguiente(v.formato, state.shown.cual);
      if (next) showPcVideo(v, next);
      else sayOverVideo(t("copyFailed"));
    });

    $("prevCueBtn").addEventListener("click", () => stepCue(-1));
    $("nextCueBtn").addEventListener("click", () => stepCue(1));
    $("repeatCueBtn").addEventListener("click", () => {
      const cues = state.playback && state.playback.cues;
      if (!cues || !cues.length) return;
      const idx = state.activeCueIndex >= 0 ? state.activeCueIndex : 0;
      jumpToMs(cues[idx].a, true);
    });

    $("speedSelect").addEventListener("change", (e) => {
      const r = Number(e.target.value) || 1;
      if (state.activeModeKind === "youtube") {
        try { state.ytPlayer && state.ytPlayer.setPlaybackRate(r); } catch {}
      } else {
        videoEl.playbackRate = r;
      }
    });

    const sizes = ["sm", "md", "lg"];
    $("fontDownBtn").addEventListener("click", () => {
      state.fontSize = sizes[Math.max(0, sizes.indexOf(state.fontSize) - 1)];
      localStorage.setItem("zimu_size", state.fontSize);
      applyStudyPrefs();
    });
    $("fontUpBtn").addEventListener("click", () => {
      state.fontSize = sizes[Math.min(sizes.length - 1, sizes.indexOf(state.fontSize) + 1)];
      localStorage.setItem("zimu_size", state.fontSize);
      applyStudyPrefs();
    });
    $("toggleColorsBtn").addEventListener("click", () => {
      state.toneColors = !state.toneColors;
      localStorage.setItem("zimu_colors", state.toneColors ? "1" : "0");
      applyStudyPrefs();
    });
    $("subPlaceSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-sub-place]");
      if (!btn) return;
      state.subPlace = btn.dataset.subPlace;
      localStorage.setItem("zimu_sub_place", state.subPlace);
      applyStudyPrefs();
    });
    $("overlayPosBtn").addEventListener("click", () => {
      state.overlayPos = state.overlayPos === "top" ? "bottom" : "top";
      localStorage.setItem("zimu_overlay_pos", state.overlayPos);
      applyStudyPrefs();
    });
    $("fullscreenBtn").addEventListener("click", () => {
      const shell = $("videoShell");
      if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
      else if (shell.requestFullscreen) shell.requestFullscreen().catch(() => {});
    });

    $("playerOfflineBtn").addEventListener("click", () => {
      if (state.activeVideoId) toggleSaveOffline(state.activeVideoId);
    });
    $("playerSendPcBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const item = getUnifiedVideos().find((v) => v.id === state.activeVideoId) || { id: state.activeVideoId };
        await nativeCall("sendVideoToPc", pageUrl(item), "Full HD 1080p (MP4 - Recomendado)");
        showToast(t("sentToPcToast"));
        $("playerSendPcBtn").style.display = "none";
      } catch (err) {
        showToast((err && err.message) || "Error");
      }
    });
    $("fallbackSendPcBtn").addEventListener("click", () => $("playerSendPcBtn").click());
    $("playerSource").addEventListener("click", (e) => {
      e.preventDefault();
      $("videoEl").pause();
      try { state.ytPlayer && state.ytPlayer.pauseVideo(); } catch {}
      window.ZimuAndroid.openExternalUrl($("playerSource").querySelector("a").href);
    });
    $("fallbackOpenYtBtn").addEventListener("click", () => {
      if (state.activeVideoId && window.ZimuAndroid) {
        window.ZimuAndroid.openExternalUrl(`https://www.youtube.com/watch?v=${state.activeVideoId}`);
      }
    });
    $("sendAnkiBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const res = await nativeCall("sendToAnki", state.activeVideoId);
        showToast((res && res.mensaje) || t("ankiSentToast"));
        $("sendAnkiBtn").textContent = t("ankiPending");
      } catch (err) {
        showToast((err && err.message) || "Error");
      }
    });

    // Guion y tarjetas
    document.querySelectorAll(".side-tab").forEach((btn) => {
      btn.addEventListener("click", () => setSideTab(btn.dataset.tab));
    });
    $("transcriptSearch").addEventListener("input", renderTranscript);
    $("transcriptList").addEventListener("click", (e) => {
      const look = e.target.closest("[data-lookup-cue]");
      if (look) {
        e.stopPropagation();
        const c = state.playback && state.playback.cues[Number(look.dataset.lookupCue)];
        if (c) inspectText(c.zh);
        return;
      }
      const item = e.target.closest(".cue-item");
      if (item) jumpToMs(Number(item.dataset.seek), true);
    });

    $("hskFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.hskFilter = chip.dataset.hsk;
      document.querySelectorAll("#hskFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      rebuildFlashcardDeck();
      renderVocab();
    });
    $("vocabViewSwitch").addEventListener("click", (e) => {
      const btn = e.target.closest(".seg-btn");
      if (!btn) return;
      state.vocabView = btn.dataset.view;
      document.querySelectorAll("#vocabViewSwitch .seg-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderVocab();
    });
    $("vocabListPane").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-jump-ms]");
      if (btn) {
        jumpToMs(Number(btn.dataset.jumpMs), true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });
    $("flashcardBox").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcFlipped = !state.fcFlipped;
      renderFlashcard();
    });
    $("fcJumpBtn").addEventListener("click", () => {
      jumpToMs(Number($("fcJumpBtn").dataset.jumpMs || 0), true);
    });
    $("fcAgainBtn").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcIndex += 1;
      state.fcFlipped = false;
      renderFlashcard();
    });
    $("fcKnowBtn").addEventListener("click", () => {
      const w = currentFlashcard();
      if (!w) return;
      state.fcKnown.add(w.hanzi);
      state.fcFlipped = false;
      renderFlashcard();
    });
    $("fcResetBtn").addEventListener("click", () => {
      state.fcKnown.clear();
      state.fcIndex = 0;
      state.fcFlipped = false;
      renderFlashcard();
    });

    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => { $(btn.dataset.closeModal).style.display = "none"; });
    });
    document.querySelectorAll(".modal-bg").forEach((bg) => {
      bg.addEventListener("click", (e) => { if (e.target === bg) bg.style.display = "none"; });
    });
  }

  async function init() {
    refreshEnvSync();
    bindEvents();
    applyUiLanguage();
    applyStudyPrefs();
    await refreshAll(true);
    setInterval(() => {
      if (!isCurrentlyPlaying() && !document.hidden && state.env.pc && state.env.pc.pc_url) {
        refreshAll(true);
      }
    }, 15000);
  }

  init();
})();
