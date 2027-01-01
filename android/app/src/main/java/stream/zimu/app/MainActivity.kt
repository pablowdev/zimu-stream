package stream.zimu.app

import android.annotation.SuppressLint
import android.app.Activity
import android.content.ClipDescription
import android.content.ClipboardManager
import android.content.Intent
import android.content.pm.ActivityInfo
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.InputMethodManager
import android.view.textclassifier.TextClassifier
import android.webkit.CookieManager
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.WebViewAssetLoader
import com.google.mlkit.vision.barcode.common.Barcode
import com.google.mlkit.vision.codescanner.GmsBarcodeScannerOptions
import com.google.mlkit.vision.codescanner.GmsBarcodeScanning
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlin.concurrent.thread
import org.json.JSONObject

/**
 * Actividad principal de Zimu Stream para Android.
 * Aloja la interfaz web en origen HTTPS seguro via WebViewAssetLoader,
 * recibe enlaces compartidos desde YouTube (ACTION_SEND), escanea QR de la PC
 * y coordina el extractor de subtitulos, ML Kit Translate y la sincronizacion con PC.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var rootFrame: FrameLayout
    private lateinit var webView: WebView
    private lateinit var store: LocalVideoStore
    private lateinit var pcSync: PcSyncManager
    private lateinit var mediaServer: LocalMediaServer
    private lateinit var ytExtractor: YouTubeExtractor
    private lateinit var translator: MlKitTranslator
    private lateinit var bridge: ZimuBridge

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var customFullscreenView: View? = null
    private var customViewCallback: WebChromeClient.CustomViewCallback? = null
    private var pendingSharedText: String? = null
    private var pendingSearch = false
    private var pageReady: Boolean = false
    private var lastCopiedAt = 0L

    private val ytLoginLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val loggedIn = ytExtractor.hasYouTubeSession() || result.resultCode == Activity.RESULT_OK
        bridge.sendEvent("yt_login_result", JSONObject().put("logged_in", loggedIn))
    }

    /** Las barras del celular y el fondo, con los colores elegidos en la pantalla (assets/tema.js). */
    fun paint() {
        val tema = Tema(this)
        window.statusBarColor = tema.background
        window.navigationBarColor = tema.background
        rootFrame.setBackgroundColor(tema.background)
        webView.setBackgroundColor(tema.background)
        WindowCompat.getInsetsController(window, window.decorView).run {
            isAppearanceLightStatusBars = tema.light
            isAppearanceLightNavigationBars = tema.light
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (TvActivity.isTv(this)) { // en la tele hay otra pantalla, para el control remoto
            startActivity(Intent(this, TvActivity::class.java))
            finish()
            return
        }

        rootFrame = FrameLayout(this).apply {
            layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        }
        ViewCompat.setOnApplyWindowInsetsListener(rootFrame) { v, insets ->
            if (customFullscreenView != null) {
                v.setPadding(0, 0, 0, 0)
            } else {
                val bars = insets.getInsets(
                    WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.ime()
                )
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            }
            insets
        }
        setContentView(rootFrame)

        store = LocalVideoStore(this)
        pcSync = PcSyncManager(store)
        mediaServer = LocalMediaServer(
            savedVideo = store::mediaFile,
            pcClientProvider = { pcSync.httpClient },
            pcBaseUrlProvider = { store.getPcUrl() },
            pcTokenProvider = { store.getPcToken() },
            pcCookieProvider = { store.getPcCookie() }
        )
        mediaServer.start()

        translator = MlKitTranslator()
        ytExtractor = YouTubeExtractor(rootFrame)

        webView = WebView(this).apply {
            layoutParams = FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        }
        rootFrame.addView(webView)
        paint()

        val settings = webView.settings
        settings.javaScriptEnabled = true
        settings.domStorageEnabled = true
        settings.mediaPlaybackRequiresUserGesture = false
        settings.mixedContentMode = WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE
        settings.cacheMode = WebSettings.LOAD_DEFAULT
        settings.allowFileAccess = false

        val cm = CookieManager.getInstance()
        cm.setAcceptCookie(true)
        cm.setAcceptThirdPartyCookies(webView, true)

        bridge = ZimuBridge(
            activity = this,
            webView = webView,
            scope = scope,
            store = store,
            mediaServer = mediaServer,
            pcSync = pcSync,
            ytExtractor = ytExtractor,
            translator = translator
        )
        webView.addJavascriptInterface(bridge, "ZimuAndroid")
        AppUpdater.attach(application)
        AppUpdater.onChange = { bridge.sendEvent("update_state", AppUpdater.stateJson(this)) }

        // Dominio HTTPS publico valido para evitar YouTube Error 153 en reproductor embebido. Los ajustes de la pantalla quedan guardados
        // para ese dominio: en la app de antes de la 3.0 sigue siendo el que era.
        val host = if (Mudanza.isBefore(this)) "pablowdev.github.io" else "zimu.stream"
        val assetLoader = WebViewAssetLoader.Builder()
            .setDomain(host)
            .addPathHandler("/android-app/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(
                view: WebView,
                request: WebResourceRequest
            ): WebResourceResponse? {
                val uri = request.url
                if (uri.host == host && (uri.path ?: "").startsWith("/android-app/")) {
                    return assetLoader.shouldInterceptRequest(uri)
                }
                return super.shouldInterceptRequest(view, request)
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                if (url != null && url.contains("/android-app/")) {
                    pageReady = true
                    flushSharedIntent()
                    if (hasWindowFocus()) offerCopiedLink()
                }
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onShowCustomView(view: View?, callback: CustomViewCallback?) {
                if (view == null) return
                if (customFullscreenView != null) {
                    callback?.onCustomViewHidden()
                    return
                }
                customFullscreenView = view
                customViewCallback = callback
                rootFrame.addView(
                    view,
                    FrameLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT,
                        ViewGroup.LayoutParams.MATCH_PARENT
                    )
                )
                rootFrame.setPadding(0, 0, 0, 0)
                setSystemBarsHidden(true)
                requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
            }

            override fun onHideCustomView() {
                exitCustomFullscreen()
            }
        }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (customFullscreenView != null) {
                    exitCustomFullscreen()
                    return
                }
                webView.evaluateJavascript("window.__zimuHandleBack ? window.__zimuHandleBack() : false") { res ->
                    if (res != "true") {
                        isEnabled = false
                        onBackPressedDispatcher.onBackPressed()
                        isEnabled = true
                    }
                }
            }
        })

        captureSharedIntent(intent)
        val page = "https://$host/android-app/index.html"
        if (!Mudanza.pending(this)) return webView.loadUrl(page)
        thread {
            val files = Mudanza.bringSettings(applicationContext)
            runOnUiThread { if (!isDestroyed) webView.loadUrl(page) }
            if (files != null) Mudanza.bringFiles(applicationContext, store, files) { AppUpdater.onChange?.invoke() }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        captureSharedIntent(intent)
        flushSharedIntent()
    }

    private fun captureSharedIntent(intent: Intent?) {
        // El codigo QR de la tele (zimu.stream/agregar). Desde las apps recientes Android repite el pedido con el que se abrio: ahi no
        if (intent?.action == Intent.ACTION_VIEW && intent.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY == 0) {
            pendingSearch = true
        }
        if (intent?.action == Intent.ACTION_SEND && intent.type == "text/plain") {
            val shared = intent.getStringExtra(Intent.EXTRA_TEXT)
            if (!shared.isNullOrBlank()) {
                pendingSharedText = shared
            }
        }
    }

    private fun flushSharedIntent() {
        if (!pageReady) return
        if (pendingSearch) {
            pendingSearch = false
            bridge.sendEvent("open_search", JSONObject())
            webView.requestFocus()
            webView.postDelayed({ // recien cuando la pantalla ya puso el cursor
                (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showSoftInput(webView, InputMethodManager.SHOW_IMPLICIT)
            }, 400)
        }
        val text = pendingSharedText ?: return
        pendingSharedText = null
        bridge.sendEvent("shared_link", JSONObject().put("text", text))
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) offerCopiedLink()
    }

    /**
     * Si copiaste el link de un video en otra app, la pantalla ofrece agregarlo. Android avisa cuando una app lee lo copiado: por eso primero
     * se le pregunta si es un link, sin leerlo. La primera vez puede no haberlo pensado todavia.
     */
    private fun offerCopiedLink(again: Boolean = true) {
        if (!pageReady) return
        try {
            val clipboard = getSystemService(CLIPBOARD_SERVICE) as ClipboardManager
            val about = clipboard.primaryClipDescription ?: return
            val copiedAt = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) about.timestamp else 0L
            if (copiedAt != 0L && copiedAt == lastCopiedAt) return
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                if (about.classificationStatus == ClipDescription.CLASSIFICATION_NOT_COMPLETE && again) {
                    webView.postDelayed({ offerCopiedLink(false) }, 900)
                    return
                }
                if (about.classificationStatus != ClipDescription.CLASSIFICATION_COMPLETE ||
                    about.getConfidenceScore(TextClassifier.TYPE_URL) <= 0f
                ) return
            }
            val text = clipboard.primaryClip?.getItemAt(0)?.text?.toString() ?: return
            lastCopiedAt = copiedAt
            bridge.sendEvent("copied_text", JSONObject().put("text", text.take(20000)))
        } catch (_: Exception) { // sin permiso para mirar lo copiado: se pega a mano
        }
    }

    fun launchYouTubeLogin() {
        ytLoginLauncher.launch(Intent(this, YouTubeLoginActivity::class.java))
    }

    fun launchQrScanner() {
        try {
            val options = GmsBarcodeScannerOptions.Builder()
                .setBarcodeFormats(Barcode.FORMAT_QR_CODE)
                .enableAutoZoom()
                .build()
            val scanner = GmsBarcodeScanning.getClient(this, options)
            scanner.startScan()
                .addOnSuccessListener { barcode ->
                    val raw = barcode.rawValue ?: ""
                    if (raw.isNotBlank()) {
                        bridge.sendEvent("qr_scanned", JSONObject().put("value", raw))
                    }
                }
                .addOnFailureListener { e ->
                    bridge.sendEvent(
                        "qr_error",
                        JSONObject().put("message", e.localizedMessage ?: "No pude abrir el lector QR.")
                    )
                }
        } catch (e: Exception) {
            bridge.sendEvent(
                "qr_error",
                JSONObject().put("message", e.localizedMessage ?: "No pude abrir el lector QR.")
            )
        }
    }

    private fun exitCustomFullscreen() {
        customFullscreenView?.let { rootFrame.removeView(it) }
        customFullscreenView = null
        customViewCallback?.onCustomViewHidden()
        customViewCallback = null
        setSystemBarsHidden(false)
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
        ViewCompat.requestApplyInsets(rootFrame)
    }

    private fun setSystemBarsHidden(hidden: Boolean) {
        val ctrl = WindowCompat.getInsetsController(window, window.decorView)
        if (hidden) {
            ctrl.hide(WindowInsetsCompat.Type.systemBars())
            ctrl.systemBarsBehavior =
                WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        } else {
            ctrl.show(WindowInsetsCompat.Type.systemBars())
        }
    }

    override fun onStart() {
        super.onStart()
        AppUpdater.onOpen(this)
        Uso.onOpen(applicationContext, "android", store::mayReportUse) { true } // si no la mira nadie, la pantalla se apaga
    }

    override fun onUserInteraction() {
        super.onUserInteraction()
        Uso.touched()
    }

    /** Tambien al volver de un cuadro de Android, como el de sacar la app anterior: lo que la pantalla ofrecia pudo dejar de hacer falta. */
    override fun onResume() {
        super.onResume()
        AppUpdater.onChange?.invoke()
    }

    override fun onStop() {
        AppUpdater.onLeave(this)
        Uso.onLeave()
        super.onStop()
    }

    override fun onDestroy() {
        if (!::webView.isInitialized) return super.onDestroy() // en la tele se paso enseguida a TvActivity
        AppUpdater.onChange = null
        scope.cancel()
        mediaServer.stop()
        ytExtractor.destroy()
        translator.close()
        try {
            webView.destroy()
        } catch (_: Exception) {
        }
        super.onDestroy()
    }
}
