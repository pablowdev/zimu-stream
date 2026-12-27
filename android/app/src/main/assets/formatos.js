/*
 * Que copia necesita este equipo para mostrar un video (ver copias.py): 0, ninguna; 1, con el sonido en AAC; 2, tambien con la imagen en
 * H.264. Se pregunta antes de abrirlo y otra vez si da error. Es el mismo archivo en web/ y en android/app/src/main/assets/.
 */
"use strict";
window.Formatos = (() => {
  const IMAGEN = {
    h264: 'video/mp4; codecs="avc1.640028"', vp8: 'video/webm; codecs="vp8"', vp9: 'video/webm; codecs="vp9"',
    hevc: 'video/mp4; codecs="hvc1.1.6.L120.90"', av1: 'video/mp4; codecs="av01.0.08M.08"',
  };
  const IMAGEN_10 = {
    vp9: 'video/webm; codecs="vp09.02.41.10"', hevc: 'video/mp4; codecs="hvc1.2.4.L120.90"', av1: 'video/mp4; codecs="av01.0.08M.10"',
  };
  const SONIDO = {
    aac: 'audio/mp4; codecs="mp4a.40.2"', mp3: "audio/mpeg", opus: 'audio/webm; codecs="opus"', vorbis: 'audio/webm; codecs="vorbis"',
    flac: "audio/flac", ac3: 'audio/mp4; codecs="ac-3"', eac3: 'audio/mp4; codecs="ec-3"',
  };
  const ARCHIVOS = ["mp4", "m4v", "mov", "mkv", "webm"];
  const EN_MP4 = ["h264", "hevc", "av1", "vp9"]; // las que se pueden dejar como estan en la copia 1

  const puede = (tipo) => Boolean(tipo && document.createElement("video").canPlayType(tipo));

  function haceFalta(f) {
    if (!f || !f.imagen) return 0;
    if (!puede((f.bits > 8 && IMAGEN_10[f.imagen]) || IMAGEN[f.imagen])) return 2;
    const sonido = !f.sonido || f.sonido.startsWith("pcm_") || puede(SONIDO[f.sonido]);
    return sonido && ARCHIVOS.includes(f.archivo) ? 0 : EN_MP4.includes(f.imagen) ? 1 : 2;
  }

  /** La que sigue, si con esta no se pudo ver. null: no hay mas. */
  function siguiente(f, cual) {
    return cual >= 2 ? null : cual === 0 && f && EN_MP4.includes(f.imagen) ? 1 : 2;
  }

  /**
   * La direccion para verlo aca: { url, cual }. Si hace falta una copia, la pide y espera; url queda vacia si ya no hace falta esperar.
   * api(metodo, ruta) le pide a la PC; avisar(porciento) cuenta cuanto lleva; sigue() dice si todavia lo estan esperando.
   */
  async function direccion(v, desde, api, avisar, sigue) {
    const falta = Math.max(desde, haceFalta(v.formato));
    if (!falta) return { url: v.video_url, cual: 0 };
    const cual = (v.copias || []).find((n) => n >= falta) || falta;
    const ruta = `/api/web/video/${encodeURIComponent(v.id)}/copia/${cual}`;
    for (let c = await api("POST", ruta); !c.lista; c = await api("GET", ruta)) {
      if (c.error) throw new Error(c.error);
      avisar(c.progreso || 0);
      await new Promise((listo) => setTimeout(listo, 1500));
      if (!sigue()) return { url: "", cual };
    }
    return { url: `/youtube/copia/${encodeURIComponent(v.id)}.${cual}.mp4`, cual };
  }

  return { haceFalta, siguiente, direccion };
})();
