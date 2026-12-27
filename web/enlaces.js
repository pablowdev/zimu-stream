// Encuentra los links de videos adentro de cualquier texto: lo que copia la app de Bilibili (con el título adelante), un mensaje, varios juntos.
// La lista es la misma para la PC (enlaces.py la lee de acá), la web y el celular (tiene una copia igual en sus assets).
// videos: cómo es el link y cómo se escribe siempre igual · cortos: hay que preguntar a dónde llevan · no: sitios que no se pueden
window.ZIMU_SITIOS = [
  {"id": "youtube", "nombre": "YouTube", "videos": [
    ["^(?:[a-z0-9-]+\\.)*youtube(?:-nocookie)?\\.com/(?:(?:watch|attribution_link)[^\\s#]*?(?:[?&]|%3F|%26)v(?:=|%3D)|shorts/|live/|embed/|v/|e/)([A-Za-z0-9_-]{11})", "https://www.youtube.com/watch?v=$1"],
    ["^youtu\\.be/([A-Za-z0-9_-]{11})", "https://www.youtube.com/watch?v=$1"]]},
  {"id": "bilibili", "nombre": "Bilibili", "videos": [
    ["^(?:[a-z0-9-]+\\.)*bilibili\\.com/\\S*?(BV1[1-9A-HJ-NP-Za-km-z]{9})\\S*?[?&]p=0*([2-9]|[1-9]\\d{1,3})(?!\\d)", "https://www.bilibili.com/video/$1?p=$2"],
    ["^(?:[a-z0-9-]+\\.)*bilibili\\.com/\\S*?(BV1[1-9A-HJ-NP-Za-km-z]{9})", "https://www.bilibili.com/video/$1"],
    ["^(?:[a-z0-9-]+\\.)*bilibili\\.com/video/(av\\d+)", "https://www.bilibili.com/video/$1"],
    ["^(?:[a-z0-9-]+\\.)*bilibili\\.com/bangumi/play/(ep\\d+)", "https://www.bilibili.com/bangumi/play/$1"]],
    "cortos": ["^(?:b23\\.tv|bili2233\\.cn)/[A-Za-z0-9]+"],
    "sueltos": [["(?:^|[^A-Za-z0-9])(BV1[1-9A-HJ-NP-Za-km-z]{9})(?![A-Za-z0-9])", "https://www.bilibili.com/video/$1"]]},
  {"id": "tiktok", "nombre": "TikTok", "videos": [
    ["^(?:[a-z0-9-]+\\.)*tiktok\\.com/(@[\\w.-]*)/video/(\\d+)", "https://www.tiktok.com/$1/video/$2"]],
    "cortos": ["^(?:vm|vt)\\.tiktok\\.com/[A-Za-z0-9]+", "^(?:www\\.)?tiktok\\.com/t/[A-Za-z0-9]+"]},
  {"id": "instagram", "nombre": "Instagram", "videos": [
    ["^(?:[a-z0-9-]+\\.)*instagram\\.com/(?:(?!share/)[\\w.]+/)?(?:p|reels?|tv)/(?!audio/)([\\w-]+)", "https://www.instagram.com/p/$1/"]],
    "cortos": ["^(?:[a-z0-9-]+\\.)*instagram\\.com/share/(?:(?:p|reel)/)?[\\w-]+"]},
  {"id": "facebook", "nombre": "Facebook", "videos": [
    ["^(?:[a-z0-9-]+\\.)*facebook\\.com/reel/(\\d+)", "https://www.facebook.com/reel/$1"],
    ["^(?:[a-z0-9-]+\\.)*facebook\\.com/(?:watch/?(?:live/?)?|video\\.php)\\?(?:[^\\s#]*&)?v=(\\d+)", "https://www.facebook.com/watch/?v=$1"],
    ["^(?:[a-z0-9-]+\\.)*facebook\\.com/[^/?#\\s]+/videos/(?:[^/?#\\s]+/)?(\\d+)", "https://www.facebook.com/watch/?v=$1"]],
    "cortos": ["^fb\\.watch/[\\w-]+", "^(?:[a-z0-9-]+\\.)*facebook\\.com/share/[vr]/[\\w-]+"]},
  {"id": "x", "nombre": "X", "videos": [
    ["^(?:[a-z0-9-]+\\.)*(?:twitter|x)\\.com/(?:i/web|\\w+)/status(?:es)?/(\\d+)", "https://x.com/i/status/$1"]]},
  {"id": "twitch", "nombre": "Twitch", "videos": [
    ["^(?:[a-z0-9-]+\\.)*twitch\\.tv/(?:videos|\\w+/v(?:ideo)?)/(\\d+)", "https://www.twitch.tv/videos/$1"],
    ["^clips\\.twitch\\.tv/([\\w-]+)", "https://clips.twitch.tv/$1"],
    ["^(?:[a-z0-9-]+\\.)*twitch\\.tv/\\w+/clip/([\\w-]+)", "https://clips.twitch.tv/$1"]]},
  {"id": "ted", "nombre": "TED", "videos": [
    ["^(?:[a-z0-9-]+\\.)*ted\\.com/talks/(?:lang/[a-z-]+/)?([\\w-]+)", "https://www.ted.com/talks/$1"]]},
  {"id": "acfun", "nombre": "AcFun", "videos": [
    ["^(?:[a-z0-9-]+\\.)*acfun\\.cn/v/(?:\\?(?:[^\\s#]*&)?ac=|ac)(\\d+(?:_\\d+)?)", "https://www.acfun.cn/v/ac$1"]]},
  {"id": "weibo", "nombre": "Weibo", "videos": [
    ["^(?:[a-z0-9-]+\\.)*weibo\\.(?:com|cn)/tv/show/(\\d+(?::|%3A)\\w+)", "https://weibo.com/tv/show/$1"],
    ["^(?:video|h5\\.video)\\.weibo\\.com/show(?:/|\\?(?:[^\\s#]*&)?fid=)(\\d+(?::|%3A)\\w+)", "https://weibo.com/tv/show/$1"],
    ["^(?:www\\.)?weibo\\.com/(\\d+)/([A-Za-z0-9]{9})(?![A-Za-z0-9])", "https://weibo.com/$1/$2"],
    ["^m\\.weibo\\.cn/(?:status|detail)/(\\w+)", "https://m.weibo.cn/detail/$1"]],
    "cortos": ["^t\\.cn/[A-Za-z0-9]+"]},
  {"id": "zhihu", "nombre": "Zhihu", "videos": [
    ["^(?:www\\.)?zhihu\\.com/zvideo/(\\d+)", "https://www.zhihu.com/zvideo/$1"]]},
  {"id": "tencent", "nombre": "Tencent Video", "videos": [
    ["^(?:m\\.)?v\\.qq\\.com/x/cover/(\\w+)/(\\w+)\\.html", "https://v.qq.com/x/cover/$1/$2.html"],
    ["^(?:m\\.)?v\\.qq\\.com/x/page/(\\w+)\\.html", "https://v.qq.com/x/page/$1.html"],
    ["^(?:m\\.)?v\\.qq\\.com/\\S*?[?&]vid=(\\w+)", "https://v.qq.com/x/page/$1.html"]]},
  {"id": "mgtv", "nombre": "Mango TV", "videos": [
    ["^(?:www\\.|w\\.)?mgtv\\.com/((?:[bv]/(?:\\d+/)*(?:f/)?|s/)\\d+)\\.html", "https://www.mgtv.com/$1.html"]]},
  {"id": "sohu", "nombre": "Sohu", "videos": [
    ["^((?:my\\.)?tv\\.sohu\\.com/(?:(?:us|pl)/\\d+|\\d{8})/\\w+\\.shtml)", "https://$1"],
    ["^(tv\\.sohu\\.com/v/[\\w=]+\\.html)", "https://$1"]]},
  {"id": "cctv", "nombre": "CCTV", "videos": [
    ["^((?:[a-z0-9-]+\\.)*(?:cctv|cntv)\\.(?:com|cn)/[^\\s?#]*?(?:VIDE|VIDA|ARTI)\\w+\\.shtml)", "https://$1"]]},
  {"id": "cgtn", "nombre": "CGTN", "videos": [
    ["^(news\\.cgtn\\.com/news/[^\\s?#]+/index\\.html)", "https://$1"]]},
  {"id": "niconico", "nombre": "Niconico", "videos": [
    ["^(?:[a-z0-9-]+\\.)*nicovideo\\.jp/watch/((?:[a-z]{2})?\\d+)", "https://www.nicovideo.jp/watch/$1"],
    ["^nico\\.ms/((?:[a-z]{2})?\\d+)", "https://www.nicovideo.jp/watch/$1"]]},
  {"id": "odysee", "nombre": "Odysee", "videos": [
    ["^odysee\\.com/(@[^/?#\\s]+/[^/?#\\s]+)", "https://odysee.com/$1"]]},
  {"id": "bluesky", "nombre": "Bluesky", "videos": [
    ["^bsky\\.app/profile/([\\w.:%-]+)/post/(\\w+)", "https://bsky.app/profile/$1/post/$2"]]},
  {"id": "rtve", "nombre": "RTVE Play", "videos": [
    ["^(?:www\\.)?rtve\\.es/((?:play|alacarta)/videos/[^?#\\s]+/\\d+)", "https://www.rtve.es/$1/"]]},
  {"id": "archive", "nombre": "Internet Archive", "videos": [
    ["^(?:www\\.)?archive\\.org/(?:details|embed)/([\\w.-]+)", "https://archive.org/details/$1"]]},
  {"id": "streamable", "nombre": "Streamable", "videos": [
    ["^(?:www\\.)?streamable\\.com/(?:[eos]/)?(\\w+)", "https://streamable.com/$1"]]},
  {"id": "dropbox", "nombre": "Dropbox", "videos": [
    ["^(?:www\\.)?dropbox\\.com/((?:s|scl/fi)/[^\\s?#]+\\.(?:mp4|mkv|mov|m4v|webm)(?:\\?[^\\s#]*)?)", "https://www.dropbox.com/$1"]]},
  {"id": "lista", "nombre": "YouTube", "no": ["^(?:[a-z0-9-]+\\.)*youtube\\.com/playlist\\?"]},
  {"id": "douyin", "nombre": "Douyin", "no": ["^(?:[a-z0-9-]+\\.)*(?:ies)?douyin\\.com/"]},
  {"id": "xiaohongshu", "nombre": "Xiaohongshu", "no": ["^(?:[a-z0-9-]+\\.)*(?:xiaohongshu|xhslink|rednote)\\.com/"]},
  {"id": "vimeo", "nombre": "Vimeo", "no": ["^(?:[a-z0-9-]+\\.)*vimeo\\.com/"]},
  {"id": "dailymotion", "nombre": "Dailymotion", "no": ["^(?:[a-z0-9-]+\\.)*(?:dailymotion\\.com|dai\\.ly)/"]},
  {"id": "youku", "nombre": "Youku", "no": ["^(?:[a-z0-9-]+\\.)*youku\\.(?:com|tv)/"]},
  {"id": "iqiyi", "nombre": "iQIYI", "no": ["^(?:[a-z0-9-]+\\.)*(?:iqiyi|iq)\\.com/"]},
  {"id": "kuaishou", "nombre": "Kuaishou", "no": ["^(?:[a-z0-9-]+\\.)*kuaishou\\.com/"]},
  {"id": "ixigua", "nombre": "Xigua", "no": ["^(?:[a-z0-9-]+\\.)*ixigua\\.com/"]},
  {"id": "reddit", "nombre": "Reddit", "no": ["^(?:[a-z0-9-]+\\.)*(?:reddit\\.com|redd\\.it)/"]},
  {"id": "netflix", "nombre": "Netflix", "no": ["^(?:[a-z0-9-]+\\.)*netflix\\.com/"]}
];

window.ZimuEnlaces = (() => {
  "use strict";
  const LINK = /(?:https?:\/\/)?(?:[a-z0-9-]+\.)+[a-z]{2,}\/(?:(?!https?:\/\/)[^\s<>"])*/gi;
  const sitios = window.ZIMU_SITIOS.map((s) => ({
    id: s.id,
    nombre: s.nombre,
    videos: (s.videos || []).map(([r, u]) => [new RegExp(r), u]),
    sueltos: (s.sueltos || []).map(([r, u]) => [new RegExp(r), u]),
    cortos: (s.cortos || []).map((r) => new RegExp(r)),
    no: (s.no || []).map((r) => new RegExp(r)),
  }));
  const escribir = (molde, m) => molde.replace(/\$(\d)/g, (_, n) => m[n] || "").replace(/%3A/gi, ":");

  // {id, nombre, url} del video. Si es un link corto, con corto: true; si es de un sitio que no se puede, con no: true
  function reconocer(crudo) {
    const link = String(crudo).replace(/^https?:\/\//i, "").replace(/^[^/]+/, (h) => h.toLowerCase());
    for (const s of sitios) {
      for (const [r, molde] of s.videos) {
        const m = link.match(r);
        if (m) return { id: s.id, nombre: s.nombre, url: escribir(molde, m) };
      }
      const corto = s.cortos.map((r) => link.match(r)).find(Boolean);
      if (corto) return { id: s.id, nombre: s.nombre, url: "https://" + corto[0], corto: true };
      if (s.no.some((r) => r.test(link))) return { id: s.id, nombre: s.nombre, url: "https://" + link, no: true };
    }
    return null;
  }

  // Todos los videos del texto, sin repetir
  function buscar(texto) {
    const t = String(texto || "").slice(0, 20000);
    let vistos = (t.match(LINK) || []).map(reconocer).filter(Boolean);
    if (!vistos.length) {
      vistos = sitios.flatMap((s) => s.sueltos.map(([r, molde]) => {
        const m = t.match(r);
        return m && { id: s.id, nombre: s.nombre, url: escribir(molde, m) };
      })).filter(Boolean);
    }
    return vistos.filter((v, i) => vistos.findIndex((o) => o.url === v.url) === i);
  }

  /** Si hay algún link, aunque no sea de un sitio conocido: lo demás son palabras para buscar. */
  const hayLink = (texto) => (String(texto).match(LINK) || []).length > 0 || buscar(texto).length > 0;

  // El título que viene en el mismo texto: 【título-哔哩哔哩】 https://b23.tv/…
  function titulo(texto) {
    const m = String(texto || "").match(/【([^】]{2,200})】/);
    return m ? m[1].replace(/[-_ ]*哔哩哔哩.*$/, "").trim() : "";
  }

  return { buscar, hayLink, reconocer, titulo, nombres: sitios.filter((s) => s.videos.length).map((s) => s.nombre) };
})();
