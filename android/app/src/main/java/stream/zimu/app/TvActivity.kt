package stream.zimu.app

import android.annotation.SuppressLint
import android.app.AlertDialog
import android.app.UiModeManager
import android.content.Context
import android.content.res.ColorStateList
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.StateListDrawable
import android.media.MediaCodecList
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.InputType
import android.util.TypedValue
import android.view.Gravity
import android.view.KeyEvent
import android.view.SurfaceView
import android.view.View
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.view.ViewGroup.LayoutParams.WRAP_CONTENT
import android.view.WindowManager
import android.view.inputmethod.EditorInfo
import android.webkit.JavascriptInterface
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject
import java.net.Inet4Address
import java.net.NetworkInterface
import java.security.SecureRandom

/**
 * Zimu Stream en la tele. La pantalla (biblioteca y subtitulos) la manda la PC, en /tv/, asi se actualiza con ella; el video lo reproduce
 * [TvPlayer], abajo. Aca quedan la espera hasta que aparece la PC ([TvLink]), las teclas del control remoto y las actualizaciones de la app.
 */
class TvActivity : AppCompatActivity() {
    private lateinit var web: WebView
    private lateinit var player: TvPlayer
    private lateinit var book: PcBook
    private var link: TvLink? = null
    private var wifiLock: WifiManager.MulticastLock? = null

    private lateinit var waiting: LinearLayout
    private lateinit var waitLogo: TextView
    private lateinit var waitTitle: TextView
    private lateinit var waitNumber: TextView
    private lateinit var waitText: TextView
    private lateinit var waitFoot: TextView
    private lateinit var otherPc: Button

    private var pageReady = false
    private var pageAsked = 0L
    private var lookingSince = 0L
    private val main = Handler(Looper.getMainLooper())
    private val repaint = object : Runnable {
        override fun run() {
            paint()
            main.postDelayed(this, 1_000)
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN)
        book = PcBook(this)

        val root = FrameLayout(this).apply { setBackgroundColor(Color.BLACK) }
        val video = SurfaceView(this).apply { visibility = View.GONE }
        root.addView(video, FrameLayout.LayoutParams(MATCH_PARENT, MATCH_PARENT, Gravity.CENTER))
        player = TvPlayer(video) { tell("video", JSONObject().put("que", it)) }

        web = WebView(this).apply {
            setBackgroundColor(Color.TRANSPARENT) // el video se ve a traves de la pantalla
            isFocusable = false // las teclas van por dispatchKeyEvent
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            settings.allowFileAccess = false
            settings.textZoom = 100
            addJavascriptInterface(Bridge(), "ZimuTele")
            webViewClient = Client()
        }
        root.addView(web, FrameLayout.LayoutParams(MATCH_PARENT, MATCH_PARENT))
        root.addView(buildWaiting(), FrameLayout.LayoutParams(MATCH_PARENT, MATCH_PARENT))
        setContentView(root)

        AppUpdater.attach(application)
        AppUpdater.onChange = { runOnUiThread { tell("actualizacion", AppUpdater.stateJson(this)) } }
    }

    override fun onStart() {
        super.onStart()
        // sin esto, muchas teles por Wi-Fi no escuchan cuando la PC pregunta en la red quien esta
        val wifi = applicationContext.getSystemService(Context.WIFI_SERVICE) as? WifiManager
        wifiLock = wifi?.createMulticastLock("zimu")?.apply { setReferenceCounted(false); acquire() }
        lookingSince = System.currentTimeMillis()
        link = TvLink(book.tvId, tvName(), book.token, book) { runOnUiThread { paint() } }.also { it.open() }
        repaint.run()
        AppUpdater.onOpen(this)
        Uso.onOpen(applicationContext, "tele", book::mayReportUse) { player.isPlaying }
    }

    override fun onStop() {
        super.onStop()
        tell("sale", JSONObject()) // guarda por donde iba
        main.removeCallbacks(repaint)
        player.close()
        link?.close()
        link = null
        wifiLock?.release()
        AppUpdater.onLeave(applicationContext)
        Uso.onLeave()
    }

    override fun onDestroy() {
        AppUpdater.onChange = null
        web.destroy()
        super.onDestroy()
    }

    // ---- La pantalla que manda la PC
    private inner class Client : WebViewClient() {
        /** La tele no navega a ningun otro lado. Su propia pantalla si se recarga (lo pide ella cuando la PC cambia de version): Android tambien pregunta. */
        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) = request.url.toString() != view.url

        override fun onPageStarted(view: WebView, url: String, favicon: Bitmap?) {
            pageReady = false // hasta que la pantalla nueva avise que esta lista: si algo no llega entero, se pide de nuevo
            pageAsked = System.currentTimeMillis()
        }

        override fun onReceivedError(view: WebView, request: WebResourceRequest, error: WebResourceError) {
            // la pantalla o una de sus piezas no llego entera: se pide de nuevo enseguida, sin esperar los 15 segundos
            val piece = request.url.path.orEmpty().let { it.endsWith(".js") || it.endsWith(".css") }
            if (!request.isForMainFrame && (pageReady || !piece)) return
            pageReady = false
            pageAsked = System.currentTimeMillis() - 13_000
        }

        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            recreate() // a la tele le falto memoria: se abre de nuevo
            return true
        }
    }

    private fun tell(what: String, data: JSONObject) =
        web.evaluateJavascript("window.teleAviso&&teleAviso(${JSONObject.quote(what)},$data)", null)

    /** Lo que la pantalla le pide a la app. */
    private inner class Bridge {
        @JavascriptInterface fun lista() = runOnUiThread { pageReady = true; paint() }
        @JavascriptInterface fun abrir(path: String, ms: Int, speed: Double) = runOnUiThread { link?.let { player.open(it.url + path, ms, speed.toFloat()) } }
        @JavascriptInterface fun andar() = runOnUiThread { player.play() }
        @JavascriptInterface fun pausar() = runOnUiThread { player.pause() }
        @JavascriptInterface fun ir(ms: Int) = runOnUiThread { player.seek(ms) }
        @JavascriptInterface fun velocidad(x: Double) = runOnUiThread { player.setSpeed(x.toFloat()) }
        @JavascriptInterface fun cerrar() = runOnUiThread { player.close() }
        @JavascriptInterface fun estado(): String = player.state

        /** Lo que esta tele sabe reproducir: a un video que traiga otra cosa, la PC le hace una copia. */
        @JavascriptInterface fun codecs(): String = JSONArray(
            MediaCodecList(MediaCodecList.REGULAR_CODECS).codecInfos.filterNot { it.isEncoder }.flatMap { it.supportedTypes.toList() }.distinct()
        ).toString()

        @JavascriptInterface fun actualizacion(): String = AppUpdater.stateJson(this@TvActivity).toString()
        @JavascriptInterface fun actualizar() = runOnUiThread { AppUpdater.update(this@TvActivity) }
        @JavascriptInterface fun escribir(title: String) = runOnUiThread { askText(title) }
        @JavascriptInterface fun salir() = runOnUiThread { finish() }

        /** Si la PC avisa que alguien usa Zimu Stream: la tele hace lo mismo que ella. */
        @JavascriptInterface fun avisaUso(yes: Boolean) { book.pcReportsUse = yes }

        @JavascriptInterface fun tema(name: String) {
            Tema(this@TvActivity).keep(name)
            runOnUiThread { colorWaiting() }
        }
    }

    /** Un cuadro de Android para escribir: con el control remoto es lo unico que abre bien el teclado de la tele. */
    private fun askText(title: String) {
        val box = EditText(this).apply {
            inputType = InputType.TYPE_CLASS_TEXT // palabras para buscar, o un link
            imeOptions = EditorInfo.IME_ACTION_SEARCH
            setSingleLine()
        }
        fun done() = tell("texto", JSONObject().put("texto", box.text.toString().trim()))
        val dialog = AlertDialog.Builder(this, android.R.style.Theme_DeviceDefault_Dialog_Alert)
            .setTitle(title)
            .setView(box)
            .setPositiveButton(android.R.string.ok) { _, _ -> done() }
            .setNegativeButton(android.R.string.cancel, null)
            .create()
        box.setOnEditorActionListener { _, _, _ -> done(); dialog.dismiss(); true }
        dialog.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE)
        dialog.show()
        box.requestFocus()
    }

    // ---- El control remoto
    override fun dispatchKeyEvent(event: KeyEvent): Boolean {
        if (event.action == KeyEvent.ACTION_DOWN) Uso.touched()
        val key = KEYS[event.keyCode]
        if (key == null || waiting.visibility == View.VISIBLE) return super.dispatchKeyEvent(event)
        if (event.action == KeyEvent.ACTION_DOWN) {
            web.evaluateJavascript("window.tecla&&tecla('$key',${event.repeatCount})", null)
        }
        return true
    }

    // ---- La espera
    private fun paint() {
        val link = link ?: return
        val now = System.currentTimeMillis()
        if (link.connected) {
            lookingSince = now
            if (!pageReady && now - pageAsked > 15_000) { // la primera vez, o si no llego a cargar
                pageAsked = now
                web.loadUrl(link.url + "/tv/")
            }
        }
        tell("red", JSONObject().put("conectada", link.connected))
        // con un video abierto no se tapa: sigue con lo que ya habia bajado y la pantalla avisa
        val show = !player.isOpen && !(link.connected && pageReady)
        if (!show) {
            waiting.visibility = View.GONE
            return
        }
        val pc = book.names().lastOrNull()
        val lost = now - lookingSince > 12_000
        val candidates = link.candidates.toList()
        waitNumber.text = candidates.joinToString("    ") { it.number }
        waitNumber.visibility = if (candidates.isEmpty()) View.GONE else View.VISIBLE
        when {
            candidates.isNotEmpty() -> {
                waitTitle.setText(R.string.tv_number_title)
                waitText.text = getString(R.string.tv_number_text, candidates.joinToString(" / ") { it.name })
            }
            link.connected -> {
                waitTitle.setText(R.string.tv_opening)
                waitText.text = ""
            }
            link.waitsForPc() || pc == null -> {
                waitTitle.setText(R.string.tv_first_title)
                waitText.text = getString(R.string.tv_first_text, tvName())
            }
            else -> {
                waitTitle.text = getString(R.string.tv_searching, pc)
                waitText.text = if (lost) getString(R.string.tv_not_found) else ""
            }
        }
        waitFoot.text = if (link.waitsForPc()) getString(R.string.tv_address, myAddress()) else ""
        otherPc.visibility = if (lost && !link.waitsForPc()) View.VISIBLE else View.GONE
        if (waiting.visibility != View.VISIBLE) waiting.visibility = View.VISIBLE
        if (otherPc.visibility == View.VISIBLE && !otherPc.isFocused) otherPc.requestFocus()
    }

    private fun buildWaiting(): View {
        fun text(size: Float, bold: Boolean = false) = TextView(this).apply {
            setTextSize(TypedValue.COMPLEX_UNIT_DIP, size)
            if (bold) typeface = Typeface.DEFAULT_BOLD
            gravity = Gravity.CENTER
            setLineSpacing(0f, 1.25f)
        }
        fun dp(n: Int) = (n * resources.displayMetrics.density).toInt()
        waitLogo = text(20f, bold = true).apply { text = getString(R.string.app_name) }
        waitTitle = text(32f, bold = true)
        waitNumber = text(72f, bold = true).apply { letterSpacing = 0.12f }
        waitText = text(20f)
        waitFoot = text(15f)
        otherPc = Button(this).apply {
            setText(R.string.tv_other_pc)
            isAllCaps = false
            setTextSize(TypedValue.COMPLEX_UNIT_DIP, 18f)
            setPadding(dp(24), dp(10), dp(24), dp(10))
            setOnClickListener { link?.welcoming = true; paint() }
        }
        waiting = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(60), dp(30), dp(60), dp(30))
            for ((v, top) in listOf(waitLogo to 0, waitTitle to 14, waitNumber to 8, waitText to 14, otherPc to 22, waitFoot to 26)) {
                addView(v, LinearLayout.LayoutParams(WRAP_CONTENT, WRAP_CONTENT).apply { topMargin = dp(top) })
            }
        }
        colorWaiting()
        return waiting
    }

    /** Con los colores elegidos en la pantalla (web/tema.js). */
    private fun colorWaiting() {
        val tema = Tema(this)
        waiting.setBackgroundColor(tema.background)
        waitLogo.setTextColor(tema.accentText)
        for (v in listOf(waitTitle, waitNumber)) v.setTextColor(tema.text)
        waitText.setTextColor(tema.soft)
        waitFoot.setTextColor(tema.muted)
        fun shape(color: Int) = GradientDrawable().apply { cornerRadius = 12 * resources.displayMetrics.density; setColor(color) }
        otherPc.background = StateListDrawable().apply {
            addState(intArrayOf(android.R.attr.state_focused), shape(tema.accent))
            addState(intArrayOf(), shape(tema.card))
        }
        otherPc.setTextColor(ColorStateList(arrayOf(intArrayOf(android.R.attr.state_focused), intArrayOf()), intArrayOf(Color.WHITE, tema.text)))
    }

    private fun tvName(): String {
        val given = if (Build.VERSION.SDK_INT >= 25) Settings.Global.getString(contentResolver, Settings.Global.DEVICE_NAME) else null
        return given?.takeIf { it.isNotBlank() } ?: "${Build.MANUFACTURER} ${Build.MODEL}"
    }

    private fun myAddress(): String = try {
        NetworkInterface.getNetworkInterfaces().toList().filter { it.isUp && !it.isLoopback }.flatMap { it.inetAddresses.toList() }
            .firstOrNull { it is Inet4Address && it.isSiteLocalAddress }?.hostAddress ?: "?"
    } catch (_: Exception) {
        "?"
    }

    companion object {
        private val KEYS = mapOf(
            KeyEvent.KEYCODE_DPAD_UP to "arriba", KeyEvent.KEYCODE_DPAD_DOWN to "abajo",
            KeyEvent.KEYCODE_DPAD_LEFT to "izquierda", KeyEvent.KEYCODE_DPAD_RIGHT to "derecha",
            KeyEvent.KEYCODE_DPAD_CENTER to "ok", KeyEvent.KEYCODE_ENTER to "ok", KeyEvent.KEYCODE_NUMPAD_ENTER to "ok",
            KeyEvent.KEYCODE_BUTTON_A to "ok", KeyEvent.KEYCODE_BACK to "atras", KeyEvent.KEYCODE_ESCAPE to "atras",
            KeyEvent.KEYCODE_BUTTON_B to "atras", KeyEvent.KEYCODE_MEDIA_STOP to "atras",
            KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE to "pausa", KeyEvent.KEYCODE_SPACE to "pausa",
            KeyEvent.KEYCODE_MEDIA_PLAY to "andar", KeyEvent.KEYCODE_MEDIA_PAUSE to "parar",
            KeyEvent.KEYCODE_MEDIA_REWIND to "retroceder", KeyEvent.KEYCODE_MEDIA_FAST_FORWARD to "adelantar",
            KeyEvent.KEYCODE_MEDIA_PREVIOUS to "anterior", KeyEvent.KEYCODE_MEDIA_NEXT to "siguiente",
            KeyEvent.KEYCODE_MENU to "opciones", KeyEvent.KEYCODE_CAPTIONS to "opciones"
        )

        fun isTv(ctx: Context) =
            (ctx.getSystemService(Context.UI_MODE_SERVICE) as UiModeManager).currentModeType == Configuration.UI_MODE_TYPE_TELEVISION
    }
}

/** Lo que la tele recuerda: su nombre interno, la clave de su pantalla y las PC conectadas. */
private class PcBook(ctx: Context) : TvLink.Book {
    private val prefs = ctx.getSharedPreferences("tele", Context.MODE_PRIVATE)
    val tvId = once("id")
    val token = once("pantalla")

    private fun once(name: String): String = prefs.getString(name, null)
        ?: TvLink.hex(ByteArray(12).also { SecureRandom().nextBytes(it) }).also { prefs.edit().putString(name, it).apply() }

    var pcReportsUse: Boolean
        get() = prefs.getBoolean("avisa_uso", false)
        set(value) = prefs.edit().putBoolean("avisa_uso", value).apply()

    /** Con una PC conectada hace lo mismo que ella, y hasta que no lo diga, espera. */
    fun mayReportUse(): Boolean = names().isEmpty() || pcReportsUse

    private fun all() = JSONObject(prefs.getString("pcs", null) ?: "{}")
    private fun write(pcs: JSONObject) = prefs.edit().putString("pcs", pcs.toString()).apply()

    @Synchronized override fun key(pc: String) = all().optJSONObject(pc)?.let { TvLink.unhex(it.getString("clave")) }

    @Synchronized override fun save(pc: String, name: String, key: ByteArray) =
        write(all().apply { remove(pc) }.put(pc, JSONObject().put("nombre", name).put("clave", TvLink.hex(key))))

    @Synchronized override fun forget(pc: String) = write(all().apply { remove(pc) })

    @Synchronized override fun names(): List<String> = all().let { pcs -> pcs.keys().asSequence().map { pcs.getJSONObject(it).getString("nombre") }.toList() }
}
