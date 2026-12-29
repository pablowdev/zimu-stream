# Zimu Stream

![Zimu Stream](https://zimu.stream/img/portada-en.jpg)

**Learn Chinese with videos you love.** · [En español](#en-español)

YouTube and Bilibili videos, movies and series, with Chinese, pinyin and English or Spanish subtitles at once. Tap a word to see what it means, and take each video's words to Anki. On your PC, your phone and your TV. It's free and you don't need an account.

**[Website](https://zimu.stream/en/)** · **[Windows 10/11](https://zimu.stream/windows)** · **[Linux](#linux)** · **[Android](https://zimu.stream/android)** · **Android TV:** open the “Downloader” app on your TV and type `zimu.stream/tv`

- **Three subtitles at once:** simplified Chinese, pinyin with a color for each tone, and English or Spanish. Hide the ones you no longer need. If the video has no Chinese subtitles, your PC listens to it and writes them.
- **Every word explained:** how it's read, what it means and its HSK level, and flashcards to review it, in the app or in Anki.
- **Online videos and your own files:** YouTube, Bilibili, TikTok and 20 more sites, or any video on your PC.
- **A search for videos in Chinese:** type what you want to watch in English and get videos spoken in Chinese, from YouTube, Bilibili and 3 more sites, on your PC, your phone or your TV.
- **And for everything else you watch, subtitles on time:** it uses the ones that exist, syncs them if they're off, translates them with AI, or writes them from scratch by listening to the video. Everything runs on your PC.
- **In Stremio too:** its addon brings the three subtitles to Chinese movies and series, and one on time to all the others, with or without RealDebrid.

## En español

![Zimu Stream](https://zimu.stream/img/portada-es.jpg)

**Aprendé chino mirando lo que te gusta.**

Videos de YouTube y Bilibili, películas y series, con los subtítulos en chino, pinyin y español o inglés a la vez. Tocás una palabra y ves qué significa, y las de cada video se hacen tarjetas para Anki. En la PC, el celular y la tele. Es gratis y no hace falta crear una cuenta.

**[Página](https://zimu.stream/es/)** · **[Windows 10/11](https://zimu.stream/windows)** · **[Linux](#linux)** · **[Android](https://zimu.stream/android)** · **Android TV:** en la tele, abrí la app «Downloader» y escribí `zimu.stream/tv`

- **Tres subtítulos a la vez:** chino simplificado, pinyin con un color para cada tono y español o inglés. Escondés los que ya no necesitás. Si el video no los tiene en chino, tu PC lo escucha y los escribe.
- **Cada palabra, explicada:** cómo se lee, qué significa y su nivel de HSK, y tarjetas para repasarla, en la app o en Anki.
- **Videos de internet y tus propios archivos:** YouTube, Bilibili, TikTok y 20 sitios más, o cualquier video de tu PC.
- **Un buscador de videos en chino:** escribís en español qué querés ver y te trae videos hablados en chino, de YouTube, Bilibili y 3 sitios más, en la PC, el celular o la tele.
- **Y para todo lo demás que mires, subtítulos a tiempo:** usa los que ya existen, los acomoda si van corridos, los traduce con inteligencia artificial o los escribe desde cero escuchando el video. Todo en tu PC.
- **También en Stremio:** su addon lleva los tres subtítulos a las películas y series chinas, y uno a tiempo a todas las demás, con o sin RealDebrid.

## Instalación en Windows / Installing on Windows

1. Descargá y abrí **`Zimu-Stream-Setup.exe`** y tocá **«Instalar Zimu Stream»**. / Download and open it, then click **Install Zimu Stream**.
2. Abrí **Zimu Stream** desde el Escritorio. / Open **Zimu Stream** from your Desktop.

## Linux

```sh
curl -fsSL https://zimu.stream/linux | sh
```

Se instala en tu carpeta personal, sin permisos de administrador. / It installs in your home folder, with no admin rights.

## Créditos y licencias / Credits

- Videos: `yt-dlp`, `ffmpeg`.
- Transcripción / Transcription: `faster-whisper`.
- Traducción / Translation: `Index-Translate-9B` o `Hy-MT3-1.8B` (Apache 2.0) con `llama.cpp` (MIT); Argos Translate (`ctranslate2`, `sentencepiece`).
- Chino / Chinese: `complete-hsk-vocabulary` (MIT), `pypinyin`, `jieba`, `opencc`, `zhconv`.
