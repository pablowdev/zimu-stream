/*
 * Hasta dónde viste cada video, para seguir desde ahí. Cada aparato guarda lo suyo y la PC junta lo de todos (vistos.py): vale lo último.
 * Es el mismo archivo en web/ y en android/app/src/main/assets/, y la tele usa el de la PC. Sin ?. ni ??: hay teles con navegadores de 2019.
 */
"use strict";
window.Vistos = (() => {
  const NOMBRE = "zimu_vistos", MAXIMO = 300;
  const CADA = 10000, CASI_NADA = 10000, ANTES = 3000; // en milisegundos
  let todo = null; // id -> { ms, dur, cuando }. Con ms en 0 no está empezado; con ms igual a dur, terminado
  let ultimo = { id: "", t: 0, ms: 0 }; // por dónde iba este aparato la última vez que miró

  function leer() {
    if (todo) return todo;
    try { todo = JSON.parse(localStorage.getItem(NOMBRE)); } catch (e) { /* no se entiende: empieza de nuevo */ }
    if (!todo || typeof todo !== "object") todo = {};
    return todo;
  }

  function guardar() {
    const ids = Object.keys(todo);
    if (ids.length > MAXIMO) ids.sort((a, b) => todo[b].cuando - todo[a].cuando).slice(MAXIMO).forEach((id) => { delete todo[id]; });
    try { localStorage.setItem(NOMBRE, JSON.stringify(todo)); } catch (e) { /* sin lugar: vale hasta que se cierre */ }
  }

  /** A la PC. Se queda con lo que ella contesta, que puede tener corregida la hora de este aparato. */
  function mandar(cuales, enviar) {
    Promise.resolve(enviar(cuales)).then((r) => {
      const quedo = (r && r.vistos) || {};
      Object.keys(cuales).forEach((id) => { if (quedo[id] && todo[id] === cuales[id]) todo[id] = quedo[id]; });
      guardar();
    }).catch(() => { /* sin la PC: sale la próxima vez que mande la lista (juntar) */ });
  }

  function poner(id, ms, dur, enviar) {
    const antes = de(id); // más nuevo que lo que conocía, aunque el reloj de este aparato atrase
    const x = { ms: Math.round(ms), dur: Math.round(dur), cuando: Math.max(Date.now(), antes ? antes.cuando + 1 : 0) };
    todo[id] = x;
    guardar();
    if (enviar) mandar({ [id]: x }, enviar);
  }

  const de = (id) => leer()[id] || null;

  /** Qué parte se vio, de 0 a 1. */
  const parte = (id) => { const x = de(id); return x && x.dur ? Math.min(1, x.ms / x.dur) : 0; };

  /** Desde dónde seguir, en milisegundos: un poco antes, para retomar el hilo. 0 si no está empezado o ya terminó. */
  const desde = (id) => { const x = de(id); return x && x.ms < x.dur ? Math.max(0, x.ms - ANTES) : 0; };

  /** Los que quedaron por la mitad, primero el último que se miró. */
  const empezados = (videos) => videos.filter((v) => parte(v.id) > 0 && parte(v.id) < 1).sort((a, b) => de(b.id).cuando - de(a.id).cuando);

  /**
   * El reproductor la llama todo el tiempo y anota cada 10 segundos. ya: ahora mismo, porque paró o lo cerró. fin: llegó al final.
   * enviar(vistos): se lo manda a la PC y devuelve lo que contesta.
   */
  function anotar(id, ms, dur, { ya, fin, enviar } = {}) {
    const ahora = Date.now(), antes = de(id);
    if (!(dur > 0) || !(ms >= 0)) return;
    if (!ya && !fin && ultimo.id === id && ahora - ultimo.t < CADA) return;
    if (!fin && ms < CASI_NADA) return; // recién empieza: sigue valiendo lo de antes
    const hasta = fin || dur - ms < Math.max(15000, dur * 0.03) ? dur : ms; // lo que falta son los títulos del final
    if (!fin && ultimo.id === id && Math.abs(hasta - ultimo.ms) < 1000) return; // sigue en pausa: mientras tanto lo pudo seguir en otro aparato
    const avanzo = !antes || hasta > antes.ms || antes.ms - hasta > ANTES; // si no, lo abrió y nada más
    ultimo = { id, t: avanzo ? ahora : 0, ms: hasta };
    if (!avanzo) return;
    poner(id, hasta, dur, enviar);
  }

  /** Verlo desde el principio, o sacarlo de los que quedaron por la mitad. */
  function deNuevo(id, enviar) {
    const x = de(id);
    if (x) poner(id, 0, x.dur, enviar);
  }

  /** Con cada lista de videos que manda la PC: se queda con lo último de cada uno y le manda lo que ella no tiene. Devuelve los que siguió en otro aparato. */
  function juntar(videos, enviar) {
    const faltan = {}, deOtros = [];
    leer();
    (videos || []).forEach((v) => {
      const aca = todo[v.id], alla = v.visto;
      if (alla && (!aca || alla.cuando > aca.cuando)) {
        todo[v.id] = alla;
        deOtros.push(v.id);
      } else if (aca && alla !== undefined && (!alla || aca.cuando > alla.cuando)) faltan[v.id] = aca; // undefined: una PC de antes de la 3.0
    });
    if (deOtros.length) guardar();
    if (enviar && Object.keys(faltan).length) mandar(faltan, enviar);
    return deOtros;
  }

  return { parte, desde, empezados, anotar, deNuevo, juntar, de };
})();
