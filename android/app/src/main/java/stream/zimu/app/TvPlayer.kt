package stream.zimu.app

import android.content.Context
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.MediaPlayer
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Log
import android.view.Gravity
import android.view.SurfaceHolder
import android.view.SurfaceView
import android.view.View
import android.view.ViewGroup
import android.widget.FrameLayout

/**
 * El reproductor de la tele: el del propio Android, en la capa de video del aparato y debajo de la pantalla web. Asi el video se ve con toda
 * la calidad de la tele y los subtitulos se dibujan arriba. Se maneja desde el hilo de la pantalla; [state] se lee desde cualquiera.
 */
class TvPlayer(private val view: SurfaceView, private val onEvent: (String) -> Unit) : SurfaceHolder.Callback {
    private class Snapshot(val pos: Int, val dur: Int, val playing: Boolean, val loading: Boolean, val speed: Float) {
        val at = SystemClock.uptimeMillis()
    }

    @Volatile private var last: Snapshot? = null

    /** Por donde va, en este instante: los subtitulos se guian con esto. */
    val state: String
        get() {
            val s = last ?: return "{}"
            val pos = if (s.playing && !s.loading) s.pos + ((SystemClock.uptimeMillis() - s.at) * s.speed).toInt() else s.pos
            return """{"pos":$pos,"dur":${s.dur},"va":${s.playing},"carga":${s.loading}}"""
        }
    val isOpen get() = url != null
    val isPlaying get() = last?.playing == true

    private var url: String? = null
    private var player: MediaPlayer? = null
    private var ready = false
    private var wanted = false // el usuario quiere que ande: puede faltar que termine de cargar
    private var speed = 1f
    private var position = 0
    private var seeking = -1
    private var nextSeek = -1
    private var loading = false
    private val main = Handler(Looper.getMainLooper())
    private val audio = view.context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    private val focus = AudioManager.OnAudioFocusChangeListener { if (it < 0) pause() } // empezo a sonar otra cosa en la tele

    private val tick = object : Runnable {
        override fun run() {
            publish()
            main.postDelayed(this, 100)
        }
    }

    init {
        view.holder.addCallback(this)
    }

    fun open(address: String, fromMs: Int, withSpeed: Float) {
        close()
        url = address
        position = fromMs
        speed = withSpeed
        wanted = true
        loading = true
        view.visibility = View.VISIBLE
        if (view.holder.surface.isValid) load()
        tick.run()
    }

    override fun surfaceCreated(holder: SurfaceHolder) {
        if (url != null && player == null) load()
    }

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) = Unit

    override fun surfaceDestroyed(holder: SurfaceHolder) = release()

    private fun load() {
        val mp = MediaPlayer()
        player = mp
        try {
            mp.setDisplay(view.holder)
            mp.setAudioAttributes(
                AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MOVIE).build()
            )
            mp.setScreenOnWhilePlaying(true)
            mp.setOnVideoSizeChangedListener { _, w, h -> fit(w, h) }
            mp.setOnPreparedListener {
                ready = true
                loading = false
                if (position > 0) seek(position)
                if (wanted) play()
                onEvent("lista")
            }
            mp.setOnSeekCompleteListener {
                seeking = -1
                val next = nextSeek
                nextSeek = -1
                if (next >= 0) seek(next)
            }
            mp.setOnInfoListener { _, what, _ ->
                if (what == MediaPlayer.MEDIA_INFO_BUFFERING_START) loading = true
                if (what == MediaPlayer.MEDIA_INFO_BUFFERING_END || what == MediaPlayer.MEDIA_INFO_VIDEO_RENDERING_START) loading = false
                false
            }
            mp.setOnCompletionListener {
                wanted = false
                publish()
                onEvent("fin")
            }
            mp.setOnErrorListener { _, what, extra ->
                fail("$what/$extra")
                true
            }
            mp.setDataSource(url)
            mp.prepareAsync()
        } catch (e: Exception) {
            fail(e.toString())
        }
    }

    private fun fail(why: String) {
        Log.w("ZimuStream", "El reproductor de la tele no pudo: $why")
        release()
        onEvent("error")
    }

    /** El video entero en la pantalla, sin deformarlo. */
    private fun fit(w: Int, h: Int) {
        val box = view.parent as ViewGroup
        if (w <= 0 || h <= 0 || box.width <= 0) return
        val scale = minOf(box.width / w.toFloat(), box.height / h.toFloat())
        view.layoutParams = FrameLayout.LayoutParams((w * scale + 0.5f).toInt(), (h * scale + 0.5f).toInt(), Gravity.CENTER)
    }

    fun play() {
        wanted = true
        val mp = player ?: return
        if (!ready) return
        @Suppress("DEPRECATION")
        audio.requestAudioFocus(focus, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN)
        mp.start()
        applySpeed(mp)
        publish()
    }

    fun pause() {
        wanted = false
        if (ready) player?.pause()
        publish()
    }

    fun seek(ms: Int) {
        position = ms
        val mp = player ?: return
        if (!ready) return
        if (seeking >= 0) { // todavia esta yendo a otro lado: despues va a este, sin pasar por los del medio
            nextSeek = ms
            return
        }
        seeking = ms
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) mp.seekTo(ms.toLong(), MediaPlayer.SEEK_CLOSEST) else mp.seekTo(ms)
        publish()
    }

    fun setSpeed(x: Float) {
        speed = x
        player?.let { if (ready && it.isPlaying) applySpeed(it) } // en pausa, cambiar la velocidad lo haria arrancar
    }

    private fun applySpeed(mp: MediaPlayer) {
        try {
            if (mp.playbackParams.speed != speed) mp.playbackParams = mp.playbackParams.setSpeed(speed)
        } catch (e: Exception) { // hay teles que no saben cambiarla: sigue a velocidad normal
            Log.w("ZimuStream", "La tele no cambia la velocidad", e)
        }
    }

    private fun publish() {
        val mp = player
        if (mp != null && ready) position = if (nextSeek >= 0) nextSeek else if (seeking >= 0) seeking else mp.currentPosition
        last = Snapshot(position, if (mp != null && ready) mp.duration else 0, mp != null && ready && mp.isPlaying, loading || seeking >= 0, speed)
    }

    private fun release() {
        ready = false
        seeking = -1
        nextSeek = -1
        player?.let {
            try {
                it.release()
            } catch (_: Exception) {
            }
        }
        player = null
    }

    fun close() {
        main.removeCallbacks(tick)
        release()
        url = null
        wanted = false
        loading = false
        last = null
        @Suppress("DEPRECATION")
        audio.abandonAudioFocus(focus)
        view.visibility = View.GONE
    }
}
