/*
 * Zimu Stream — Motor sin conexion y de Mandarin en el navegador.
 * Funciona 100% en Android, iOS y PC (con o sin servidor en la PC):
 * - Boveda IndexedDB para guardar videos de la PC sin conexion o videos propios del telefono.
 * - Motor local de chino simplificado (tradicional -> simplificado), pinyin con colores por tono,
 *   segmentacion por palabras, desglose HSK 1-6 (ES/EN), tarjetas y exportacion .srt.
 */
(() => {
  "use strict";

  const DB_NAME = "zimu_offline";
  const DB_VERSION = 1;
  const STORE_VIDEOS = "videos";

  // Hasta la 2.18.0 la página guardaba lo suyo con el nombre anterior de la app: acá pasa al de ahora, una sola vez
  const OLD_PREFIX = "chinotv_", OLD_DB_NAME = "chinotv_offline_v1";
  try {
    for (const old of Object.keys(localStorage).filter((k) => k.startsWith(OLD_PREFIX))) {
      const now = old.replace(OLD_PREFIX, "zimu_").replace(/_v2$/, "");
      if (localStorage.getItem(now) === null) localStorage.setItem(now, localStorage.getItem(old));
      localStorage.removeItem(old);
    }
  } catch (_) { /* el navegador no deja guardar nada */ }

  const TONE_HEX = {
    "1": "#FF6B6B",
    "2": "#7CE07C",
    "3": "#6CB8FF",
    "4": "#D59BFF",
    "5": "#C8C8C8",
  };

  const TONE_MARKS = {
    a: ["ā", "á", "ǎ", "à", "a"],
    e: ["ē", "é", "ě", "è", "e"],
    i: ["ī", "í", "ǐ", "ì", "i"],
    o: ["ō", "ó", "ǒ", "ò", "o"],
    u: ["ū", "ú", "ǔ", "ù", "u"],
    "ü": ["ǖ", "ǘ", "ǚ", "ǜ", "ü"],
  };

  const HAN_RE = /[\u4e00-\u9fff]/;

  function escapeHtml(s) {
    return String(s ?? "").replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  function fmtTimeShort(ms) {
    const sec = Math.max(0, Math.floor((ms || 0) / 1000));
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
  }

  function fmtSrtTime(ms) {
    const t = Math.max(0, Math.floor(ms || 0));
    const h = Math.floor(t / 3600000);
    const m = Math.floor((t % 3600000) / 60000);
    const s = Math.floor((t % 60000) / 1000);
    const r = t % 1000;
    const pad = (n, w = 2) => String(n).padStart(w, "0");
    return `${pad(h)}:${pad(m)}:${pad(s)},${pad(r, 3)}`;
  }

  // ==================== MOTOR DE MANDARIN EN EL NAVEGADOR ====================
  let _dictPromise = null;
  let _dictData = null;

  async function loadDict(dictUrl) {
    if (_dictData) return _dictData;
    if (!_dictPromise) {
      const url = dictUrl || "/app/mandarin-dict.json?v=3";
      _dictPromise = fetch(url)
        .then((r) => {
          if (!r.ok) throw new Error("No se pudo cargar el diccionario local");
          return r.json();
        })
        .then((d) => {
          _dictData = d;
          return d;
        })
        .catch((err) => {
          _dictPromise = null;
          throw err;
        });
    }
    return _dictPromise;
  }

  function numberedSyllableToMarked(syl) {
    const clean = String(syl || "").trim().toLowerCase().replace(/u:|v/g, "ü");
    if (!clean) return { marked: "", tone: "5" };
    const m = clean.match(/^([a-zü]+)([1-5])?$/);
    if (!m) return { marked: clean, tone: "5" };
    const base = m[1];
    const tone = m[2] || "5";
    const tIdx = Math.max(0, Math.min(4, Number(tone) - 1));
    if (tone === "5") return { marked: base, tone: "5" };

    // Reglas estandar de acentuacion del pinyin: a / e primero, luego ou -> o, si no ultima vocal
    let targetIdx = -1;
    for (const v of ["a", "e"]) {
      const i = base.indexOf(v);
      if (i >= 0) { targetIdx = i; break; }
    }
    if (targetIdx < 0) {
      const ou = base.indexOf("ou");
      if (ou >= 0) {
        targetIdx = ou;
      } else {
        for (let i = base.length - 1; i >= 0; i--) {
          if (TONE_MARKS[base[i]]) { targetIdx = i; break; }
        }
      }
    }
    if (targetIdx < 0) return { marked: base, tone };
    const ch = base[targetIdx];
    const rep = TONE_MARKS[ch] ? TONE_MARKS[ch][tIdx] : ch;
    return { marked: base.slice(0, targetIdx) + rep + base.slice(targetIdx + 1), tone };
  }

  function numberedPinyinToParts(pyNumStr) {
    const syls = String(pyNumStr || "").trim().split(/\s+/).filter(Boolean);
    const plainParts = [];
    const htmlParts = [];
    const srtParts = [];
    let before = "5";
    for (const s of syls) {
      let { marked, tone } = numberedSyllableToMarked(s);
      if (!marked) continue;
      if (s === "r5") tone = before; // la r de 哪儿 va del color de la sílaba de antes
      before = tone;
      if (plainParts.length && /^[aeoāáǎàēéěèōóǒò]/.test(marked)) { // nǚ'ér
        for (const x of [plainParts, htmlParts, srtParts]) x.push("'");
      }
      plainParts.push(marked);
      htmlParts.push(`<span class="t${tone}">${escapeHtml(marked)}</span>`);
      srtParts.push(`<font color="${TONE_HEX[tone] || "#C8C8C8"}">${escapeHtml(marked)}</font>`);
    }
    return {
      plain: plainParts.join(""),
      html: htmlParts.join(""),
      srt: srtParts.join(""),
    };
  }

  function toSimplified(text, dict) {
    const d = dict || _dictData;
    if (!d || !d.t2s) return String(text || "");
    const map = d.t2s;
    let out = "";
    for (const ch of String(text || "")) {
      out += map[ch] || ch;
    }
    return out;
  }

  // ---- Cómo se lee cada carácter en su frase. Es lo mismo que hace lectura.py en la PC, con las reglas que vienen en el diccionario
  let _rules = null;

  function rulesOf(d) {
    if (_rules && _rules.from === d) return _rules;
    const r = d.lee || {}, signs = r.signos || "\\s", never = "$^", byChar = {};
    for (const ch of Object.keys(r.reglas || {})) {
      byChar[ch] = r.reglas[ch].map(([a, b, syl]) => [new RegExp(`(?:${a})$`), new RegExp(`^(?:${b})`), syl]);
    }
    _rules = {
      from: d, byChar, split: new Set(r.separar || []), digits: r.cifras || "", yiPairs: new Set(r.yi_cuales || []),
      before: new RegExp(`[^${signs}]*$`), after: new RegExp(`^[“"‘'《「]?([^${signs}]*)`),
      yiBefore: new RegExp(r.yi_antes || never), yiAfter: new RegExp(`^(?:${r.yi_despues || never})`), cannot: new RegExp(`^(?:${r.no_puede || never})`),
    };
    return _rules;
  }

  function readChar(text, i, d) {
    const R = rulesOf(d), ch = text[i];
    if (R.byChar[ch]) {
      const before = text.slice(Math.max(0, i - 24), i).replace(/(\d)\s+$/, "$1").match(R.before)[0];
      const after = text.slice(i + 1).match(R.after)[1];
      for (const [a, b, syl] of R.byChar[ch]) if (a.test(before) && b.test(after)) return syl;
    }
    return (d.c || {})[ch] || "";
  }

  // [{w: "你好", s: ["ni3", "hao3"]}], y s: null para lo que no es chino
  function readPhrase(simp, dict) {
    const d = dict || _dictData || {}, R = rulesOf(d), parts = [];
    const known = (w) => (!R.split.has(w) && ((d.w && d.w[w] && d.w[w][0]) || (d.p && d.p[w]))) || "";
    for (let i = 0; i < simp.length;) {
      let len = 1, s = null;
      if (!HAN_RE.test(simp[i])) {
        while (i + len < simp.length && !HAN_RE.test(simp[i + len])) len++;
      } else {
        for (len = Math.min(5, simp.length - i); len > 1 && !known(simp.slice(i, i + len)); len--);
        s = len > 1 ? known(simp.slice(i, i + len)).split(" ") : [readChar(simp, i, d)];
      }
      parts.push({ w: simp.slice(i, i + len), s });
      i += len;
    }
    // 一 y 不 cambian de tono según lo que viene después; 是不是, 看一看 y 听不懂 llevan el del medio neutro
    const at = [];
    parts.forEach((p, n) => (p.s ? p.w.split("") : ["\0"]).forEach((ch, k) => at.push([ch, n, k])));
    const text = at.map((x) => x[0]).join(""), was = parts.map((p) => p.s && p.s.slice());
    at.forEach(([ch, n, k], i) => {
      if ((ch !== "一" && ch !== "不") || !was[n] || was[n][k].endsWith("5")) return;
      const front = text.slice(Math.max(0, i - 4), i).split("\0").pop(), tail = text.slice(i + 1, i + 5).split("\0")[0];
      const last = front.slice(-1), first = tail.slice(0, 1), falls = Boolean(tail) && was[at[i + 1][1]][at[i + 1][2]].endsWith("4");
      let now = "";
      if (last && last === first && first !== "一" && first !== "不" && (ch === "不" || (!R.digits.includes(first) && front.slice(-2, -1) !== "一"))) {
        now = ch === "一" ? "yi5" : "bu5";
      } else if (ch === "不") {
        now = last && R.cannot.test(last + ch + tail) ? "bu5" : falls && first !== "不" ? "bu2" : "bu4";
      } else {
        const stays = !tail || (last && R.digits.includes(last)) || R.yiBefore.test(front) || R.yiAfter.test(tail) || (first === "日" && last === "月")
          || (k > 0 && k === parts[n].w.length - 1 && !R.yiPairs.has(parts[n].w));
        now = stays ? "yi1" : falls || first === "个" ? "yi2" : "yi4";
      }
      parts[n].s[k] = now;
    });
    return parts;
  }

  function lookupWordOrChars(text, dict) {
    const d = dict || _dictData || { t2s: {}, c: {}, w: {} };
    const simp = toSimplified(text, d);
    const words = d.w || {};
    const syls = [];
    for (const p of readPhrase(simp, d)) syls.push(...(p.s || p.w.split("").map(() => "")));
    const tokens = [];
    let i = 0;
    const n = simp.length;

    while (i < n) {
      const ch = simp[i];
      if (!HAN_RE.test(ch)) {
        let j = i + 1;
        while (j < n && !HAN_RE.test(simp[j])) j++;
        const nonHan = simp.slice(i, j);
        tokens.push({
          hanzi: nonHan,
          is_han: false,
          pinyin_plain: "",
          pinyin_html: "",
          pinyin_srt: "",
          nivel: 0,
          significado_es: "",
          significado_en: "",
        });
        i = j;
        continue;
      }

      // La palabra más larga del diccionario, salvo las que casi siempre son dos: 都会 no suele ser «gran ciudad»
      let matched = null;
      let matchLen = 1;
      const maxLen = Math.min(5, n - i);
      for (let len = maxLen; len >= 1; len--) {
        const sub = simp.slice(i, i + len);
        const split = len > 1 && (rulesOf(d).split.has(sub) || (len === 2 && sub[0] === "不" && simp[i - 1] === sub[1]) // 敢不敢 no lleva 不敢
          || (sub === "个人" && /[一二两三四五六七八九十百千万几多半]/.test(simp[i - 1] || ""))); // 两个人: «dos personas», no «individuo»
        if (words[sub] && !split) {
          matched = words[sub];
          matchLen = len;
          break;
        }
      }

      const sub = simp.slice(i, i + matchLen);
      const read = syls.slice(i, i + matchLen);
      const pyParts = numberedPinyinToParts(read.join(" "));
      if (matched) {
        const other = d.otras && d.otras[sub] && d.otras[sub][read.join("")]; // 长 es «largo» o «crecer», según cómo se lee acá
        if (other) matched = [matched[0], matched[1], ...other];
        tokens.push({
          hanzi: sub,
          is_han: true,
          pinyin_plain: pyParts.plain,
          pinyin_html: pyParts.html,
          pinyin_srt: pyParts.srt,
          nivel: Number(matched[1] || 0),
          significado_en: matched[2] || "",
          significado_es: matched[3] || matched[2] || "",
        });
      } else {
        tokens.push({
          hanzi: sub,
          is_han: true,
          pinyin_plain: pyParts.plain,
          pinyin_html: pyParts.html,
          pinyin_srt: pyParts.srt,
          nivel: 0,
          significado_en: "",
          significado_es: "",
        });
      }
      i += matchLen;
    }

    return { text: simp, tokens };
  }

  function annotateLine(zhText, dict) {
    const zh = toSimplified(zhText, dict);
    const words = readPhrase(zh, dict).filter((p) => p.s).map((p) => numberedPinyinToParts(p.s.join(" "))).filter((p) => p.plain);
    const line = (key) => words.map((p) => p[key]).join(" ");
    return { zh, py: line("plain"), pyc_html: line("html"), pyc: line("srt") };
  }

  /* Un video guardado con una versión anterior trae el pinyin de entonces: al abrirlo se escribe de nuevo, y sus tarjetas se rehacen.
     Se nota solo: la PC y el celular leen igual, así que si difiere en más de unos pocos renglones es de antes. */
  function refreshReading(rec, dict) {
    if (!rec || !dict || !dict.lee) return false;
    const only = (s) => String(s || "").replace(/[^a-züāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]/gi, "").toLowerCase();
    const lines = (rec.cues || []).filter((c) => c.py && HAN_RE.test(c.zh || "") && !/[a-z]/i.test(c.zh)).map((c) => [c, annotateLine(c.zh, dict)]);
    if (lines.filter(([c, x]) => only(c.py) !== only(x.py)).length <= lines.length * 0.03) return false;
    for (const [c, x] of lines) Object.assign(c, { py: x.py, pyc: x.pyc, pyc_html: x.pyc_html });
    rec.vocab = null;
    return true;
  }

  // ==================== PARSER SRT / VTT Y ALINEACION ====================
  function parseTimestampMs(raw) {
    const clean = String(raw || "").trim().replace(",", ".");
    const parts = clean.split(":");
    if (parts.length === 2) {
      const m = Number(parts[0]) || 0;
      const s = Number(parts[1]) || 0;
      return Math.round((m * 60 + s) * 1000);
    }
    if (parts.length === 3) {
      const h = Number(parts[0]) || 0;
      const m = Number(parts[1]) || 0;
      const s = Number(parts[2]) || 0;
      return Math.round((h * 3600 + m * 60 + s) * 1000);
    }
    return 0;
  }

  function cleanCaptionLine(line) {
    return String(line || "")
      .replace(/<[^>]+>/g, "")
      .replace(/\{[^}]+\}/g, "")
      .replace(/&nbsp;/gi, " ")
      .replace(/&amp;/gi, "&")
      .replace(/&lt;/gi, "<")
      .replace(/&gt;/gi, ">")
      .replace(/&quot;/gi, '"')
      .replace(/&#39;/gi, "'")
      .trim();
  }

  function parseSrtOrVtt(rawText) {
    const text = String(rawText || "").replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n");
    const blocks = text.split(/\n\s*\n/);
    const out = [];
    const timeRe = /(\d{1,2}:\d{2}(?::\d{2})?[.,]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}(?::\d{2})?[.,]\d{1,3})/;

    for (const blk of blocks) {
      const lines = blk.split("\n").map((l) => l.trim()).filter(Boolean);
      if (!lines.length) continue;
      let tIdx = -1;
      let tm = null;
      for (let i = 0; i < Math.min(3, lines.length); i++) {
        const m = lines[i].match(timeRe);
        if (m) { tIdx = i; tm = m; break; }
      }
      if (!tm) continue;
      const a = parseTimestampMs(tm[1]);
      const b = parseTimestampMs(tm[2]);
      if (b <= a) continue;
      const payload = lines.slice(tIdx + 1).map(cleanCaptionLine).filter(Boolean);
      if (!payload.length) continue;
      out.push({ a, b, lines: payload, text: payload.join(" ") });
    }
    return out;
  }

  function alignTranslation(zhEntries, trEntries) {
    if (!trEntries || !trEntries.length) return zhEntries.map(() => "");
    return zhEntries.map((z) => {
      const mid = (z.a + z.b) / 2;
      let bestText = "";
      let bestScore = 0;
      for (const t of trEntries) {
        if (t.b < z.a - 600) continue;
        if (t.a > z.b + 600) break;
        const ov = Math.max(0, Math.min(z.b, t.b) - Math.max(z.a, t.a));
        const dist = Math.abs((t.a + t.b) / 2 - mid);
        const score = ov > 0 ? ov + 1000 : Math.max(0, 500 - dist);
        if (score > bestScore) {
          bestScore = score;
          bestText = t.text;
        }
      }
      return bestText;
    });
  }

  function buildCuesFromSrt(zhRaw, { esRaw = "", enRaw = "", dict = null } = {}) {
    const rawEntries = parseSrtOrVtt(zhRaw);
    const esEntries = esRaw ? parseSrtOrVtt(esRaw) : [];
    const enEntries = enRaw ? parseSrtOrVtt(enRaw) : [];

    // Detectar lineas chinas vs traduccion embebida (subtitulos bilingues)
    const normalized = [];
    for (const e of rawEntries) {
      const hanLines = [];
      const otherLines = [];
      for (const ln of e.lines) {
        if (HAN_RE.test(ln)) hanLines.push(ln);
        else otherLines.push(ln);
      }
      const zhLine = hanLines.length ? hanLines.join(" ") : e.text;
      if (!zhLine.trim()) continue;
      normalized.push({ a: e.a, b: e.b, zhRaw: zhLine, embeddedTr: otherLines.join(" ") });
    }

    const alignedEs = alignTranslation(normalized, esEntries);
    const alignedEn = alignTranslation(normalized, enEntries);

    const cues = [];
    for (let i = 0; i < normalized.length; i++) {
      const item = normalized[i];
      const ann = annotateLine(item.zhRaw, dict);
      const es = alignedEs[i] || (alignedEn[i] ? "" : item.embeddedTr) || "";
      const en = alignedEn[i] || (alignedEs[i] ? "" : item.embeddedTr) || "";
      cues.push({
        i,
        a: item.a,
        b: item.b,
        zh: ann.zh,
        py: ann.py,
        pyc_html: ann.pyc_html,
        pyc: ann.pyc,
        es,
        en,
      });
    }
    return cues;
  }

  function buildCuesFromPlainText(rawText, dict) {
    const lines = String(rawText || "")
      .replace(/\r\n?/g, "\n")
      .split(/\n+/)
      .map((l) => l.trim())
      .filter(Boolean);

    const cues = [];
    let cursorMs = 0;
    for (let idx = 0; idx < lines.length; idx++) {
      const ln = lines[idx];
      // Permitir formato "Chino | Traducción" opcional
      let zhPart = ln;
      let trPart = "";
      if (ln.includes("|")) {
        const parts = ln.split("|");
        if (HAN_RE.test(parts[0])) {
          zhPart = parts[0].trim();
          trPart = parts.slice(1).join("|").trim();
        }
      }
      const ann = annotateLine(zhPart, dict);
      const dur = Math.max(2500, Math.min(8000, ann.zh.length * 380));
      cues.push({
        i: idx,
        a: cursorMs,
        b: cursorMs + dur,
        zh: ann.zh,
        py: ann.py,
        pyc_html: ann.pyc_html,
        pyc: ann.pyc,
        es: trPart,
        en: trPart,
      });
      cursorMs += dur + 200;
    }
    return cues;
  }

  function extractVocabFromCues(cues, { hskMax = 6, dict = null } = {}) {
    const seen = new Set();
    const palabras = [];
    for (const c of cues || []) {
      const res = lookupWordOrChars(c.zh || "", dict);
      for (const tok of res.tokens) {
        if (!tok.is_han || !tok.nivel || tok.nivel > hskMax) continue;
        if (seen.has(tok.hanzi)) continue;
        seen.add(tok.hanzi);
        const safeZh = escapeHtml(c.zh || "");
        const safeW = escapeHtml(tok.hanzi);
        const ctxHtml = safeZh.replace(safeW, `<b>${safeW}</b>`);
        palabras.push({
          hanzi: tok.hanzi,
          pinyin_html: tok.pinyin_html,
          pinyin_plain: tok.pinyin_plain,
          nivel: tok.nivel,
          significado_es: tok.significado_es || tok.significado_en || "",
          significado_en: tok.significado_en || "",
          contexto_zh: c.zh || "",
          contexto_zh_html: ctxHtml,
          contexto_py_html: c.pyc_html || escapeHtml(c.py || ""),
          contexto_es: c.es || "",
          contexto_en: c.en || "",
          tiempo_ms: c.a || 0,
          tiempo_str: fmtTimeShort(c.a || 0),
        });
      }
    }
    palabras.sort((a, b) => (a.nivel - b.nivel) || (a.tiempo_ms - b.tiempo_ms));
    return palabras;
  }

  function buildSrtText(cues, { mode = "completo", lang = "es", colors = true } = {}) {
    const showPy = mode === "completo" || mode === "pinyin";
    const showTr = mode === "completo" || mode === "espanol";
    const blocks = [];
    (cues || []).forEach((c, idx) => {
      const lines = [c.zh || ""];
      if (showPy) {
        lines.push(colors && c.pyc ? c.pyc : (c.py || ""));
      }
      if (showTr) {
        const tr = lang === "en" ? (c.en || c.es || "") : (c.es || c.en || "");
        if (tr) lines.push(tr);
      }
      blocks.push(`${idx + 1}\n${fmtSrtTime(c.a)} --> ${fmtSrtTime(c.b)}\n${lines.filter(Boolean).join("\n")}`);
    });
    return blocks.join("\n\n") + "\n";
  }

  // ==================== BOVEDA INDEXEDDB (MODO SIN CONEXION) ====================
  let movingOld = null;

  async function openDb() {
    const db = await openNamed(DB_NAME, DB_VERSION);
    await (movingOld ??= moveOldCopies(db).catch(() => {}));
    return db;
  }

  function openNamed(name, version) {
    return new Promise((resolve, reject) => {
      if (!("indexedDB" in window)) {
        return reject(new Error("Este navegador no soporta almacenamiento sin conexión."));
      }
      const req = indexedDB.open(name, version);
      req.onupgradeneeded = () => {
        if (!version) return req.transaction.abort(); // la de antes: si no estaba, que no quede creada
        const db = req.result;
        if (!db.objectStoreNames.contains(STORE_VIDEOS)) {
          db.createObjectStore(STORE_VIDEOS, { keyPath: "id" });
        }
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error || new Error("Error abriendo almacenamiento local"));
    });
  }

  async function moveOldCopies(db) {
    const old = await openNamed(OLD_DB_NAME);
    const run = (from, mode, action) => new Promise((resolve, reject) => {
      const req = action(from.transaction(STORE_VIDEOS, mode).objectStore(STORE_VIDEOS));
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
    for (const id of await run(old, "readonly", (box) => box.getAllKeys())) { // de a uno: son videos enteros
      if (await run(db, "readonly", (box) => box.count(id)) === 0) {
        const video = await run(old, "readonly", (box) => box.get(id));
        await run(db, "readwrite", (box) => box.add(video));
      }
      await run(old, "readwrite", (box) => box.delete(id));
    }
    old.close();
    indexedDB.deleteDatabase(OLD_DB_NAME);
  }

  async function dbPutVideo(rec) {
    const db = await openDb();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_VIDEOS, "readwrite");
      tx.objectStore(STORE_VIDEOS).put(rec);
      tx.oncomplete = () => resolve(rec.id);
      tx.onerror = () => reject(tx.error || new Error("No pude guardar el video en el dispositivo"));
    });
  }

  async function dbGetVideo(id) {
    const db = await openDb();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_VIDEOS, "readonly");
      const req = tx.objectStore(STORE_VIDEOS).get(id);
      req.onsuccess = () => resolve(req.result || null);
      req.onerror = () => reject(req.error);
    });
  }

  async function dbDeleteVideo(id) {
    const db = await openDb();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_VIDEOS, "readwrite");
      tx.objectStore(STORE_VIDEOS).delete(id);
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => reject(tx.error);
    });
  }

  async function dbListSummaries() {
    const db = await openDb();
    return new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_VIDEOS, "readonly");
      const out = [];
      const req = tx.objectStore(STORE_VIDEOS).openCursor();
      req.onsuccess = (ev) => {
        const cur = ev.target.result;
        if (!cur) return resolve(out.sort((a, b) => (b.saved_at || 0) - (a.saved_at || 0)));
        const v = cur.value || {};
        out.push({
          id: v.id,
          source: v.source || "local",
          titulo: v.titulo || "Video local",
          canal: v.canal || "",
          duracion: v.duracion || 0,
          tamano: v.tamano || (v.video_blob ? v.video_blob.size : 0),
          saved_at: v.saved_at || 0,
          has_video: Boolean(v.video_blob),
          has_subs: Boolean(v.cues && v.cues.length),
          has_en: Boolean(v.has_en),
          thumb_data_url: v.thumb_data_url || "",
          url: v.url || "",
          youtube_id: v.youtube_id || "",
          offline: true,
        });
        cur.continue();
      };
      req.onerror = () => reject(req.error);
    });
  }

  function blobToDataUrl(blob) {
    return new Promise((resolve) => {
      if (!blob) return resolve("");
      const fr = new FileReader();
      fr.onload = () => resolve(String(fr.result || ""));
      fr.onerror = () => resolve("");
      fr.readAsDataURL(blob);
    });
  }

  async function captureVideoThumb(fileOrBlob) {
    return new Promise((resolve) => {
      try {
        const url = URL.createObjectURL(fileOrBlob);
        const v = document.createElement("video");
        v.muted = true;
        v.playsInline = true;
        v.preload = "metadata";
        const cleanup = (dataUrl, dur) => {
          URL.revokeObjectURL(url);
          resolve({ thumb: dataUrl || "", duration: Number.isFinite(dur) ? Math.round(dur) : 0 });
        };
        const timer = setTimeout(() => cleanup("", 0), 4000);
        v.onloadeddata = () => {
          try {
            v.currentTime = Math.min(2, (v.duration || 4) * 0.15);
          } catch {
            clearTimeout(timer);
            cleanup("", v.duration || 0);
          }
        };
        v.onseeked = () => {
          clearTimeout(timer);
          try {
            const cw = 320;
            const ch = Math.max(120, Math.round((v.videoHeight / Math.max(1, v.videoWidth)) * cw));
            const canvas = document.createElement("canvas");
            canvas.width = cw;
            canvas.height = ch;
            canvas.getContext("2d").drawImage(v, 0, 0, cw, ch);
            cleanup(canvas.toDataURL("image/jpeg", 0.72), v.duration || 0);
          } catch {
            cleanup("", v.duration || 0);
          }
        };
        v.onerror = () => { clearTimeout(timer); cleanup("", 0); };
        v.src = url;
      } catch {
        resolve({ thumb: "", duration: 0 });
      }
    });
  }

  async function savePcVideoOffline(videoId, { onProgress } = {}) {
    const report = (pct, label) => {
      if (typeof onProgress === "function") onProgress(pct, label);
    };
    report(5, "subs");

    const playRes = await fetch(`/api/web/video/${encodeURIComponent(videoId)}`, { cache: "no-store" });
    if (!playRes.ok) throw new Error("No pude obtener los datos del video.");
    const play = await playRes.json();
    const v = play.video || {};
    const cues = Array.isArray(play.cues) ? play.cues.map((c) => ({ ...c })) : [];

    // Intentar traer tambien ingles (si esta disponible)
    let hasEn = Boolean(play.has_en);
    if (!hasEn && cues.length) {
      try {
        const enRes = await fetch(`/api/web/video/${encodeURIComponent(videoId)}/en`, { cache: "no-store" });
        if (enRes.ok) {
          const enData = await enRes.json();
          const arr = enData.en || [];
          cues.forEach((c, idx) => { c.en = arr[idx] || c.en || ""; });
          hasEn = arr.some(Boolean);
        }
      } catch {}
    }

    report(14, "vocab");
    let vocab = null;
    try {
      const vbRes = await fetch(`/api/web/video/${encodeURIComponent(videoId)}/vocab?hsk_max=9`, { cache: "no-store" });
      if (vbRes.ok) vocab = await vbRes.json();
    } catch {}

    let thumbDataUrl = "";
    if (v.thumb_url) {
      try {
        const tr = await fetch(v.thumb_url);
        if (tr.ok) thumbDataUrl = await blobToDataUrl(await tr.blob());
      } catch {}
    }

    report(20, "video");
    let videoBlob = null;
    if (v.has_video) {
      const api = (method, path) => fetch(path, { method, headers: { "Content-Type": "application/json" }, body: method === "POST" ? "{}" : undefined }).then((r) => r.json());
      const { url } = await window.Formatos.direccion(v, 0, api, (pct) => report(20, `${pct} %`), () => true); // acá se tiene que poder ver
      const mp4Res = await fetch(url);
      if (!mp4Res.ok) throw new Error("No pude descargar el video al dispositivo.");
      const total = Number(mp4Res.headers.get("Content-Length") || v.tamano || 0);
      if (mp4Res.body && mp4Res.body.getReader) {
        const reader = mp4Res.body.getReader();
        const chunks = [];
        let received = 0;
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          chunks.push(value);
          received += value.byteLength;
          if (total > 0) {
            const pct = 20 + Math.round((received / total) * 75);
            report(Math.min(95, pct), "video");
          }
        }
        videoBlob = new Blob(chunks, { type: "video/mp4" });
      } else {
        videoBlob = await mp4Res.blob();
      }
    }

    report(97, "saving");
    const rec = {
      id: videoId,
      source: "pc_offline",
      url: v.url || "",
      titulo: v.titulo || videoId,
      canal: v.canal || "",
      duracion: v.duracion || 0,
      chino: v.chino !== false,
      tamano: videoBlob ? videoBlob.size : (v.tamano || 0),
      saved_at: Date.now(),
      thumb_data_url: thumbDataUrl,
      video_blob: videoBlob,
      cues,
      has_en: hasEn,
      vocab,
    };
    await dbPutVideo(rec);
    report(100, "done");
    return rec;
  }

  async function importLocalVideo({ videoFile, zhSrtText, esSrtText = "", enSrtText = "", title = "", dictUrl = null, persist = true }) {
    const dict = await loadDict(dictUrl);
    const cues = zhSrtText ? buildCuesFromSrt(zhSrtText, { esRaw: esSrtText, enRaw: enSrtText, dict }) : [];
    const palabras = extractVocabFromCues(cues, { hskMax: 6, dict });
    const meta = videoFile ? await captureVideoThumb(videoFile) : { thumb: "", duration: 0 };
    const cleanTitle = (title || (videoFile ? videoFile.name.replace(/\.[^.]+$/, "") : "") || "Video local").trim();
    const id = "loc_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 6);
    const rec = {
      id,
      source: "local",
      titulo: cleanTitle,
      canal: "",
      duracion: meta.duration || (cues.length ? Math.round((cues[cues.length - 1].b || 0) / 1000) : 0),
      tamano: videoFile ? videoFile.size : 0,
      saved_at: Date.now(),
      thumb_data_url: meta.thumb,
      video_blob: videoFile || null,
      cues,
      has_en: cues.some((c) => Boolean(c.en)),
      vocab: { video_id: id, ready: true, total: palabras.length, palabras },
    };
    if (persist) {
      await dbPutVideo(rec);
    }
    return rec;
  }

  async function storageEstimate() {
    try {
      if (navigator.storage && navigator.storage.estimate) {
        const est = await navigator.storage.estimate();
        return { usedMb: Math.round((est.usage || 0) / (1024 * 1024)), quotaMb: Math.round((est.quota || 0) / (1024 * 1024)) };
      }
    } catch {}
    return null;
  }

  window.ZimuOffline = {
    loadDict,
    toSimplified,
    numberedSyllableToMarked,
    numberedPinyinToParts,
    lookupWordOrChars,
    readPhrase,
    annotateLine,
    refreshReading,
    parseSrtOrVtt,
    buildCuesFromSrt,
    buildCuesFromPlainText,
    extractVocabFromCues,
    buildSrtText,
    dbPutVideo,
    dbGetVideo,
    dbDeleteVideo,
    dbListSummaries,
    savePcVideoOffline,
    importLocalVideo,
    storageEstimate,
    fmtTimeShort,
  };
})();
