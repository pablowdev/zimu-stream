package stream.zimu.app

import android.content.Context
import android.content.res.Resources
import android.os.Handler
import android.os.Looper
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File
import java.io.IOException
import java.security.SecureRandom
import java.util.Properties
import kotlin.concurrent.thread

/**
 * Avisa que alguien usa la app: una vez por dia como mucho, y sin decir quien es ni que mira. Hace lo mismo que uso.py en la PC, y ahi esta
 * explicado que se manda, que queda anotado y por que asi no se cuenta dos veces el mismo aparato.
 */
class Uso(
    private val file: File,
    private val to: String,
    private val kind: String, // "android" o "tele"
    private val version: String,
    private val language: String,
    new: () -> Boolean, // si recien se instala; solo importa la primera vez
    private val clock: () -> Long = { System.currentTimeMillis() / 1000 },
    private val ticks: () -> Long = { System.nanoTime() / 1_000_000_000 },
) {
    private data class Notes(
        val new: Boolean, val first: String = "", val last: String = "", val aside: Boolean = false, val n: String = hex(), val sent: Long = 0, val until: Long = 0,
    )

    @Volatile private var notes = (if (file.exists()) read() else Notes(new())).also { write(it) }
    private var seen: Long? = null
    private var next = Long.MIN_VALUE
    private var fails = 0
    private var sending = false

    /** Si todavia no se conto ningun dia. */
    val isFirst get() = notes.first.isEmpty() && notes.last.isEmpty()

    /** Si falta avisar. Con el reloj atrasado avisa de mas, y se le contesta que hoy ya se conto. */
    val isDue get() = to.isNotEmpty() && clock() !in notes.sent until notes.until

    @Synchronized fun used() {
        seen = ticks()
    }

    /** Lo manda, si falta y alguien la esta usando. Se llama cada tanto. */
    fun report(allowed: () -> Boolean) {
        if (!isDue) return
        synchronized(this) {
            if (sending || ticks() < next || ticks() - (seen ?: return) >= KEEP_S || !allowed()) return
            sending = true
        }
        thread { send() }
    }

    private fun send() {
        val was = notes
        val body = """{"n":"${was.n}","que":"$kind","version":"$version","idioma":"$language","primera":"${was.first}","antes":"${was.last}",""" +
            """"nueva":${was.new},"aparte":${was.aside}}"""
        val answer = try {
            val request = Request.Builder().url(to).header("User-Agent", "ZimuStream/$version").post(body.toRequestBody("application/json".toMediaType()))
            AppUpdater.http.newCall(request.build()).execute().use { if (it.code == 200) it.peekBody(2_000).string() else "" }
        } catch (_: Exception) { // sin internet: se prueba mas tarde
            ""
        }
        val day = ANSWER_DAY.find(answer)?.groupValues?.get(1)
        val aside = ANSWER_ASIDE.find(answer)?.groupValues?.get(1)?.toBoolean()
        val wait = ANSWER_WAIT.find(answer)?.groupValues?.get(1)?.toLong() ?: 0
        synchronized(this) {
            sending = false
            if (day == null || aside == null || wait !in 1..MAX_WAIT_S) {
                next = ticks() + RETRY_S[fails.coerceAtMost(RETRY_S.size - 1)]
                fails++
                return
            }
            val now = clock()
            notes = Notes(was.new, was.first.ifEmpty { if (aside) "" else day }, day, aside, sent = now, until = now + wait).also { write(it) }
            next = Long.MIN_VALUE
            fails = 0
        }
    }

    private fun read(): Notes = try {
        val saved = Properties().apply { file.reader().use { load(it) } }
        fun day(name: String) = saved.getProperty(name, "").takeIf { DAY.matches(it) } ?: ""
        fun time(name: String) = saved.getProperty(name, "").toLongOrNull() ?: 0
        Notes(
            saved.getProperty("nueva") == "true", day("primera"), day("antes"), saved.getProperty("aparte") == "true",
            saved.getProperty("n", "").takeIf { NUMBER.matches(it) } ?: hex(), time("enviado"), time("vence"),
        )
    } catch (_: Exception) {
        Notes(false)
    }

    private fun write(x: Notes) {
        val saved = Properties()
        for ((name, value) in listOf("nueva" to x.new, "primera" to x.first, "antes" to x.last, "aparte" to x.aside, "n" to x.n, "enviado" to x.sent, "vence" to x.until)) {
            saved.setProperty(name, value.toString())
        }
        try {
            val part = File(file.path + ".part")
            part.writer().use { saved.store(it, null) }
            part.renameTo(file)
        } catch (_: IOException) { // no se pudo anotar: la proxima vez se vuelve a contar
        }
    }

    companion object {
        private val RETRY_S = longArrayOf(60, 300, 1800) // si no hubo internet
        private const val KEEP_S = 3600L // hasta cuando se insiste despues de la ultima vez que alguien la uso
        private const val MAX_WAIT_S = 2 * 86_400L
        private const val LOOK_MS = 10_000L
        private val DAY = Regex("20\\d\\d-\\d\\d-\\d\\d")
        private val NUMBER = Regex("[0-9a-f]{16}")
        private val ANSWER_DAY = Regex("\"dia\":\"(|20\\d\\d-\\d\\d-\\d\\d)\"")
        private val ANSWER_ASIDE = Regex("\"aparte\":(true|false)")
        private val ANSWER_WAIT = Regex("\"espera\":(\\d{1,6})(?!\\d)")

        private fun hex() = ByteArray(8).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }

        private var current: Uso? = null
        private var allowed: () -> Boolean = { false }
        private val main by lazy { Handler(Looper.getMainLooper()) }

        /**
         * La app quedo a la vista. Usarla es tocarla, o que en la pantalla este pasando algo (`present`): una tele, al prenderla, vuelve sola a
         * la app que habia quedado abierta. La primera vez alcanza con abrirla.
         */
        fun onOpen(ctx: Context, kind: String, allowed: () -> Boolean, present: () -> Boolean) {
            if (Mudanza.isBefore(ctx)) return // la de antes: la que se cuenta es la que instala
            val uso = current ?: Uso(
                File(ctx.noBackupFilesDir, "uso.txt"), BuildConfig.USO_URL, kind, BuildConfig.VERSION_NAME,
                Resources.getSystem().configuration.locales[0].language, new = { isNew(ctx) },
            ).also { current = it }
            this.allowed = allowed
            onLeave()
            main.postDelayed(object : Runnable {
                override fun run() {
                    if (uso.isFirst || present()) uso.used()
                    uso.report(allowed)
                    main.postDelayed(this, LOOK_MS)
                }
            }, LOOK_MS)
        }

        fun touched() {
            val uso = current ?: return
            uso.used()
            uso.report(allowed)
        }

        fun onLeave() = main.removeCallbacksAndMessages(null)

        private fun isNew(ctx: Context) =
            ctx.packageManager.getPackageInfo(ctx.packageName, 0).let { it.firstInstallTime == it.lastUpdateTime } && !Mudanza.isInstalled(ctx, Mudanza.BEFORE)
    }
}
