(() => {
  "use strict";

  const I18N = {
    es: {
      tagline: "Aprendé chino mirando videos",
      brandTitle: "Volver al inicio",
      langTitle: "Cambiar a inglés",
      themeTitle: "Colores claros u oscuros",
      transBtn: (x) => `Traducción: ${x}`,
      dlAddonOnly: "● Modo básico",
      dlAddonOnlyShort: "● Básico",
      dlAddonOnlyTitle: "Las descargas en alta calidad están apagadas. Se prenden en Configuración > Videos, en Zimu Stream de tu PC.",
      heroTitle: "¿Qué querés mirar?",
      heroDesc: "Buscá videos hablados en chino o pegá un link, y miralos con subtítulos en chino, pinyin y español.",
      addLocal: "📁 Agregar un video de esta PC",
      urlPlaceholder: "Buscá un video o pegá su link...",
      sitesSummary: (a, n) => `Sirven ${a} y ${n} sitios más`,
      copiedOne: (s) => `Copiaste un link de ${s}`,
      copiedMany: (n) => `Copiaste ${n} links`,
      copiedAdd: "Agregar",
      copiedClose: "No agregar",
      alreadyThere: "Ese video ya está en tu biblioteca.",
      paste: "Pegar",
      q1080: "1080p HD (Recomendado)",
      q720: "720p (más liviano)",
      qMax: "Máxima (hasta 4K)",
      addVideo: "+ Agregar video",
      search: "Buscar",
      filterOffline: "📱 Sin conexión",
      offlinePill: "📱 Sin conexión",
      offlineBannerText: "Modo sin conexión: podés ver los videos que guardaste en este dispositivo.",
      savedOfflineBadge: "📱 Sin conexión",
      saveOfflineBtn: "📥 Guardar para ver sin conexión",
      savingOfflinePct: (p) => `Guardando sin conexión (${p}%)...`,
      removeOfflineBtn: "✓ Guardado sin conexión (Quitar copia local)",
      savedOfflineToast: "Video guardado para ver sin conexión",
      removedOfflineToast: "Copia local eliminada",
      saveOfflineTip: "Guardar en este dispositivo para ver sin conexión",
      dlSecOffline: "Guardar en este dispositivo (sin conexión)",
      downloadingPc: "Descargando en tu PC",
      cancel: "Cancelar",
      techDetails: "Ver detalles",
      queueTitle: "En cola para descargar",
      remove: "Quitar",
      yourVideos: "Tus videos",
      continueTitle: "Seguir viendo",
      timeLeft: (x) => `${x === "1 min" ? "Falta" : "Faltan"} ${x}`,
      forgetTip: "Sacar de «Seguir viendo»",
      resumedAt: (x) => `Seguís desde ${x}`,
      startOver: "Ver desde el principio",
      filterAll: "Todos",
      filterReady: "Listos",
      filterWorking: "En proceso",
      searchPlaceholder: "Buscar por título o canal...",
      emptyNoVideos: "Todavía no hay videos. Buscá uno arriba, o pegá su link, para empezar.",
      emptyNoMatch: "No encontré videos con ese filtro.",
      statusReady: "✓ Listo",
      statusError: "Error",
      preparing: "Preparando...",
      watchBtn: "▶ Mirar",
      cardsBtn: "🃏 Tarjetas",
      dlTooltip: "Descargar MP4, SRT o Anki",
      delTooltip: "Quitar de la lista (no borra archivos de tu carpeta)",
      confirmDelete: "¿Quito este video de la lista? Si es un archivo tuyo, no se borra de tu PC.",
      deletedToast: "Video quitado de la lista",
      backToLib: "← Biblioteca",
      loadingVideo: "Cargando video...",
      downloadBtn: "⬇ Descargar",
      ankiDone: "✓ En tu Anki",
      ankiPending: "⏳ Anki pendiente",
      ankiSend: "⚡ Mi Anki",
      ankiSentToast: "Anotado para agregar a tu Anki",
      videoMissing: "Este video todavía se está bajando o no tiene archivo local disponible.",
      inspectWords: "🔍 Ver palabras",
      playPrompt: "▶ Dale play al video para ver los subtítulos",
      lookupTitle: "Desglose de palabras (HSK)",
      closeBtn: "Cerrar ✕",
      analyzing: "Analizando palabras...",
      noHanziLine: "Esta línea no tiene caracteres chinos.",
      noHskEntry: "Sin entrada HSK",
      lookupErr: "No pude analizar la frase",
      modeFull: "Completo",
      modeNoTrans: "Sin traducción",
      modeNoPinyin: "Sin pinyin",
      modeHanzi: "Solo chino",
      prevCue: "⏮ Anterior",
      repeatCue: "↺ Repetir",
      nextCue: "Siguiente ⏭",
      colorsBtn: "Colores",
      placeBelow: "Debajo",
      placeOverlay: "Sobre video",
      placeBoth: "Ambos",
      posBottom: "⬇ Abajo",
      posTop: "⬆ Arriba",
      posBtnTitle: "Mover los subtítulos arriba o abajo sobre el video",
      fullscreenShort: "Completa",
      fullscreenTitle: "Pantalla completa con subtítulos",
      shortcutsHint: "Atajos en PC: Espacio pausa · R repetir frase · A / D frase anterior/siguiente · 1, 2, 3… cambiar modo",
      tabTranscript: "📝 Guion",
      tabVocab: "🃏 Tarjetas HSK",
      transcriptSearch: "Buscar en el guion...",
      followVideo: "Seguir",
      loadingTranscript: "Cargando guion...",
      loadingVocab: "Cargando palabras HSK...",
      loadingEn: "Preparando subtítulos en inglés...",
      enReadyToast: "Subtítulos en inglés listos",
      noTranscriptMatch: "No hay líneas que coincidan con esa búsqueda.",
      subsPreparing: (st) => `Preparando subtítulos (${st})...`,
      subsWait: "Se actualiza solo apenas terminen.",
      subsPolling: (st) => `Estado actual: ${st}. Revisando cada 4 segundos...`,
      linesCount: (n) => `${n} líneas`,
      writing: (p) => `escribiendo los subtítulos: ${p} %`,
      noSpeech: "En este video nadie habla.",
      subsFrom: { autor: "Subtítulos del autor", adentro: "Subtítulos del archivo", archivo: "Tu archivo de subtítulos", internet: "Subtítulos de internet, a tiempo", escuchado: "Escritos escuchando el video" },
      fromPc: "Video de tu PC",
      seeOriginal: "Ver el original en {x} ↗",
      copying: (p) => `Este video no se puede ver acá tal como está. Le preparo una copia: ${p} %`,
      copyNoRoom: "No queda lugar en el disco de tu PC para preparar este video.",
      copyFailed: "No pude mostrar este video.",
      modeTrans: "Solo traducción",
      modeBoth: "Original y traducción",
      modeOriginal: "Solo original",
      lineOf: (i, n, t) => `Línea ${i} de ${n} · ${t}`,
      viewList: "Lista",
      viewReview: "Repasar",
      quickApkg: "⬇ Mazo Anki (.apkg)",
      vocabWait: "Las tarjetas HSK aparecen apenas terminen de prepararse los subtítulos.",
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
      dlModalTitle: "Descargar archivos",
      dlSecVideo: "1. Video completo",
      dlMp4Btn: "⬇ Descargar video (.mp4)",
      dlSecSrt: "2. Subtítulos (.srt)",
      dlSrtColors: "Con colores por tono en el pinyin",
      dlSrtFull: "Completo (3 líneas)",
      dlSrtHanzi: "中文 solo",
      dlSecApkg: "3. Tarjetas para Anki (.apkg)",
      upToHsk2: "Hasta HSK 2",
      upToHsk3: "Hasta HSK 3",
      upToHsk4: "Hasta HSK 4",
      upToHsk6: "Hasta HSK 6 (todas)",
      dlApkgBtn: "⬇ Descargar mazo Anki (.apkg)",
      pasteManualToast: "Mantené presionado y tocá Pegar",
      pasteFirstToast: "Escribí qué querés mirar, o pegá un link",
      dlStartedToast: "¡Descarga iniciada en tu PC!",
      improveBtn: "⬆ Bajar en HD",
      improveTip: "Este video está en {q}p y se ve borroso. Lo baja de nuevo en hasta 1080p y conserva los subtítulos.",
      dlRobot: "YouTube pide confirmar que no sos un robot",
      dlRobotHelp: (folder) => `YouTube no dejó bajar el video. Bajalo en 1080p con el programa que uses y guardalo en la carpeta ${folder} de tu PC: reemplaza solo al que tenías y conserva los subtítulos.`,
      queuedToast: "Video agregado a la cola",
      cancellingToast: "Cancelando descarga...",
      playToInspectToast: "Reproducí el video hasta una línea con subtítulos",
      loginDesc: "Ingresá tu clave personal para acceder a tu biblioteca.",
      loginPlaceholder: "Clave personal...",
      loginQrHint: "Para entrar desde el celular, escaneá el código QR que muestra la ventana de Zimu Stream en tu PC.",
      loginRemember: "Recordar en este dispositivo",
      loginBtn: "Entrar",
      logoutBtn: "Salir",
      loggedOutToast: "Sesión cerrada",
      stateMap: { "en cola": "En cola", "descargando": "Bajando", "subtitulos": "Subtítulos", "listo": "Listo", "error": "Error" },
    },
    en: {
      tagline: "Learn Chinese by watching videos",
      brandTitle: "Back to home",
      langTitle: "Switch to Spanish",
      themeTitle: "Light or dark colors",
      transBtn: (x) => `Translation: ${x}`,
      dlAddonOnly: "● Basic mode",
      dlAddonOnlyShort: "● Basic",
      dlAddonOnlyTitle: "High quality downloads are off. Turn them on in Settings > Videos, in Zimu Stream on your PC.",
      heroTitle: "What do you want to watch?",
      heroDesc: "Search for videos spoken in Chinese or paste a link, and watch them with Chinese, pinyin and English subtitles.",
      addLocal: "📁 Add a video from this PC",
      urlPlaceholder: "Search for a video or paste its link...",
      sitesSummary: (a, n) => `Works with ${a} and ${n} more sites`,
      copiedOne: (s) => `You copied a link from ${s}`,
      copiedMany: (n) => `You copied ${n} links`,
      copiedAdd: "Add",
      copiedClose: "Don't add",
      alreadyThere: "That video is already in your library.",
      paste: "Paste",
      q1080: "1080p HD (Recommended)",
      q720: "720p (lighter)",
      qMax: "Best available (up to 4K)",
      addVideo: "+ Add video",
      search: "Search",
      filterOffline: "📱 Offline",
      offlinePill: "📱 Offline mode",
      offlineBannerText: "Offline mode: watch the videos you saved on this device.",
      savedOfflineBadge: "📱 Offline",
      saveOfflineBtn: "📥 Save for offline viewing",
      savingOfflinePct: (p) => `Saving offline (${p}%)...`,
      removeOfflineBtn: "✓ Saved offline (Remove local copy)",
      savedOfflineToast: "Video saved for offline viewing",
      removedOfflineToast: "Local copy removed",
      saveOfflineTip: "Save on this device for offline viewing",
      dlSecOffline: "Save on this device (offline)",
      downloadingPc: "Downloading on your PC",
      cancel: "Cancel",
      techDetails: "Details",
      queueTitle: "Download queue",
      remove: "Remove",
      yourVideos: "Your videos",
      continueTitle: "Continue watching",
      timeLeft: (x) => `${x} left`,
      forgetTip: "Remove from “Continue watching”",
      resumedAt: (x) => `Resuming at ${x}`,
      startOver: "Watch from the beginning",
      filterAll: "All",
      filterReady: "Ready",
      filterWorking: "Processing",
      searchPlaceholder: "Search by title or channel...",
      emptyNoVideos: "No videos yet. Search for one above, or paste its link, to get started.",
      emptyNoMatch: "No videos match this filter.",
      statusReady: "✓ Ready",
      statusError: "Error",
      preparing: "Preparing...",
      watchBtn: "▶ Watch",
      cardsBtn: "🃏 Cards",
      dlTooltip: "Download MP4, SRT or Anki deck",
      delTooltip: "Remove from list (never deletes files from your folder)",
      confirmDelete: "Remove this video from the list? If it's a file of yours, it won't be deleted from your PC.",
      deletedToast: "Video removed from list",
      backToLib: "← Library",
      loadingVideo: "Loading video...",
      downloadBtn: "⬇ Download",
      ankiDone: "✓ In your Anki",
      ankiPending: "⏳ Anki pending",
      ankiSend: "⚡ My Anki",
      ankiSentToast: "Queued to add to your Anki",
      videoMissing: "This video is still downloading or has no local file yet.",
      inspectWords: "🔍 Break down words",
      playPrompt: "▶ Press play to see the subtitles",
      lookupTitle: "Word breakdown (HSK)",
      closeBtn: "Close ✕",
      analyzing: "Analyzing words...",
      noHanziLine: "This line has no Chinese characters.",
      noHskEntry: "Not in HSK list",
      lookupErr: "Could not analyze line",
      modeFull: "Full (3 lines)",
      modeNoTrans: "No translation",
      modeNoPinyin: "No pinyin",
      modeHanzi: "Chinese only",
      prevCue: "⏮ Prev",
      repeatCue: "↺ Repeat",
      nextCue: "Next ⏭",
      colorsBtn: "Colors",
      placeBelow: "Below",
      placeOverlay: "On video",
      placeBoth: "Both",
      posBottom: "⬇ Bottom",
      posTop: "⬆ Top",
      posBtnTitle: "Move overlay subtitles to top or bottom of video",
      fullscreenShort: "Fullscreen",
      fullscreenTitle: "Fullscreen with subtitles",
      shortcutsHint: "PC shortcuts: Space pause · R repeat line · A / D prev/next line · 1, 2, 3… switch mode",
      tabTranscript: "📝 Transcript",
      tabVocab: "🃏 HSK Cards",
      transcriptSearch: "Search transcript...",
      followVideo: "Follow",
      loadingTranscript: "Loading transcript...",
      loadingVocab: "Loading HSK words...",
      loadingEn: "Preparing English subtitles...",
      enReadyToast: "English subtitles ready",
      noTranscriptMatch: "No lines match your search.",
      subsPreparing: (st) => `Preparing subtitles (${st})...`,
      subsWait: "Updates automatically once ready.",
      subsPolling: (st) => `Current status: ${st}. Checking every 4 seconds...`,
      linesCount: (n) => `${n} lines`,
      writing: (p) => `writing the subtitles: ${p}%`,
      noSpeech: "Nobody speaks in this video.",
      subsFrom: { autor: "Author's subtitles", adentro: "Subtitles from the file", archivo: "Your subtitle file", internet: "Internet subtitles, on time", escuchado: "Written by listening to the video" },
      fromPc: "Video from your PC",
      seeOriginal: "See the original on {x} ↗",
      copying: (p) => `This video can't play here as it is. Making a copy that can: ${p}%`,
      copyNoRoom: "There isn't enough disk space on your PC to prepare this video.",
      copyFailed: "I couldn't play this video.",
      modeTrans: "Translation only",
      modeBoth: "Original and translation",
      modeOriginal: "Original only",
      lineOf: (i, n, t) => `Line ${i} of ${n} · ${t}`,
      viewList: "List",
      viewReview: "Study",
      quickApkg: "⬇ Anki deck (.apkg)",
      vocabWait: "HSK flashcards will appear as soon as subtitles finish.",
      vocabEmpty: "No words from this HSK level in this video.",
      resetDeck: "Reset deck",
      tapToFlip: "Tap to reveal answer",
      reviewLater: "Study again",
      iKnowIt: "✓ I know it",
      listenScene: (t) => `▶ Play scene (${t})`,
      fcProgress: (k, t, r) => `${k} / ${t} learned · ${r} left`,
      fcNoCards: "No cards",
      fcTryOther: "Try selecting another HSK level filter.",
      fcDoneBadge: "All done!",
      fcDoneDesc: "You reviewed every word in this filter.",
      dlModalTitle: "Download files",
      dlSecVideo: "1. Full video",
      dlMp4Btn: "⬇ Download video (.mp4)",
      dlSecSrt: "2. Subtitles (.srt)",
      dlSrtColors: "With tone-colored pinyin",
      dlSrtFull: "Full (3 lines)",
      dlSrtHanzi: "中文 only",
      dlSecApkg: "3. Anki flashcards (.apkg)",
      upToHsk2: "Up to HSK 2",
      upToHsk3: "Up to HSK 3",
      upToHsk4: "Up to HSK 4",
      upToHsk6: "Up to HSK 6 (all)",
      dlApkgBtn: "⬇ Download Anki deck (.apkg)",
      pastedToast: "Link pasted",
      pasteManualToast: "Long-press the box and tap Paste",
      pasteFirstToast: "Type what you want to watch, or paste a link",
      dlStartedToast: "Download started on your PC!",
      improveBtn: "⬆ Get it in HD",
      improveTip: "This video is {q}p and looks blurry. Downloads it again in up to 1080p and keeps the subtitles.",
      dlRobot: "YouTube asks to confirm you're not a robot",
      dlRobotHelp: (folder) => `YouTube didn't allow the download. Get the video in 1080p with the program you use and save it in the ${folder} folder on your PC: it replaces the old one by itself and keeps the subtitles.`,
      queuedToast: "Video added to queue",
      cancellingToast: "Cancelling download...",
      playToInspectToast: "Play the video to a line with subtitles",
      loginDesc: "Enter your personal access key to open your library.",
      loginPlaceholder: "Personal key...",
      loginQrHint: "To open it on your phone, scan the QR code shown in the Zimu Stream window on your PC.",
      loginRemember: "Remember this device",
      loginBtn: "Sign in",
      logoutBtn: "Log out",
      loggedOutToast: "Signed out",
      stateMap: { "en cola": "Queued", "descargando": "Downloading", "subtitulos": "Subtitles", "listo": "Ready", "error": "Error" },
      dlMap: { queued: "Queued", running: "Downloading", done: "Done", error: "Error", cancelled: "Cancelled" },
    },
  };

  const state = {
    uiLang: localStorage.getItem("zimu_ui_lang") === "en" ? "en" : "es",
    subLang: localStorage.getItem("zimu_sub_lang") === "en" ? "en" : "es",
    dlLang: localStorage.getItem("zimu_sub_lang") === "en" ? "en" : "es",
    overview: null,
    serverOnline: true,
    offlineSummaries: [],
    offlineMap: new Map(),
    savingOfflineIds: new Map(),
    activeObjectUrl: null,
    activeIsOffline: false,
    auth: { active: false, authenticated: true, via: "open", is_remote: false },
    filterStatus: "all",
    search: "",
    activeVideoId: null,
    playback: null,
    enLoadingFor: null,
    activeCueIndex: -1,
    mode: localStorage.getItem("zimu_mode") || "completo",
    foreignMode: localStorage.getItem("zimu_foreign_mode") || "trad", // en los videos que no están en chino
    shown: null, // {cual}: la copia que se está mostrando, o 0 si es el video tal como está
    resumedAt: 0, // en qué segundo arrancó, si no fue desde el principio
    toneColors: localStorage.getItem("zimu_colors") !== "0",
    fontSize: localStorage.getItem("zimu_size") || "md",
    subPlace: localStorage.getItem("zimu_sub_place") || "overlay",
    overlayPos: localStorage.getItem("zimu_overlay_pos") === "top" ? "top" : "bottom",
    vocab: null,
    hskFilter: "all",
    vocabView: "list",
    fcDeck: [],
    fcIndex: 0,
    fcKnown: new Set(),
    fcFlipped: false,
    pollTimer: null,
    playerPollTimer: null,
    downloadModalVideo: null,
    wasPlayingBeforeLookup: false,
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
  const siteOf = (v) => (window.ZimuEnlaces.reconocer(v.url || "") || {}).nombre || ""; // de dónde viene: YouTube, Bilibili…
  const subsFrom = (v) => (v.subs_de === undefined ? v.origen_chino : t("subsFrom")[v.subs_de]) || "";

  let toastTimer = null;
  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2800);
  }

  let answer = () => {};
  function closeModal(el, yes = false) {
    el.style.display = "none";
    if (el.id === "askModal") answer(yes);
  }
  function ask(text, yes) {
    $("askText").textContent = text;
    $("askYesBtn").textContent = yes;
    $("askModal").style.display = "flex";
    $("askYesBtn").focus();
    return new Promise((resolve) => { answer = resolve; });
  }

  async function apiGet(url) {
    const r = await fetch(url, { cache: "no-store" });
    const data = await r.json();
    if (r.status === 401 && data.auth_required) {
      showLoginScreen(data.con_clave);
      throw new Error(data.error || "Requiere clave");
    }
    if (!r.ok) throw new Error(data.error || `Error ${r.status}`);
    return data;
  }

  async function apiPost(url, body) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body || {}),
    });
    const data = await r.json();
    if (r.status === 401 && data.auth_required) {
      showLoginScreen(data.con_clave);
      throw new Error(data.error || "Requiere clave");
    }
    if (!r.ok) throw new Error(data.error || `Error ${r.status}`);
    return data;
  }

  function showLoginScreen(conClave = state.auth.con_clave) {
    state.auth.authenticated = false;
    $("loginForm").style.display = $("loginPwdDesc").style.display = conClave ? "" : "none";
    $("loginView").style.display = "flex";
    $("appTopbar").style.display = "none";
    $("appMain").style.display = "none";
    $("loginError").style.display = "none";
    if (conClave) setTimeout(() => { $("loginPasswordInput").focus(); }, 50);
  }

  function showAppShell() {
    $("loginView").style.display = "none";
    $("appTopbar").style.display = "block";
    $("appMain").style.display = "block";
    $("logoutBtn").style.display = (state.auth.active && state.auth.via === "cookie") ? "inline-flex" : "none";
  }

  // ==================== IDIOMA DE INTERFAZ Y SUBTÍTULOS ====================
  function applyUiLanguage() {
    document.documentElement.lang = state.uiLang;
    renderSites();

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      el.title = t(el.dataset.i18nTitle);
    });
    document.querySelectorAll("[data-lang-now]").forEach((el) => { el.textContent = state.uiLang.toUpperCase(); });
    $("subLangBtn").textContent = t("transBtn", state.subLang.toUpperCase());
    $("dlLangSelect").value = state.dlLang;
    const posBtn = $("overlayPosBtn");
    if (posBtn) posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");

    if (state.overview) {
      renderTopbar(state.overview);
      renderDownloader(state.overview.downloader);
      renderLibrary(state.overview.videos || []);
      ajustes.mostrar(state.overview);
    } else if (!state.serverOnline) {
      renderOfflineState();
    }
    if (state.activeVideoId && state.playback) {
      updateAnkiBtnLabel(state.playback.video);
      renderCurrentCueBox();
      renderTranscript();
      renderVocab();
    } else {
      $("stageZh").textContent = t("playPrompt");
    }
    updateDownloadLinks();
    nameSubmit();
    finder.repintar();
  }

  function setUiLanguage(lang) {
    state.uiLang = lang === "en" ? "en" : "es";
    state.subLang = state.uiLang;
    state.dlLang = state.uiLang;
    localStorage.setItem("zimu_ui_lang", state.uiLang);
    localStorage.setItem("zimu_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishLoaded(state.activeVideoId);
    }
  }

  function setSubLanguage(lang) {
    state.subLang = lang === "en" ? "en" : "es";
    state.dlLang = state.subLang;
    localStorage.setItem("zimu_sub_lang", state.subLang);
    applyUiLanguage();
    if (state.activeVideoId && state.subLang === "en") {
      ensureEnglishLoaded(state.activeVideoId);
    }
  }

  function cueTranslation(c) {
    if (!c) return "";
    if (state.subLang === "en") return c.en || c.es || "";
    return c.es || c.en || "";
  }

  async function ensureEnglishLoaded(vid) {
    if (!state.playback || !state.playback.ready || state.activeVideoId !== vid) return;
    if (state.playback.has_en || state.enLoadingFor === vid) return;
    state.enLoadingFor = vid;
    showToast(t("loadingEn"));
    try {
      const res = await apiGet(`/api/web/video/${encodeURIComponent(vid)}/en`);
      if (state.activeVideoId !== vid || !state.playback) return;
      const enArr = res.en || [];
      const srcArr = res.src || [];
      state.playback.cues.forEach((c, idx) => {
        c.en = enArr[idx] || "";
        c.en_src = srcArr[idx] || "";
      });
      state.playback.has_en = enArr.some(Boolean);
      renderCurrentCueBox();
      renderTranscript();
      loadVocabData(vid);
      showToast(t("enReadyToast"));
    } catch (err) {
      showToast(err.message);
    } finally {
      if (state.enLoadingFor === vid) state.enLoadingFor = null;
    }
  }

  // ==================== LINKS DE VIDEOS ====================
  // Sirve un link pelado o el mensaje entero que copia una app al compartir: en la caja queda solo el link
  function cleanUrlInput() {
    const links = window.ZimuEnlaces.buscar($("urlInput").value).filter((l) => !l.no);
    if (links.length) $("urlInput").value = links.map((l) => l.url).join(" ");
    $("addHint").style.display = "none";
    nameSubmit();
  }

  // El mismo lugar sirve para las dos cosas: el botón dice qué va a hacer con lo que está escrito
  function nameSubmit() {
    $("addSubmitBtn").textContent = t(window.ZimuEnlaces.hayLink($("urlInput").value) ? "addVideo" : "search");
  }

  const finder = window.ZimuBuscador.crear({
    lugar: $("foundBox"),
    idioma: () => state.uiLang,
    pedir: (sitio, q, pagina, todos) => apiGet(`/api/web/buscar?${new URLSearchParams({ sitio, q, pagina, lang: state.uiLang, idiomas: todos ? "todos" : "" })}`),
    async agregar(v) {
      try {
        const res = await apiPost("/api/web/add", { url: v.url, quality: $("qualitySelect").value, idioma: state.uiLang });
        if (res.tip) showHint(res.tip);
        loadOverview();
        return true;
      } catch (err) {
        showToast(err.message);
        return false;
      }
    },
    ver(v) {
      const mine = ((state.overview || {}).videos || []).find((o) => o.id === v.id);
      if (mine && (mine.has_video || mine.has_subs)) openVideo(v.id, "transcript", true);
      else finder.cerrar(); // todavía se está preparando: ahí se ve cómo va
    },
    abrir: (url) => window.open(url, "_blank", "noopener"),
    alCambiar(texto) {
      $("libraryView").classList.toggle("buscando", Boolean(texto));
      $("urlInput").value = texto;
      nameSubmit();
    },
  });

  function showHint(text) {
    $("addHint").textContent = text;
    $("addHint").style.display = text ? "block" : "none";
  }

  async function addVideos(text) {
    const btns = [$("addSubmitBtn"), $("copiedAddBtn")];
    btns.forEach((b) => { b.disabled = true; });
    showHint("");
    try {
      const res = await apiPost("/api/web/add", { url: text, quality: $("qualitySelect").value, idioma: state.uiLang });
      $("urlInput").value = "";
      nameSubmit();
      finder.cerrar();
      closeCopied(window.ZimuEnlaces.buscar(text));
      if (!(res.added || []).length) showHint(t("alreadyThere"));
      else {
        showHint(res.tip || "");
        showToast(t(res.via === "descargador" ? "dlStartedToast" : "queuedToast"));
      }
      await loadOverview();
    } catch (err) {
      showHint(err.message);
    } finally {
      btns.forEach((b) => { b.disabled = false; });
    }
  }

  // Lo que se copio en otro lado: se ofrece una sola vez, y nunca se agrega solo
  let copied = [];
  const copiedSeen = () => { try { return JSON.parse(localStorage.getItem("zimu_copied")) || []; } catch { return []; } };
  function offerCopied(text) {
    const seen = new Set([...copiedSeen(), ...((state.overview || {}).videos || []).map((v) => v.url)]);
    const links = window.ZimuEnlaces.buscar(text).filter((l) => !l.no && !seen.has(l.url));
    if (!links.length) return false;
    copied = links;
    const title = links.length === 1 ? window.ZimuEnlaces.titulo(text) : "";
    $("copiedText").textContent = (links.length === 1 ? t("copiedOne", links[0].nombre) : t("copiedMany", links.length)) + (title ? `: ${title}` : "");
    $("copiedBox").style.display = "flex";
    return true;
  }
  function closeCopied(links = copied) {
    localStorage.setItem("zimu_copied", JSON.stringify([...copiedSeen(), ...links.map((l) => l.url)].slice(-40)));
    if (copied.every((c) => copiedSeen().includes(c.url))) $("copiedBox").style.display = "none";
  }
  window.zimuCopiado = offerCopied; // lo llama la ventana de la PC

  window.zimuArchivos = async (files) => { // y este, con los videos que elegiste en la PC
    try {
      const res = await apiPost("/api/web/local/add", { archivos: files });
      showHint(res.added.length ? "" : t("alreadyThere"));
      if (res.added.length) showToast(t("queuedToast"));
      await loadOverview();
    } catch (err) {
      showHint(err.message);
    }
  };

  function renderSites() {
    const names = window.ZimuEnlaces.nombres;
    $("sitesSummary").textContent = t("sitesSummary", names.slice(0, 3).join(", "), names.length - 3);
    $("sitesList").textContent = names.join(" · ");
  }

  // ==================== BOVEDA OFFLINE + OVERVIEW UNIFICADO ====================
  async function refreshOfflineSummaries() {
    if (!window.ZimuOffline) return;
    try {
      const list = await window.ZimuOffline.dbListSummaries();
      state.offlineSummaries = list;
      state.offlineMap = new Map(list.map((x) => [x.id, x]));
    } catch {
      state.offlineSummaries = [];
      state.offlineMap = new Map();
    }
  }

  function mergeUnifiedVideos(serverVideos) {
    const out = [];
    const seen = new Set();
    for (const v of serverVideos || []) {
      seen.add(v.id);
      const off = state.offlineMap.get(v.id);
      out.push({
        ...v,
        saved_offline: Boolean(off),
        local_only: false,
      });
    }
    for (const off of state.offlineSummaries || []) {
      if (seen.has(off.id)) continue;
      out.push({
        id: off.id,
        titulo: off.titulo,
        canal: off.canal || "",
        duracion: off.duracion || 0,
        tamano: off.tamano || 0,
        estado: "listo",
        estado_texto: "Listo",
        has_video: off.has_video,
        has_subs: off.has_subs,
        thumb_url: off.thumb_data_url || "/youtube/icono-192.png?v=2",
        url: off.url,
        origen_chino: t("savedOfflineBadge"),
        saved_offline: true,
        local_only: true,
        source: off.source,
      });
    }
    return out;
  }

  function renderOfflineState() {
    const pill = $("dlStatusPill");
    pill.style.display = "";
    pill.textContent = t("offlinePill");
    pill.className = "pill pill-blue";
    pill.title = t("offlineBannerText");
    const banner = $("offlineBanner");
    if (banner) {
      banner.textContent = t("offlineBannerText");
      banner.style.display = "block";
    }
    $("dlActiveCard").style.display = "none";
    $("dlQueueCard").style.display = "none";
    $("dlHistoryStrip").style.display = "none";
    renderLibrary([]);
  }

  async function loadOverview() {
    await refreshOfflineSummaries();
    try {
      const data = await apiGet("/api/web/overview");
      state.serverOnline = true;
      state.overview = data;
      if (!localStorage.getItem("zimu_ui_lang") && data.idioma_traduccion !== state.uiLang) setUiLanguage(data.idioma_traduccion); // la primera vez
      const banner = $("offlineBanner");
      if (banner) banner.style.display = "none";
      renderTopbar(data);
      renderDownloader(data.downloader);
      followOthers(Vistos.juntar(data.videos, sendSeen));
      renderLibrary(data.videos || []);
      ajustes.mostrar(data);
    } catch (err) {
      if (err && String(err.message || "").includes("Requiere clave")) return;
      state.serverOnline = false;
      renderOfflineState();
    }
  }

  function renderTopbar(data) { // si todo anda, no hace falta decir nada
    const pill = $("dlStatusPill");
    pill.style.display = data.downloader && data.downloader.available ? "none" : "";
    pill.textContent = t(window.innerWidth <= 600 ? "dlAddonOnlyShort" : "dlAddonOnly");
    pill.className = "pill pill-amber";
    pill.title = t("dlAddonOnlyTitle");
  }

  function renderDownloader(dl) {
    const activeCard = $("dlActiveCard");
    const queueCard = $("dlQueueCard");
    const historyStrip = $("dlHistoryStrip");

    if (!dl || !dl.available) {
      activeCard.style.display = "none";
      queueCard.style.display = "none";
      historyStrip.style.display = "none";
      return;
    }

    if (dl.current) {
      activeCard.style.display = "block";
      $("dlActiveStatus").textContent = dlText(dl.current);
      $("dlActiveMeta").textContent = (dl.current.title || dl.current.url) + " → " + (dl.current.output_dir || "");
      const pct = Math.max(4, Math.min(100, Number(dl.current.progress || 0)));
      $("dlProgressFill").style.width = `${pct}%`;
      const logBox = $("dlLogBox");
      logBox.textContent = (dl.current.logs || []).join("\n");
      logBox.scrollTop = logBox.scrollHeight;
    } else {
      activeCard.style.display = "none";
    }

    if (dl.queue && dl.queue.length > 0) {
      queueCard.style.display = "block";
      $("dlQueueList").innerHTML = dl.queue.map((q) => `
        <div class="queue-row">
          <div class="grow" style="min-width:0; word-break:break-word;">${escapeHtml(q.title || q.url)}</div>
          <button type="button" class="btn btn-ghost btn-xs" data-remove-queue="${escapeHtml(q.id)}">${escapeHtml(t("remove"))}</button>
        </div>
      `).join("");
    } else {
      queueCard.style.display = "none";
    }

    const recent = (dl.history || []).slice(0, 3);
    if (recent.length > 0) {
      historyStrip.style.display = "flex";
      const robot = (h) => h.status === "error" && /not a bot/i.test(h.error || "");
      historyStrip.innerHTML = recent.map((h) => {
        const cls = h.status === "done"
          ? (h.video_quality && h.video_quality.low_res ? "pill-amber" : "pill-green")
          : (h.status === "error" ? "pill-red" : "pill-muted");
        const label = robot(h) ? t("dlRobot") : dlText(h);
        return `<div class="history-pill"><strong class="pill ${cls}">${escapeHtml(label)}</strong><span title="${escapeHtml(h.title || h.url)}">${escapeHtml(h.title || h.url)}</span></div>`;
      }).join("") + (robot(recent[0]) ? `<div class="history-help">${escapeHtml(t("dlRobotHelp", (state.overview || {}).local_folder || "Videos"))}</div>` : "");
    } else {
      historyStrip.style.display = "none";
    }
  }

  /** Cómo va una descarga: el descargador lo dice solo en español. */
  function dlText(d) {
    if (state.uiLang === "es") return d.status_text || t("preparing");
    const q = d.video_quality || {};
    return t("dlMap")[d.status] + (d.status === "running" && d.progress ? ` ${Math.round(d.progress)}%` : "") + (d.status === "done" && q.tag ? ` · ${q.tag}${q.low_res ? " (low quality)" : ""}` : "");
  }

  function localizedState(estado, fallback) {
    const map = I18N[state.uiLang].stateMap || {};
    return map[estado] || fallback || estado;
  }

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

  function renderLibrary(serverVideos) {
    const videos = mergeUnifiedVideos(serverVideos);
    renderContinue(state.search || state.filterStatus !== "all" ? [] : Vistos.empezados(videos.filter((v) => v.has_video)).slice(0, 8));
    $("videoCount").textContent = String(videos.length);
    const q = state.search.trim().toLowerCase();
    const filtered = videos.filter((v) => {
      if (state.filterStatus === "ready" && v.estado !== "listo") return false;
      if (state.filterStatus === "offline" && !v.saved_offline) return false;
      if (state.filterStatus === "working" && v.estado === "listo") return false;
      if (q) {
        const hay = `${v.titulo} ${siteOf(v)} ${channelOf(v)} ${subsFrom(v)}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const grid = $("videoGrid");
    if (filtered.length === 0) {
      grid.innerHTML = `<div class="empty-box">${escapeHtml(videos.length === 0 ? t("emptyNoVideos") : t("emptyNoMatch"))}</div>`;
      return;
    }

    grid.innerHTML = filtered.map((v) => {
      const statusPill = v.estado === "listo" ? "" : v.estado === "error" // si ya se puede mirar, no hace falta decirlo
        ? `<span class="pill pill-red thumb-status">${escapeHtml(t("statusError"))}</span>`
        : `<span class="pill pill-blue thumb-status">${escapeHtml(localizedState(v.estado, v.estado_texto) + (v.progreso ? ` ${v.progreso}%` : ""))}</span>`;
      const offlineBadge = v.saved_offline
        ? `<span class="pill pill-blue thumb-offline-pill">${escapeHtml(t("savedOfflineBadge"))}</span>`
        : "";
      const dur = fmtDur(v.duracion);
      const size = fmtSize(v.tamano);
      const metaParts = [channelOf(v), size, subsFrom(v)].filter(Boolean);
      const canWatch = v.has_video || v.has_subs;
      const savingPct = state.savingOfflineIds.get(v.id);
      const offlineBtnHtml = (!v.local_only && state.serverOnline && v.estado === "listo" && canWatch)
        ? (savingPct !== undefined
          ? `<button type="button" class="btn btn-subtle btn-sm" disabled>${savingPct}%</button>`
          : (v.saved_offline
            ? `<button type="button" class="btn btn-subtle btn-sm active-toggle" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("removeOfflineBtn"))}">📱</button>`
            : `<button type="button" class="btn btn-subtle btn-sm no-pc" data-toggle-offline="${escapeHtml(v.id)}" title="${escapeHtml(t("saveOfflineTip"))}">📥</button>`))
        : "";
      return `
        <article class="video-card">
          <div class="thumb-wrap" data-open-video="${escapeHtml(v.id)}">
            ${v.thumb_url ? `<img src="${escapeHtml(v.thumb_url)}" alt="" loading="lazy">` : `<div class="thumb-none">🎬</div>`}
            ${statusPill}
            ${offlineBadge}
            ${dur ? `<span class="thumb-dur">${escapeHtml(dur)}</span>` : ""}
            ${seenBar(v.id)}
            <div class="thumb-play"><div class="thumb-play-circle">▶</div></div>
          </div>
          <div class="video-card-body">
            <div class="video-card-title" data-open-video="${escapeHtml(v.id)}">${escapeHtml(v.titulo)}</div>
            <div class="video-card-meta">${siteOf(v) ? `<b>${escapeHtml(siteOf(v))}</b> · ` : ""}${escapeHtml(metaParts.join(" · ") || t("preparing"))}</div>
            ${v.error ? `<div class="video-card-err">${escapeHtml(v.error)}</div>` : ""}
            ${v.mejorable && state.serverOnline ? `<div class="video-card-low"><span class="pill pill-amber">${v.calidad}p</span><button type="button" class="btn btn-subtle btn-sm" data-improve="${escapeHtml(v.id)}" title="${escapeHtml(t("improveTip").replace("{q}", v.calidad))}">${escapeHtml(t("improveBtn"))}</button></div>` : ""}
            <div class="video-card-actions">
              <button type="button" class="btn btn-primary btn-sm" data-open-video="${escapeHtml(v.id)}" ${canWatch ? "" : "disabled"}>${escapeHtml(t("watchBtn"))}</button>
              ${v.chino === false ? "" : `<button type="button" class="btn btn-subtle btn-sm" data-open-vocab="${escapeHtml(v.id)}" ${v.has_subs ? "" : "disabled"}>${escapeHtml(t("cardsBtn"))}</button>`}
              ${offlineBtnHtml}
              <button type="button" class="btn btn-subtle btn-sm" data-dl-video="${escapeHtml(v.id)}" ${canWatch ? "" : "disabled"} title="${escapeHtml(t("dlTooltip"))}">⬇</button>
              <button type="button" class="btn btn-ghost btn-sm" data-delete-video="${escapeHtml(v.id)}" data-local-only="${v.local_only ? "1" : "0"}" title="${escapeHtml(t("delTooltip"))}">🗑</button>
            </div>
          </div>
        </article>
      `;
    }).join("");
  }

  // ==================== REPRODUCTOR Y SUBTÍTULOS TRIPLES ====================
  function updateAnkiBtnLabel(v) {
    const ankiBtn = $("sendAnkiBtn");
    if (v && v.anki_estado === "hecho") ankiBtn.textContent = t("ankiDone");
    else if (v && v.anki_estado === "pendiente") ankiBtn.textContent = t("ankiPending");
    else ankiBtn.textContent = t("ankiSend");
  }

  /** `watch`: tocó para mirarlo, así que arranca solo (si ya tiene subtítulos). */
  async function openVideo(vid, initialTab = "transcript", watch = false) {
    ajustes.cerrar();
    state.activeVideoId = vid;
    state.startPlaying = watch;
    state.playback = null;
    state.shown = null;
    state.enLoadingFor = null;
    state.activeCueIndex = -1;
    state.vocab = null;
    state.fcKnown = new Set();
    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    $("playerTitle").textContent = t("loadingVideo");
    $("playerSubtitleMeta").textContent = "";
    $("playerSource").hidden = true;
    $("transcriptList").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("loadingTranscript"))}</div>`;
    $("vocabListPane").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("loadingVocab"))}</div>`;
    $("vocabTabCount").textContent = "";

    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });
    history.replaceState(null, "", `#video/${vid}`);

    await loadVideoData(vid);
    loadVocabData(vid);
  }

  function closeVideo() {
    const videoEl = $("videoEl");
    noteSeen({ ya: true });
    sayResumed(0);
    videoEl.pause();
    videoEl.removeAttribute("src");
    videoEl.load();
    if (state.activeObjectUrl) {
      URL.revokeObjectURL(state.activeObjectUrl);
      state.activeObjectUrl = null;
    }
    state.activeIsOffline = false;
    clearTimeout(state.playerPollTimer);
    state.activeVideoId = null;
    state.startPlaying = false;
    state.playback = null;
    state.shown = null;
    $("playerView").style.display = "none";
    $("libraryView").style.display = "block";
    history.replaceState(null, "", window.location.pathname);
    loadOverview();
  }

  /** Un video que no está en chino: sin pinyin, palabras ni tarjetas, y se elige entre la traducción y lo que se dice. */
  const isForeign = () => Boolean(state.playback && state.playback.video.chino === false);

  const sendSeen = (vistos) => apiPost("/api/web/vistos", { vistos });

  /** Anota por dónde va, para seguir desde ahí en cualquier aparato (vistos.js). */
  function noteSeen(how) {
    const v = state.playback && state.playback.video, videoEl = $("videoEl");
    if (!v || !videoEl.getAttribute("src")) return;
    const tell = state.serverOnline && !String(v.id).startsWith("loc_");
    Vistos.anotar(v.id, videoEl.currentTime * 1000, videoEl.duration * 1000, { ...how, enviar: tell ? sendSeen : null });
    if (state.resumedAt && Math.abs(videoEl.currentTime - state.resumedAt) > 30) sayResumed(0);
  }

  /** Mientras estaba en pausa lo siguió en otro aparato: va hasta ahí. */
  function followOthers(ids) {
    const videoEl = $("videoEl"), at = Vistos.desde(state.activeVideoId) / 1000;
    if (!at || !ids.includes(state.activeVideoId) || !videoEl.paused || !videoEl.getAttribute("src")) return;
    videoEl.currentTime = at;
    sayResumed(at);
  }

  /** Lo pone en pantalla. Si este equipo no lo puede mostrar como está, la PC le prepara una copia (formatos.js). */
  async function showVideo(v, atLeast = 0) {
    const videoEl = $("videoEl"), missing = $("videoMissingState");
    const waiting = () => state.activeVideoId === v.id;
    const say = (text) => {
      missing.style.display = text ? "grid" : "none";
      missing.querySelector("p").textContent = text;
    };
    if (!v.has_video || !v.video_url) return say(t("videoMissing"));
    if (state.shown && atLeast <= state.shown.cual) return; // ya está, o se está preparando
    state.shown = { cual: atLeast };
    try {
      const { url, cual } = state.activeIsOffline ? { url: v.video_url, cual: 0 }
        : await Formatos.direccion(v, atLeast, (how, path) => (how === "POST" ? apiPost(path, {}) : apiGet(path)), (p) => waiting() && say(t("copying", p)), waiting);
      if (!waiting() || !url) return;
      state.shown = { cual };
      say("");
      const at = atLeast ? videoEl.currentTime || 0 : Vistos.desde(v.id) / 1000;
      videoEl.src = url;
      if (at) videoEl.currentTime = at;
      if (!atLeast) sayResumed(at);
      if (state.startPlaying && (state.playback.ready || state.playback.cues.length)) videoEl.play().catch(() => {});
      state.startPlaying = false;
    } catch (err) {
      if (waiting()) say(t(err.message === "lugar" ? "copyNoRoom" : "copyFailed"));
    }
  }

  /** El link a la página de donde salió. Los archivos propios no tienen. */
  function showSource(v) {
    const link = $("playerSource").querySelector("a"), site = siteOf(v);
    $("playerSource").hidden = !site;
    link.href = site ? v.url : "#";
    link.textContent = site ? t("seeOriginal").replace("{x}", site) : "";
  }

  function applyPlaybackRecord(data) {
    state.playback = data;
    const v = data.video;
    $("playerTitle").textContent = v.titulo;
    const meta = [channelOf(v), fmtDur(v.duracion), subsFrom(v), fmtSize(v.tamano)].filter(Boolean);
    $("playerSubtitleMeta").textContent = meta.join(" · ");
    showSource(v);
    updateAnkiBtnLabel(v);
    $("playerView").classList.toggle("otro-idioma", isForeign());
    $("playerView").classList.toggle("sin-original", isForeign() && !data.cues.some((c) => c.zh && c.zh !== cueTranslation(c)));
    if (isForeign()) setSideTab("transcript");
    $("sendAnkiBtn").style.display = (state.serverOnline && !state.activeIsOffline && !String(v.id || "").startsWith("loc_")) ? "inline-flex" : "none";

    const shell = $("videoShell");
    if (v.text_only) {
      shell.style.display = "none";
      $("subPlaceSwitch").style.display = "none";
      $("overlayPosBtn").style.display = "none";
      $("fullscreenBtn").style.display = "none";
      $("subStage").classList.remove("compact");
      $("stageLines").style.display = "flex";
    } else {
      shell.style.display = "block";
      $("subPlaceSwitch").style.display = "inline-flex";
      $("fullscreenBtn").style.display = "inline-flex";
      showVideo(v);
    }

    if (data.ready && data.cues.length > 0) {
      if (v.text_only) state.activeCueIndex = 0;
      renderTranscript();
      updateActiveCue(true);
    } else {
      const stLabel = localizedState(v.estado, v.estado_texto) + (v.progreso ? ` ${v.progreso} %` : "");
      $("cueCounter").textContent = "";
      $("stageZh").textContent = data.ready ? t("noSpeech") : t("subsPreparing", stLabel);
      $("stagePy").textContent = "";
      $("stageEs").textContent = data.ready ? "" : t("subsWait");
      $("transcriptList").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(data.ready ? t("noSpeech") : t("subsPolling", stLabel))}</div>`;
    }
    if ((!data.ready || v.parcial) && state.serverOnline && !state.activeIsOffline) {
      clearTimeout(state.playerPollTimer);
      state.playerPollTimer = setTimeout(() => {
        if (state.activeVideoId === v.id) {
          loadVideoData(v.id);
          loadVocabData(v.id);
        }
      }, 4000);
    }
  }

  async function openOfflineRecord(rec, initialTab = "transcript") {
    if (state.activeObjectUrl) {
      URL.revokeObjectURL(state.activeObjectUrl);
      state.activeObjectUrl = null;
    }
    state.activeVideoId = rec.id;
    state.activeIsOffline = true;
    state.playback = null;
    state.shown = null;
    state.enLoadingFor = null;
    state.activeCueIndex = rec.video_blob ? -1 : 0;
    if (rec.chino !== false) window.ZimuOffline.refreshReading(rec, await window.ZimuOffline.loadDict("/app/mandarin-dict.json?v=3").catch(() => null));
    if (state.activeVideoId !== rec.id) return;
    state.vocab = rec.vocab || null;
    state.fcKnown = new Set();

    $("libraryView").style.display = "none";
    $("playerView").style.display = "block";
    $("lookupPanel").style.display = "none";
    setSideTab(initialTab);
    window.scrollTo({ top: 0, behavior: "instant" });

    let blobUrl = "";
    if (rec.video_blob) {
      blobUrl = URL.createObjectURL(rec.video_blob);
      state.activeObjectUrl = blobUrl;
    }
    const data = {
      ready: Boolean(rec.cues && rec.cues.length),
      has_en: Boolean(rec.has_en),
      cues: rec.cues || [],
      video: {
        id: rec.id,
        titulo: rec.titulo,
        canal: rec.canal || "",
        url: rec.url,
        duracion: rec.duracion || 0,
        tamano: rec.tamano || (rec.video_blob ? rec.video_blob.size : 0),
        estado: "listo",
        has_video: Boolean(blobUrl),
        has_subs: Boolean(rec.cues && rec.cues.length),
        video_url: blobUrl,
        origen_chino: t("savedOfflineBadge"),
        chino: rec.chino !== false,
        text_only: !rec.video_blob,
      },
    };
    applyPlaybackRecord(data);
    if (state.vocab) {
      $("vocabTabCount").textContent = state.vocab.ready ? `(${state.vocab.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } else if (window.ZimuOffline && data.cues.length && !isForeign()) {
      const dict = await window.ZimuOffline.loadDict("/app/mandarin-dict.json?v=3").catch(() => null);
      const palabras = window.ZimuOffline.extractVocabFromCues(data.cues, { hskMax: 6, dict });
      state.vocab = { video_id: rec.id, ready: true, total: palabras.length, palabras };
      $("vocabTabCount").textContent = `(${palabras.length})`;
      rebuildFlashcardDeck();
      renderVocab();
    }
  }

  async function loadVideoData(vid) {
    // Si es un video local o estamos sin conexion, leer directo desde IndexedDB
    const isLocalId = String(vid || "").startsWith("loc_");
    if (isLocalId || !state.serverOnline) {
      if (window.ZimuOffline) {
        const rec = await window.ZimuOffline.dbGetVideo(vid).catch(() => null);
        if (rec) {
          await openOfflineRecord(rec);
          return;
        }
      }
      showToast(t("videoMissing"));
      return;
    }
    try {
      state.activeIsOffline = false;
      const langParam = state.subLang === "en" ? "?lang=en" : "";
      const data = await apiGet(`/api/web/video/${encodeURIComponent(vid)}${langParam}`);
      if (state.activeVideoId !== vid) return;
      Vistos.juntar([data.video], sendSeen);
      applyPlaybackRecord(data);
    } catch (err) {
      // Respaldo automatico a la copia sin conexion si el servidor se apago
      if (window.ZimuOffline) {
        const rec = await window.ZimuOffline.dbGetVideo(vid).catch(() => null);
        if (rec) {
          state.serverOnline = false;
          await openOfflineRecord(rec);
          return;
        }
      }
      showToast(err.message);
    }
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

  function findCueIndex(ms) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return -1;
    let lo = 0, hi = cues.length - 1, ans = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (cues[mid].a <= ms) {
        ans = mid;
        lo = mid + 1;
      } else {
        hi = mid - 1;
      }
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
    // IMPORTANTE: nunca usar scrollIntoView() porque scrollea toda la ventana y tapa el video en celular.
    const list = $("transcriptList");
    if (!list || !curEl) return;
    const listRect = list.getBoundingClientRect();
    const itemRect = curEl.getBoundingClientRect();
    const delta = (itemRect.top - listRect.top) - (list.clientHeight / 2) + (itemRect.height / 2);
    list.scrollTop = Math.max(0, list.scrollTop + delta);
  }

  function updateActiveCue(force = false) {
    if (!state.playback || !state.playback.ready) return;
    const ms = ($("videoEl").currentTime || 0) * 1000;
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

  function jumpToMs(ms, autoPlay = true) {
    const videoEl = $("videoEl");
    if (!videoEl.src) {
      const cues = state.playback && state.playback.cues;
      if (cues && cues.length) {
        const idx = cues.findIndex((c) => c.a === ms);
        if (idx >= 0) {
          state.activeCueIndex = idx;
          renderCurrentCueBox();
          document.querySelectorAll(".cue-item.active").forEach((el) => el.classList.remove("active"));
          const curEl = document.querySelector(`.cue-item[data-cue="${idx}"]`);
          if (curEl) curEl.classList.add("active");
        }
      }
      return;
    }
    videoEl.currentTime = Math.max(0, ms / 1000);
    if (autoPlay) {
      videoEl.play().catch(() => {});
    }
    updateActiveCue(true);
  }

  function stepCue(delta) {
    const cues = state.playback && state.playback.cues;
    if (!cues || !cues.length) return;
    let target = state.activeCueIndex;
    if (target < 0) {
      const ms = ($("videoEl").currentTime || 0) * 1000;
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
    if (!cues || !cues.length) return;

    const q = ($("transcriptSearch").value || "").trim().toLowerCase();

    const matched = q
      ? cues.filter((c) => `${c.zh} ${c.py} ${c.es} ${c.en}`.toLowerCase().includes(q))
      : cues;

    if (matched.length === 0) {
      list.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("noTranscriptMatch"))}</div>`;
      return;
    }

    list.innerHTML = matched.map((c) => {
      const [big, pinyin, below] = cueLines(c);
      return `
        <div class="cue-item ${c.i === state.activeCueIndex ? "active" : ""}" data-cue="${c.i}" data-seek="${c.a}">
          <div class="cue-item-head">
            <span>${fmtDur(c.a / 1000)}</span>
            <button type="button" class="btn-link tiny solo-chino" data-lookup-cue="${c.i}" title="${escapeHtml(t("inspectWords"))}">🔍</button>
          </div>
          <div class="cue-item-zh">${escapeHtml(big)}</div>
          ${pinyin ? `<div class="cue-item-py">${pinyin}</div>` : ""}
          ${below ? `<div class="cue-item-es">${escapeHtml(below)}</div>` : ""}
        </div>
      `;
    }).join("");
  }

  // ==================== DESGLOSE DE PALABRAS (DICCIONARIO) ====================
  function wordMeaningsOrder(item) {
    if (state.subLang === "en") {
      return [item.significado_en || item.significado_es || "", item.significado_en ? (item.significado_es || "") : ""];
    }
    return [item.significado_es || item.significado_en || "", item.significado_es ? (item.significado_en || "") : ""];
  }

  async function inspectText(text) {
    const clean = (text || "").trim();
    if (!clean || clean === "···" || isForeign()) return;
    const videoEl = $("videoEl");
    state.wasPlayingBeforeLookup = !videoEl.paused;
    if (!videoEl.paused) videoEl.pause();

    const panel = $("lookupPanel");
    const body = $("lookupBody");
    panel.style.display = "block";
    body.innerHTML = `<span class="muted small">${escapeHtml(t("analyzing"))}</span>`;

    try {
      let data = null;
      if (state.serverOnline && !state.activeIsOffline) {
        try {
          data = await apiGet(`/api/web/lookup?text=${encodeURIComponent(clean)}`);
        } catch {}
      }
      if (!data && window.ZimuOffline) {
        const dict = await window.ZimuOffline.loadDict("/app/mandarin-dict.json?v=3");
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
      body.innerHTML = `<span class="muted small">${escapeHtml(t("lookupErr"))}: ${escapeHtml(err.message)}</span>`;
    }
  }

  function closeLookup() {
    $("lookupPanel").style.display = "none";
    if (state.wasPlayingBeforeLookup) {
      $("videoEl").play().catch(() => {});
      state.wasPlayingBeforeLookup = false;
    }
  }

  // ==================== VOCABULARIO HSK Y REPASO ====================
  async function loadVocabData(vid) {
    if (String(vid || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline) {
      return;
    }
    try {
      const langParam = state.subLang === "en" ? "&lang=en" : "";
      const data = await apiGet(`/api/web/video/${encodeURIComponent(vid)}/vocab?hsk_max=9${langParam}`);
      if (state.activeVideoId !== vid) return;
      state.vocab = data;
      $("vocabTabCount").textContent = data.ready ? `(${data.palabras.length})` : "";
      rebuildFlashcardDeck();
      renderVocab();
    } catch (err) {
      $("vocabListPane").innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(err.message)}</div>`;
    }
  }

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
      listPane.innerHTML = `<div class="muted small" style="padding:14px;">${escapeHtml(t("vocabWait"))}</div>`;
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

  function currentFlashcard() {
    const remaining = state.fcDeck.filter((w) => !state.fcKnown.has(w.hanzi));
    return remaining.length ? remaining[state.fcIndex % remaining.length] : null;
  }

  function setSideTab(tab) {
    document.querySelectorAll(".side-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    $("transcriptTab").style.display = tab === "transcript" ? "flex" : "none";
    $("vocabTab").style.display = tab === "vocab" ? "flex" : "none";
  }

  // ==================== MODALES ====================
  function updateOfflineModalBtn(v) {
    const sec = $("dlOfflineSection");
    const btn = $("dlOfflineSaveBtn");
    const prog = $("dlOfflineProgress");
    if (!sec || !btn) return;
    const isLocal = !v || String(v.id || "").startsWith("loc_") || !state.serverOnline;
    sec.style.display = isLocal ? "none" : "block";
    if (isLocal) return;
    const savingPct = state.savingOfflineIds.get(v.id);
    if (savingPct !== undefined) {
      btn.disabled = true;
      btn.textContent = t("savingOfflinePct", savingPct);
      prog.style.display = "block";
      $("dlOfflineFill").style.width = `${savingPct}%`;
    } else if (state.offlineMap.has(v.id)) {
      btn.disabled = false;
      btn.classList.add("active-toggle");
      btn.textContent = t("removeOfflineBtn");
      prog.style.display = "none";
    } else {
      btn.disabled = false;
      btn.classList.remove("active-toggle");
      btn.textContent = t("saveOfflineBtn");
      prog.style.display = "none";
    }
  }

  async function toggleSaveOffline(vid) {
    if (!window.ZimuOffline || !vid) return;
    if (state.savingOfflineIds.has(vid)) return;
    if (state.offlineMap.has(vid)) {
      await window.ZimuOffline.dbDeleteVideo(vid);
      await refreshOfflineSummaries();
      showToast(t("removedOfflineToast"));
      if (state.overview) renderLibrary(state.overview.videos || []);
      if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
        updateOfflineModalBtn(state.downloadModalVideo);
      }
      return;
    }
    state.savingOfflineIds.set(vid, 2);
    if (state.overview) renderLibrary(state.overview.videos || []);
    if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
      updateOfflineModalBtn(state.downloadModalVideo);
    }
    try {
      await window.ZimuOffline.savePcVideoOffline(vid, {
        onProgress: (pct) => {
          state.savingOfflineIds.set(vid, pct);
          if (state.overview && !state.activeVideoId) renderLibrary(state.overview.videos || []);
          if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
            updateOfflineModalBtn(state.downloadModalVideo);
          }
        },
      });
      await refreshOfflineSummaries();
      showToast(t("savedOfflineToast"));
    } catch (err) {
      showToast(err.message || "Error al guardar sin conexión");
    } finally {
      state.savingOfflineIds.delete(vid);
      if (state.overview) renderLibrary(state.overview.videos || []);
      if (state.downloadModalVideo && state.downloadModalVideo.id === vid) {
        updateOfflineModalBtn(state.downloadModalVideo);
      }
    }
  }

  function openDownloadModal(vid) {
    const videos = mergeUnifiedVideos((state.overview && state.overview.videos) || []);
    const v = (state.playback && state.playback.video && state.playback.video.id === vid)
      ? state.playback.video
      : videos.find((x) => x.id === vid);
    if (!v) return;
    state.downloadModalVideo = v;
    state.dlLang = state.subLang;
    $("dlModalVideoTitle").textContent = v.titulo;
    const isLocalOrOff = String(vid || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline;
    const mp4 = $("dlMp4Link");
    mp4.href = isLocalOrOff ? "#" : `/api/web/video/${encodeURIComponent(vid)}/download/mp4`;
    mp4.style.display = (!isLocalOrOff && v.has_video) ? "inline-flex" : "none";
    $("dlLangSelect").value = state.dlLang;
    const posBtn = $("overlayPosBtn");
    if (posBtn) posBtn.textContent = state.overlayPos === "top" ? t("posTop") : t("posBottom");
    updateOfflineModalBtn(v);
    updateDownloadLinks();
    $("downloadModal").style.display = "flex";
  }

  function updateDownloadLinks() {
    const transLabel = $("dlSrtTransLabel");
    if (transLabel) {
      transLabel.textContent = state.dlLang === "en" ? "中文 + English" : "中文 + Español";
    }
    const v = state.downloadModalVideo;
    if (!v) return;
    const isLocalOrOff = String(v.id || "").startsWith("loc_") || !state.serverOnline || state.activeIsOffline;
    const vid = encodeURIComponent(v.id);
    const col = $("srtColorsCheck").checked ? "1" : "0";
    document.querySelectorAll("[data-srt-mode]").forEach((a) => {
      a.href = isLocalOrOff ? "#" : `/api/web/video/${vid}/download/srt?mode=${a.dataset.srtMode}&lang=${state.dlLang}&colores=${col}`;
      a.dataset.localSrt = isLocalOrOff ? "1" : "0";
      a.style.pointerEvents = v.has_subs ? "auto" : "none";
      a.style.opacity = v.has_subs ? "1" : "0.45";
    });
    const lv = $("apkgLevelSelect").value;
    const apkg = $("dlApkgLink");
    apkg.href = isLocalOrOff ? "#" : `/api/web/video/${vid}/download/apkg?hsk_max=${lv}&lang=${state.dlLang}`;
    apkg.style.display = isLocalOrOff ? "none" : "inline-flex";
    apkg.style.pointerEvents = v.has_subs ? "auto" : "none";
    apkg.style.opacity = v.has_subs ? "1" : "0.45";
  }

  // ==================== EVENTOS ====================
  // La configuración (ajustes.js) usa lo mismo que el resto de la app
  const ajustes = window.ZimuAjustes({
    $, t, state, textos: I18N, escapeHtml, showToast, apiGet, apiPost, ask, loadOverview, seAbre: () => $("videoEl").pause(),
  });

  function bindEvents() {
    ajustes.conectarBotones();
    $("askNoBtn").addEventListener("click", () => closeModal($("askModal")));
    $("askYesBtn").addEventListener("click", () => closeModal($("askModal"), true));
    $("brandBtn").addEventListener("click", () => {
      ajustes.cerrar();
      if (state.activeVideoId) closeVideo();
    });
    $("backToLibBtn").addEventListener("click", closeVideo);

    document.querySelectorAll("[data-lang-btn]").forEach((b) => b.addEventListener("click", () => setUiLanguage(state.uiLang === "en" ? "es" : "en")));
    document.querySelectorAll("[data-theme-btn]").forEach((b) => b.addEventListener("click", () => window.ZimuTema.cambiar()));
    $("togglePwdVisBtn").addEventListener("click", () => {
      const inp = $("loginPasswordInput");
      inp.type = inp.type === "password" ? "text" : "password";
    });
    $("loginForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = $("loginError");
      errEl.style.display = "none";
      const btn = $("loginSubmitBtn");
      btn.disabled = true;
      try {
        const res = await fetch("/api/web/auth/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            password: $("loginPasswordInput").value,
            remember: $("loginRememberCheck").checked,
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          errEl.textContent = data.error || "Clave incorrecta";
          errEl.style.display = "block";
          return;
        }
        $("loginPasswordInput").value = "";
        state.auth = { active: true, authenticated: true, via: data.via || "cookie", is_remote: state.auth.is_remote };
        showAppShell();
        await loadOverview();
        const mHash = window.location.hash.match(/^#video\/([A-Za-z0-9_-]{11})$/);
        if (mHash) openVideo(mHash[1]);
      } catch (err) {
        errEl.textContent = err.message || "Error de conexión";
        errEl.style.display = "block";
      } finally {
        btn.disabled = false;
      }
    });
    $("logoutBtn").addEventListener("click", async () => {
      try {
        await fetch("/api/web/auth/logout", { method: "POST" });
      } catch {}
      if (state.activeVideoId) closeVideo();
      showToast(t("loggedOutToast"));
      showLoginScreen();
    });

    $("subLangBtn").addEventListener("click", () => setSubLanguage(state.subLang === "en" ? "es" : "en"));

    $("dlLangSelect").addEventListener("change", (e) => {
      state.dlLang = e.target.value;
      updateDownloadLinks();
    });

    window.addEventListener("resize", () => {
      if (state.overview) renderTopbar(state.overview);
    });

    $("pasteBtn").addEventListener("click", async () => {
      try {
        $("urlInput").value = (await navigator.clipboard.readText()).trim();
        cleanUrlInput();
      } catch {
        $("urlInput").focus();
        showToast(t("pasteManualToast"));
      }
    });
    $("urlInput").addEventListener("paste", () => setTimeout(cleanUrlInput, 0));
    $("urlInput").addEventListener("input", () => { nameSubmit(); finder.escribiendo($("urlInput").value); });

    $("addForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const text = $("urlInput").value.trim();
      if (text && window.ZimuEnlaces.hayLink(text)) return addVideos(text);
      if (text) {
        showHint("");
        $("urlInput").blur(); // en el celular, guarda el teclado
        return finder.buscar(text);
      }
      showToast(t("pasteFirstToast"));
      $("urlInput").focus();
    });

    $("copiedAddBtn").addEventListener("click", () => addVideos(copied.map((l) => l.url).join(" ")));
    $("copiedCloseBtn").addEventListener("click", () => closeCopied());
    document.addEventListener("paste", (e) => {
      if (e.target.closest("input, textarea") || state.activeVideoId) return;
      const text = e.clipboardData ? e.clipboardData.getData("text") : "";
      if (offerCopied(text)) window.scrollTo({ top: 0, behavior: "smooth" });
    });

    $("dlCancelBtn").addEventListener("click", async () => {
      try {
        await apiPost("/api/web/downloader/cancel", {});
        showToast(t("cancellingToast"));
        loadOverview();
      } catch (err) {
        showToast(err.message);
      }
    });

    $("dlQueueList").addEventListener("click", async (e) => {
      const btn = e.target.closest("[data-remove-queue]");
      if (!btn) return;
      await apiPost("/api/web/downloader/queue/remove", { id: btn.dataset.removeQueue });
      loadOverview();
    });

    $("statusFilters").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.filterStatus = chip.dataset.filter;
      document.querySelectorAll("#statusFilters .chip").forEach((c) => c.classList.toggle("active", c === chip));
      renderLibrary((state.overview && state.overview.videos) || []);
    });

    $("searchInput").addEventListener("input", (e) => {
      state.search = e.target.value;
      renderLibrary((state.overview && state.overview.videos) || []);
    });

    $("videoGrid").addEventListener("click", async (e) => {
      const openBtn = e.target.closest("[data-open-video]");
      if (openBtn) {
        openVideo(openBtn.dataset.openVideo, "transcript", true);
        return;
      }
      const vocabBtn = e.target.closest("[data-open-vocab]");
      if (vocabBtn) {
        openVideo(vocabBtn.dataset.openVocab, "vocab");
        return;
      }
      const offBtn = e.target.closest("[data-toggle-offline]");
      if (offBtn) {
        toggleSaveOffline(offBtn.dataset.toggleOffline);
        return;
      }
      const dlBtn = e.target.closest("[data-dl-video]");
      if (dlBtn) {
        openDownloadModal(dlBtn.dataset.dlVideo);
        return;
      }
      const hdBtn = e.target.closest("[data-improve]");
      if (hdBtn) {
        hdBtn.disabled = true;
        try {
          await apiPost("/api/web/improve", { id: hdBtn.dataset.improve });
          showToast(t("dlStartedToast"));
          loadOverview();
        } catch (err) {
          showToast(err.message);
          hdBtn.disabled = false;
        }
        return;
      }
      const delBtn = e.target.closest("[data-delete-video]");
      if (delBtn) {
        const vid = delBtn.dataset.deleteVideo;
        const isLocalOnly = delBtn.dataset.localOnly === "1";
        if (!(await ask(t("confirmDelete"), t("remove")))) return;
        try {
          if (isLocalOnly || !state.serverOnline) {
            if (window.ZimuOffline) await window.ZimuOffline.dbDeleteVideo(vid);
            showToast(t("removedOfflineToast"));
          } else {
            await apiPost("/api/web/videos/delete", { id: vid });
            if (window.ZimuOffline && state.offlineMap.has(vid)) {
              await window.ZimuOffline.dbDeleteVideo(vid).catch(() => {});
            }
            showToast(t("deletedToast"));
          }
          loadOverview();
        } catch (err) {
          showToast(err.message);
        }
      }
    });

    // Player controls
    const videoEl = $("videoEl");
    videoEl.addEventListener("timeupdate", () => { updateActiveCue(false); noteSeen(); });
    videoEl.addEventListener("pause", () => noteSeen({ ya: true }));
    videoEl.addEventListener("ended", () => noteSeen({ fin: true }));
    document.addEventListener("visibilitychange", () => { if (document.hidden) noteSeen({ ya: true }); });
    $("startOverBtn").addEventListener("click", () => {
      Vistos.deNuevo(state.activeVideoId, state.serverOnline ? sendSeen : null);
      sayResumed(0);
      jumpToMs(0);
    });
    $("continueList").addEventListener("click", (e) => {
      const open = e.target.closest("[data-open-video]"), forget = e.target.closest("[data-forget-video]");
      if (open) openVideo(open.dataset.openVideo, "transcript", true);
      if (!forget) return;
      Vistos.deNuevo(forget.dataset.forgetVideo, state.serverOnline ? sendSeen : null);
      renderLibrary((state.overview || {}).videos || []);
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
    videoEl.addEventListener("error", () => { // este equipo no lo entiende: se prueba con una copia
      const v = state.playback && state.playback.video;
      if (!v || !state.shown || state.activeIsOffline || !videoEl.getAttribute("src") || ![3, 4].includes((videoEl.error || {}).code)) return;
      const next = Formatos.siguiente(v.formato, state.shown.cual);
      if (next) return showVideo(v, next);
      $("videoMissingState").style.display = "grid";
      $("videoMissingState").querySelector("p").textContent = t("copyFailed");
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
      videoEl.playbackRate = Number(e.target.value) || 1;
    });

    const sizes = ["sm", "md", "lg"];
    $("fontDownBtn").addEventListener("click", () => {
      const i = Math.max(0, sizes.indexOf(state.fontSize) - 1);
      state.fontSize = sizes[i];
      localStorage.setItem("zimu_size", state.fontSize);
      applyStudyPrefs();
    });
    $("fontUpBtn").addEventListener("click", () => {
      const i = Math.min(sizes.length - 1, sizes.indexOf(state.fontSize) + 1);
      state.fontSize = sizes[i];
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
      if (document.fullscreenElement) {
        document.exitFullscreen().catch(() => {});
      } else if (shell.requestFullscreen) {
        shell.requestFullscreen().catch(() => {});
      } else if (shell.webkitRequestFullscreen) {
        shell.webkitRequestFullscreen();
      }
    });

    $("openDownloadModalBtn").addEventListener("click", () => {
      if (state.activeVideoId) openDownloadModal(state.activeVideoId);
    });

    $("sendAnkiBtn").addEventListener("click", async () => {
      if (!state.activeVideoId) return;
      try {
        const res = await apiPost(`/api/web/video/${encodeURIComponent(state.activeVideoId)}/anki`, {});
        showToast(res.mensaje || t("ankiSentToast"));
        $("sendAnkiBtn").textContent = t("ankiPending");
      } catch (err) {
        showToast(err.message);
      }
    });

    // Side tabs
    document.querySelectorAll(".side-tab").forEach((btn) => {
      btn.addEventListener("click", () => setSideTab(btn.dataset.tab));
    });

    $("transcriptSearch").addEventListener("input", renderTranscript);
    $("playerSource").addEventListener("click", () => $("videoEl").pause()); // se abre en otro lado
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

    // Vocab & Flashcards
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
        if (window.innerWidth <= 960) window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });

    $("quickApkgBtn").addEventListener("click", () => {
      if (!state.activeVideoId) return;
      const hsk = state.hskFilter === "all" || state.hskFilter === "4" ? "6" : state.hskFilter;
      window.location.href = `/api/web/video/${encodeURIComponent(state.activeVideoId)}/download/apkg?hsk_max=${hsk}&lang=${state.subLang}`;
    });

    $("flashcardBox").addEventListener("click", () => {
      if (!currentFlashcard()) return;
      state.fcFlipped = !state.fcFlipped;
      renderFlashcard();
    });

    $("fcJumpBtn").addEventListener("click", () => {
      const ms = Number($("fcJumpBtn").dataset.jumpMs || 0);
      jumpToMs(ms, true);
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

    // Modals
    $("srtColorsCheck").addEventListener("change", updateDownloadLinks);
    $("apkgLevelSelect").addEventListener("change", updateDownloadLinks);
    $("dlOfflineSaveBtn").addEventListener("click", () => {
      if (state.downloadModalVideo) toggleSaveOffline(state.downloadModalVideo.id);
    });
    document.querySelectorAll("[data-srt-mode]").forEach((a) => {
      a.addEventListener("click", async (e) => {
        if (a.dataset.localSrt !== "1" || !window.ZimuOffline || !state.downloadModalVideo) return;
        e.preventDefault();
        const rec = (state.playback && state.playback.video && state.playback.video.id === state.downloadModalVideo.id)
          ? { titulo: state.playback.video.titulo, cues: state.playback.cues }
          : await window.ZimuOffline.dbGetVideo(state.downloadModalVideo.id).catch(() => null);
        if (!rec || !rec.cues || !rec.cues.length) return;
        const srt = window.ZimuOffline.buildSrtText(rec.cues, {
          mode: a.dataset.srtMode,
          lang: state.dlLang,
          colors: $("srtColorsCheck").checked,
        });
        const blob = new Blob([srt], { type: "application/x-subrip;charset=utf-8" });
        const u = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = u;
        link.download = `${(rec.titulo || "subtitulos").replace(/[\\/:*?"<>|]+/g, "_")}.${a.dataset.srtMode}.${state.dlLang}.srt`;
        link.click();
        setTimeout(() => URL.revokeObjectURL(u), 2000);
      });
    });

    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", () => { $(btn.dataset.closeModal).style.display = "none"; });
    });
    document.querySelectorAll(".modal-bg").forEach((bg) => {
      bg.addEventListener("click", (e) => {
        if (e.target === bg) closeModal(bg);
      });
    });

    // Keyboard shortcuts in Player view
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && $("askModal").style.display !== "none") return closeModal($("askModal"));
      if (e.key === "Escape" && ajustes.abierta()) return ajustes.cerrar();
      if (e.key === "Escape" && !state.activeVideoId) return finder.cerrar();
      if (!state.activeVideoId || ajustes.abierta()) return;
      const tag = (e.target && e.target.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;

      if (e.code === "Space") {
        e.preventDefault();
        if (videoEl.paused) videoEl.play().catch(() => {});
        else videoEl.pause();
      } else if (e.key === "r" || e.key === "R") {
        $("repeatCueBtn").click();
      } else if (e.key === "a" || e.key === "A") {
        stepCue(-1);
      } else if (e.key === "d" || e.key === "D") {
        stepCue(1);
      } else if ("1234".includes(e.key)) {
        const btn = $(isForeign() ? "foreignModeBar" : "modeBar").querySelectorAll(".mode-btn")[Number(e.key) - 1];
        if (btn) btn.click();
      } else if (e.key === "Escape") {
        if ($("lookupPanel").style.display !== "none") closeLookup();
      }
    });
  }

  // ==================== INICIO ====================
  async function init() {
    bindEvents();
    applyUiLanguage();
    applyStudyPrefs();

    const params = new URLSearchParams(window.location.search);
    const okMsg = params.get("ok");
    if (okMsg) showToast(okMsg);
    const shared = params.get("url") || params.get("text");
    if (shared) {
      $("urlInput").value = shared;
      cleanUrlInput();
    }

    state.pollTimer = setInterval(() => {
      if (state.auth.authenticated && (!state.activeVideoId || $("videoEl").paused)) loadOverview();
    }, 3000);

    try {
      const st = await apiGet("/api/web/auth/status");
      state.auth = st;
      if (st.active && !st.authenticated) {
        showLoginScreen();
        return;
      }
      showAppShell();
    } catch {
      showAppShell();
    } finally {
      ajustes.lista(); // recién ahora la ventana de la PC saca el cartel de «Abriendo»
    }

    await loadOverview();

    const mHash = window.location.hash.match(/^#video\/([A-Za-z0-9_-]{11})$/);
    if (mHash) {
      openVideo(mHash[1]);
    }

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/app/sw.js", { scope: "/" }).catch(() => {
        navigator.serviceWorker.register("/youtube/sw.js").catch(() => {});
      });
    }
  }

  init();
})();
