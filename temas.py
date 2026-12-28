"""Pasa al chino lo que se escribe en el buscador, en el momento. La IA lo hace mejor, pero dormida tarda hasta un minuto en prenderse, y hay PC
que no la tienen: con esto lo que se busca siempre («recetas de pollo», «gatos») sale enseguida.

Primero los temas de aca, dichos como los busca la gente en China, y despues el diccionario de la app, al reves. Si hay una palabra que no
esta en ninguno de los dos, no adivina: devuelve "" y se espera a la IA.
"""
import re
import unicodedata

# chino: como se dice en español y en ingles, en singular (los plurales salen solos) y sin acentos
TEMAS = {
    "做法": "receta, como hacer, como cocinar, como preparar, recipe, how to make, how to cook", "美食": "comida, gastronomia, food",
    "街头美食": "comida callejera, comida de la calle, comida al paso, street food", "做饭": "cocinar, cocina, cook, cooking",
    "面条": "fideo, tallarin, noodle", "饺子": "dumpling, jiaozi, empanadita china", "火锅": "hot pot, hotpot", "米饭": "arroz, rice", "茶": "te, tea",
    "面包": "pan, bread", "蛋糕": "torta, pastel, cake", "甜点": "postre, dessert", "鸡肉": "pollo, chicken", "猪肉": "cerdo, chancho, pork",
    "牛肉": "carne, carne de vaca, beef", "鱼": "pescado, fish", "蔬菜": "verdura, vegetable", "水果": "fruta, fruit", "早餐": "desayuno, breakfast",
    "旅行": "viaje, viajar, turismo, travel, traveling, trip", "城市": "ciudad, city", "农村": "campo, pueblo, aldea, countryside, village",
    "农村生活": "vida en el campo, vida de campo, vida rural, country life, rural life, village life",
    "生活": "vida, vivir, life, living", "一天": "dia, day", "我的一天": "mi dia, my day, un dia en la vida, un dia de mi vida, day in the life, a day in my life",
    "日常生活": "vida diaria, vida cotidiana, dia a dia, rutina, daily life, everyday life, routine", "北京": "pekin, beijing", "上海": "shanghai",
    "广州": "guangzhou, canton", "深圳": "shenzhen", "成都": "chengdu", "重庆": "chongqing", "西安": "xian, xi'an", "杭州": "hangzhou", "香港": "hong kong",
    "台湾": "taiwan", "西藏": "tibet", "新疆": "xinjiang", "云南": "yunnan", "四川": "sichuan", "哈尔滨": "harbin", "武汉": "wuhan",
    "中国": "china, chino, chinese", "长城": "muralla china, gran muralla, gran muralla china, great wall", "故宫": "ciudad prohibida, forbidden city",
    "春节": "ano nuevo chino, ano nuevo lunar, festival de primavera, chinese new year, lunar new year, spring festival", "历史": "historia, history",
    "文化": "cultura, culture", "书法": "caligrafia, calligraphy", "功夫": "kung fu, arte marcial, martial art", "太极拳": "tai chi, taichi",
    "中医": "medicina china, medicina tradicional china, chinese medicine", "京剧": "opera china, opera de pekin, peking opera, beijing opera",
    "学中文": "aprender chino, estudiar chino, aprender mandarin, clase de chino, curso de chino, chino para principiantes, learn chinese, "
              "learning chinese, study chinese, learn mandarin, chinese lesson, chinese for beginners",
    "中文听力": "escuchar chino, comprension auditiva, chinese listening, listening practice", "汉字": "caracter chino, caracteres chinos, caracter, chinese character, character",
    "学": "aprender, estudiar, learn, study", "唐人街": "barrio chino, chinatown", "可爱": "tierno, lindo, cute",
    "动画片": "dibujo animado, dibujito, animacion, caricatura, pelicula animada, cartoon, animation", "动漫": "anime",
    "儿童": "nino, chico, nene, infantil, kid, children, child", "宝宝": "bebe, baby",
    "儿歌": "cancion infantil, cancion para chicos, cancion para ninos, nursery rhyme, kids song", "故事": "cuento, relato, story, tale",
    "睡前故事": "cuento para dormir, bedtime story", "小猪佩奇": "peppa pig, peppa", "电影": "pelicula, cine, movie, film",
    "电视剧": "serie, novela, telenovela, drama, tv series, tv show, soap opera", "古装剧": "drama historico, novela de epoca, historical drama, costume drama",
    "喜剧": "comedia, comedy", "搞笑": "gracioso, chistoso, divertido, humor, chiste, funny, joke", "脱口秀": "stand up, monologo, stand up comedy",
    "综艺": "programa de entretenimiento, reality, variety show, reality show", "纪录片": "documental, documentary", "新闻": "noticia, noticiero, news",
    "采访": "entrevista, interview", "街头采访": "entrevista en la calle, entrevista callejera, street interview", "播客": "podcast", "音乐": "musica, music",
    "歌曲": "cancion, song", "跳舞": "baile, bailar, danza, dance, dancing", "科技": "tecnologia, technology, tech", "手机": "celular, movil, telefono, phone, smartphone",
    "电脑": "computadora, compu, ordenador, computer, laptop", "人工智能": "inteligencia artificial, ia, ai, artificial intelligence", "机器人": "robot",
    "宇宙": "universo, espacio, universe, space", "汽车": "auto, coche, carro, car", "电动汽车": "auto electrico, electric car", "摩托车": "moto, motorcycle",
    "高铁": "tren bala, tren rapido, tren de alta velocidad, bullet train, high speed train", "火车": "tren, train", "飞机": "avion, plane, airplane",
    "地铁": "subte, metro, subway", "游戏": "juego, videojuego, game, gaming, video game", "足球": "futbol, soccer, football",
    "篮球": "basquet, basketball, baloncesto", "乒乓球": "ping pong, tenis de mesa, table tennis", "健身": "gimnasia, gimnasio, ejercicio, entrenamiento, workout, exercise, gym, fitness",
    "瑜伽": "yoga", "减肥": "adelgazar, bajar de peso, dieta, lose weight, diet", "健康": "salud, health", "化妆": "maquillaje, makeup",
    "穿搭": "ropa, moda, fashion, outfit, clothes", "购物": "compra, shopping", "菜市场": "mercado, feria, market", "猫咪": "gato, gatito, cat, kitten",
    "狗狗": "perro, perrito, dog, puppy", "宠物": "mascota, pet", "大熊猫": "panda, oso panda, giant panda", "大自然": "naturaleza, nature", "风景": "paisaje, landscape, scenery",
    "钓鱼": "pesca, pescar, fishing", "种菜": "huerta, jardineria, gardening, vegetable garden", "手工": "manualidad, artesania, craft, diy",
    "画画": "dibujar, dibujo, pintar, pintura, drawing, painting", "装修": "decoracion, remodelacion, refaccion, renovation, home decor", "大学": "universidad, university, college",
    "做生意": "negocio, emprender, business", "爱情": "amor, romance, romantico, love", "恐怖": "terror, miedo, horror, scary", "科幻": "ciencia ficcion, science fiction, sci-fi",
    "动作片": "pelicula de accion, action movie", "魔术": "magia, magic", "天气": "clima, weather", "圣诞节": "navidad, christmas", "婚礼": "casamiento, boda, wedding",
}
SOLAS = {"chino": "中文", "mandarin": "中文", "chinese": "中文"}  # si no se escribio nada mas, es el idioma
ARTICULOS = set("a an el la las los the un una unas unos".split())
VACIAS = set("about al and como con de del e en for from how i in lo mi mis mirar my o of on or para por que se sobre su sus to tu tus u ver video watch what with y".split())
IGUAL = re.compile(r"\d+|hsk\d*|vlog|asmr|4k|tiktok|bilibili")  # alla se escribe asi
ENLACES = set("about for from in of para with".split())  # en ingles, lo que va despues de estas es lo que en chino va adelante
_indice = {}


def _llano(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c))


def _formas(palabras):
    """Como vino y como esta en el diccionario: "recetas" -> "receta", "peces" -> "pez", "stories" -> "story", "cocinando" -> "cocinar", "roja" -> "rojo"."""
    yield " ".join(palabras)
    for sin, pone in (("s", ""), ("es", ""), ("ces", "z"), ("ies", "y"), ("ando", "ar"), ("iendo", "er"), ("iendo", "ir"), ("ing", ""), ("ing", "e"), ("as", "o"), ("a", "o")):
        yield " ".join(p[:-len(sin)] + pone if p.endswith(sin) and len(p) - len(sin) >= (2 if pone == "z" else 3) else p for p in palabras)


def _dar_vuelta(glosas):
    """[(palabra en chino, que tan rara es, [significados])] -> {significado: palabra}. Gana la mas comun de las que quieren decir eso antes que nada."""
    mejor = {}
    for chino, rara, significados in glosas:
        for i, x in enumerate(x for s in significados for x in re.split("[;,/]", re.sub(r"\([^)]*\)", "", s))):
            x = re.sub(r"^(to|an?|the|el|las?|los|unas?|unos?) ", "", _llano(x).strip(" .!?¿¡"))
            puntos = rara * (1, 4, 20)[min(i, 2)] * (5 if len(chino) == 1 else 1)  # una letra sola suele querer decir muchas cosas
            if x and puntos < mejor.get(x, (float("inf"),))[0]:
                mejor[x] = puntos, chino
    return {x: chino for x, (_, chino) in mejor.items()}


def _palabras(texto):
    return [x for x in re.findall(r"[^\W_]+(?:'[^\W_]+)?", re.sub(r"\bhsk (?=\d)", "hsk", _llano(texto))) if x not in ARTICULOS]


_temas = {" ".join(_palabras(x)): z for z, dichos in TEMAS.items() for x in dichos.split(",")}


def exacto(texto):
    """El texto en chino si es, entero, uno de los temas: nadie lo va a decir mejor. Si no, ""."""
    p = _palabras(texto)
    return (SOLAS.get(p[0]) if len(p) == 1 else None) or next((_temas[f] for f in _formas(p) if f in _temas), "")


def al_chino(texto, idioma, glosas):
    """El texto en chino, palabra por palabra, o "" si alguna no esta. glosas(): lo que sabe el diccionario de la app en ese idioma; se pide una vez."""
    listo, palabras = exacto(texto), _palabras(texto)
    if listo:
        return listo
    if idioma not in _indice:
        _indice[idioma] = _dar_vuelta(glosas())
    partes, i = [[]], 0  # en chino lo principal va al final: "historia de China" y "history of China" son 中国历史, y "chinese history" tambien
    while i < len(palabras):
        for n in range(min(5, len(palabras) - i), 0, -1):  # primero lo mas largo: "vida en el campo" no es "vida" y "campo"
            tramo = palabras[i:i + n]
            esta = next((d[f] for d in (_temas, _indice[idioma]) for f in _formas(tramo) if f in d and (n > 1 or f not in VACIAS)), "")
            if n == 1 and IGUAL.fullmatch(tramo[0]):
                esta = tramo[0].upper() if tramo[0][:3] in ("hsk", "4k") else tramo[0]
            if esta or n == 1 and next((True for f in _formas(tramo) if f in VACIAS), False):
                break
        else:
            return ""
        if idioma == "es" or tramo[0] in ENLACES or partes[-1] and partes[-1][-1] == "做法":
            partes.append([])
        if esta and not any(esta in p for p in partes):
            partes[-1].append(esta)
        i += n
    return "".join(x for p in reversed(partes) for x in p)
