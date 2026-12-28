/* El buscador de la PC y el celular (assets/buscador.js es una copia igual). Les pregunta a todos los sitios a la vez y cada uno aparece
   apenas contesta: primero unos pocos resultados, y un botón para ver más. Trae los videos hablados en chino, salvo que se pidan los de
   cualquier idioma. La tele tiene el suyo, para el control remoto (tv/tv.js). */
window.ZimuBuscador = (() => {
  "use strict";
  const SITIOS = ["youtube", "bilibili", "cctv", "archive", "odysee", "rtve", "niconico"]; // los de buscador.py, en el orden en que se muestran
  const SIN_CHINO = ["rtve", "niconico"]; // estos, solo cuando se busca en cualquier idioma
  const TEXTOS = {
    es: {
      titulo: (q) => `Resultados de «${q}»`, cerrar: "✕ Cerrar", buscando: (n) => `Buscando en ${n}…`, buscado: (q) => `buscado como ${q}`,
      soloChino: "Videos hablados en chino", cualquiera: "Videos en cualquier idioma", aTodos: "Buscar en cualquier idioma", aChino: "Buscar solo en chino",
      mas: (n) => `Ver más de ${n}`, buscandoMas: "Buscando…", agregar: "+ Agregar", agregando: "Agregando…", agregado: "✓ Agregado", ver: "▶ Ver",
      abrir: (n) => `Verlo en ${n}`, vistas: (n) => `${n} vistas`, nada: "No encontré videos con esas palabras. Probá con otras.",
      nadaEnChino: "No encontré videos hablados en chino con esas palabras. Probá con otras, o buscá en cualquier idioma.",
      fallo: (n) => `No pude buscar en ${n}.`, falloTodo: "No pude buscar. Fijate que tu PC tenga internet.", otraVez: "Probar de nuevo",
    },
    en: {
      titulo: (q) => `Results for “${q}”`, cerrar: "✕ Close", buscando: (n) => `Searching ${n}…`, buscado: (q) => `searched as ${q}`,
      soloChino: "Videos spoken in Chinese", cualquiera: "Videos in any language", aTodos: "Search in any language", aChino: "Search in Chinese only",
      mas: (n) => `More from ${n}`, buscandoMas: "Searching…", agregar: "+ Add", agregando: "Adding…", agregado: "✓ Added", ver: "▶ Watch",
      abrir: (n) => `Watch it on ${n}`, vistas: (n) => `${n} views`, nada: "I couldn't find videos with those words. Try different ones.",
      nadaEnChino: "I couldn't find videos spoken in Chinese with those words. Try different ones, or search in any language.",
      fallo: (n) => `I couldn't search ${n}.`, falloTodo: "I couldn't search. Make sure your PC is online.", otraVez: "Try again",
    },
  };
  const esc = (x) => String(x).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const nombre = (id) => window.ZIMU_SITIOS.find((s) => s.id === id).nombre;
  function reloj(s) {
    const dos = (n) => String(n).padStart(2, "0"), h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
    return h ? `${h}:${dos(m)}:${dos(s % 60)}` : `${m}:${dos(s % 60)}`;
  }

  /** lugar: donde se muestra. idioma(): "es" o "en". pedir(sitio, texto, pagina, todos): lo que contesta la PC (buscador.py), con todos si es
      en cualquier idioma; sitios(): en cuáles se puede buscar ahora, y aviso(): qué decir si no son todos. agregar(video) contesta si lo agregó; ver(video) abre uno que
      ya está; abrir(link) muestra la página del video. alCambiar(texto): lo que se está buscando, o "" si se cerró. */
  function crear({ lugar, idioma, pedir, sitios = () => SITIOS, aviso = () => "", agregar, ver, abrir, alCambiar }) {
    let texto = "", todos = false, vuelta = 0, lista = [], alistado = 0;
    const t = (clave, x) => { const v = TEXTOS[idioma()][clave]; return typeof v === "function" ? v(x) : v; };
    const cabeza = document.createElement("div"), pie = document.createElement("div");
    cabeza.className = "found-head";
    pie.className = "found-foot";

    function boton(v) {
      const dice = v.va ? "agregando" : v.nuevo ? "agregado" : v.esta ? "ver" : "agregar";
      return `<button type="button" class="btn btn-sm ${v.esta ? "btn-subtle" : "btn-primary"}" data-found="${v.esta ? "ver" : "agregar"}"${v.va ? " disabled" : ""}>${esc(t(dice))}</button>`;
    }
    function tarjeta(s, v, i) {
      const cuantas = v.vistas ? t("vistas", new Intl.NumberFormat(idioma(), { notation: "compact", maximumFractionDigits: 1 }).format(v.vistas)) : "";
      const link = `href="${esc(v.url)}" data-found="abrir" title="${esc(t("abrir", nombre(s.id)))}"`;
      return `<article class="found-card" data-i="${i}">
        <a class="thumb-wrap" ${link} tabindex="-1"><span class="thumb-none">🎬</span>${v.foto ? `<img src="${esc(v.foto)}" alt="" loading="lazy" referrerpolicy="no-referrer">` : ""}${v.duracion ? `<span class="thumb-dur">${reloj(v.duracion)}</span>` : ""}</a>
        <div class="found-info">
          <a class="found-title" ${link}>${esc(v.titulo)}</a>
          <span class="video-card-meta">${esc([v.canal, cuantas].filter(Boolean).join(" · "))}</span>
          ${boton(v)}
        </div>
      </article>`;
    }

    function pintar(s) {
      s.el.hidden = !s.videos.length;
      if (s.videos.length < 5) s.todo = true; // entran todos
      s.el.className = `found-site${s.todo ? "" : " found-few"}`;
      s.el.innerHTML = `<h3>${esc(nombre(s.id))}${todos && s.buscado ? ` <small lang="zh-Hans">${esc(t("buscado", s.buscado))}</small>` : ""}</h3>
        <div class="found-grid">${s.videos.map((v, i) => tarjeta(s, v, i)).join("")}</div>`;
      pintarMas(s);
    }
    function pintarMas(s) {
      const antes = s.el.querySelector(".found-more");
      if (antes) antes.remove();
      if (s.todo && !s.mas) return;
      s.el.insertAdjacentHTML("beforeend", `<button type="button" class="btn btn-subtle btn-sm found-more" data-found="mas"${s.busca ? " disabled" : ""}>${esc(s.busca ? t("buscandoMas") : t("mas", nombre(s.id)))}</button>`);
    }
    function pintarCabeza() {
      const chino = (lista.find((s) => s.buscado) || {}).buscado;
      cabeza.innerHTML = `<div class="found-what"><h2>${esc(t("titulo", texto))}</h2>
          <p class="muted small">${esc(t(todos ? "cualquiera" : "soloChino"))}${chino && !todos ? ` · <span lang="zh-Hans">${esc(t("buscado", chino))}</span>` : ""}</p></div>
        <button type="button" class="btn btn-subtle btn-sm" data-found="idiomas">${esc(t(todos ? "aChino" : "aTodos"))}</button>
        <button type="button" class="btn btn-ghost btn-sm" data-found="cerrar">${esc(t("cerrar"))}</button>`;
    }
    function pintarPie() {
      const nombres = (l) => l.map((s) => nombre(s.id)).join(", ");
      const faltan = lista.filter((s) => s.busca && !s.pagina), fallaron = lista.filter((s) => s.fallo), dice = [];
      if (faltan.length) dice.push(esc(t("buscando", nombres(faltan))));
      else {
        if (!lista.some((s) => s.videos.length) && fallaron.length < lista.length) dice.push(esc(t(todos ? "nada" : "nadaEnChino")));
        if (fallaron.length) {
          const cual = fallaron.length === lista.length ? t("falloTodo") : t("fallo", nombres(fallaron));
          dice.push(`${esc(cual)} <button type="button" class="btn-link" data-found="otra">${esc(t("otraVez"))}</button>`);
        }
      }
      if (aviso()) dice.push(esc(aviso()));
      pie.innerHTML = dice.map((x) => `<p>${x}</p>`).join("");
    }

    async function traer(s) {
      const esta = vuelta, pagina = s.pagina + 1;
      s.busca = true;
      s.fallo = false;
      if (s.pagina) pintarMas(s);
      let d = null;
      try { d = await pedir(s.id, texto, pagina, todos); } catch { /* la PC no contestó */ }
      if (esta !== vuelta) return; // mientras tanto buscó otra cosa
      s.busca = false;
      if (!d || d.fallo) s.fallo = true;
      else {
        const desde = s.videos.length;
        d.videos.forEach((v) => { if (!s.videos.some((o) => o.url === v.url)) s.videos.push(v); });
        Object.assign(s, { pagina, mas: d.mas && (pagina === 1 || s.videos.length > desde), buscado: d.buscado });
        if (pagina === 1) pintar(s);
        else s.el.querySelector(".found-grid").insertAdjacentHTML("beforeend", s.videos.slice(desde).map((v, i) => tarjeta(s, v, desde + i)).join(""));
      }
      if (s.pagina) pintarMas(s);
      if (s.buscado) pintarCabeza();
      pintarPie();
    }

    /** Mientras se escribe: se busca en chino, y el traductor de la PC tarda en prenderse. */
    function escribiendo(que) {
      if (que.trim().length < 3 || Date.now() - alistado < 60000 || sitios().length < 2 || /[\u3400-\u9fff]/.test(que) || window.ZimuEnlaces.hayLink(que)) return;
      alistado = Date.now();
      pedir("preparar", "", 1, false).catch(() => {});
    }
    function buscar(que, enTodos = false) {
      vuelta += 1;
      texto = que.replace(/\s+/g, " ").trim().slice(0, 100);
      todos = enTodos;
      lista = sitios().filter((id) => todos || !SIN_CHINO.includes(id)).map((id) => ({ id, el: document.createElement("section"), videos: [], pagina: 0, todo: false }));
      lista.forEach((s) => { s.el.hidden = true; });
      lugar.replaceChildren(cabeza, ...lista.map((s) => s.el), pie);
      lugar.hidden = false;
      lista.forEach(traer);
      pintarCabeza();
      pintarPie();
      alCambiar(texto);
    }
    function cerrar() {
      if (lugar.hidden) return false;
      vuelta += 1;
      lista = [];
      lugar.hidden = true;
      lugar.replaceChildren();
      alCambiar("");
      return true;
    }

    lugar.addEventListener("click", async (e) => {
      const b = e.target.closest("[data-found]");
      if (!b) return;
      e.preventDefault();
      const que = b.dataset.found, s = lista.find((x) => x.el.contains(b));
      if (que === "cerrar") return cerrar();
      if (que === "idiomas") return buscar(texto, !todos);
      if (que === "otra") {
        lista.filter((x) => x.fallo).forEach(traer);
        return pintarPie();
      }
      if (que === "mas" && s.todo) return traer(s);
      if (que === "mas") {
        s.todo = true;
        s.el.classList.remove("found-few");
        return pintarMas(s);
      }
      const tarjeta_ = b.closest(".found-card"), v = s.videos[tarjeta_.dataset.i];
      const cambia = (x) => { Object.assign(v, x); tarjeta_.querySelector("button").outerHTML = boton(v); };
      if (que === "abrir") return abrir(v.url);
      if (que === "ver") return ver(v);
      cambia({ va: true });
      const nuevo = await agregar(v);
      cambia({ va: false, esta: nuevo, nuevo });
    });
    lugar.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.remove(); }, true); // sin foto: queda el dibujo

    return {
      buscar, cerrar, escribiendo,
      abierto: () => !lugar.hidden,
      /** Cambió el idioma de la pantalla. */
      repintar() { if (!lugar.hidden) { pintarCabeza(); lista.filter((s) => s.pagina).forEach(pintar); pintarPie(); } },
    };
  }

  return { crear, SITIOS };
})();
