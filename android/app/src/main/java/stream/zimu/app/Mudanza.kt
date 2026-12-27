package stream.zimu.app

import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.ParcelFileDescriptor
import android.util.Log
import org.json.JSONArray
import java.io.File
import java.io.FileNotFoundException
import java.io.IOException
import java.security.MessageDigest

/**
 * El cambio de identificador de la app. Hasta la 2.18.0 tuvo el que salio de su primer nombre, y Android no deja cambiarselo a una app
 * instalada: son dos distintas. La 3.0 de la de antes baja e instala la de ahora (AppUpdater), que al abrirse por primera vez trae lo
 * que habia guardado en la otra (biblioteca, videos sin conexion, PC vinculada, ajustes) y ofrece sacarla.
 * Lo guardado se le entrega solo a la app de ahora, reconocida por su firma, y ella tambien comprueba de quien lo recibe.
 */
object Mudanza {
    class Identity(val id: String, val certificate: String)

    val NOW = Identity("stream.zimu.app", "5887c03b5365e2f80208b1e401f880b8c0ab40f7abe244b1ea22ed0dc13fb72f")
    val BEFORE = Identity("com.chinotv.app", "cf9f474c25d101473349d8025237142c4e7ddc73fda3e05725cf5542d0a53406")

    const val FOLDER = "zimu" // en la carpeta privada de la app
    const val PREFS = "zimu"
    private const val LIBRARY = "library.json"
    private const val DONE = "mudanza_hecha"
    private const val ROOM_LEFT = 300_000_000L // lo que no se le ocupa al telefono

    @Volatile private var pct = -1

    fun isBefore(ctx: Context) = ctx.packageName == BEFORE.id

    fun prefs(ctx: Context): SharedPreferences = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun isInstalled(ctx: Context, app: Identity) = certificateOf(ctx, app.id) == app.certificate

    private fun certificateOf(ctx: Context, id: String): String? = try {
        val manager = ctx.packageManager
        @Suppress("DEPRECATION")
        val signers = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            manager.getPackageInfo(id, PackageManager.GET_SIGNING_CERTIFICATES).signingInfo?.apkContentsSigners
        } else {
            manager.getPackageInfo(id, PackageManager.GET_SIGNATURES).signatures
        }
        signers?.singleOrNull()?.let { MessageDigest.getInstance("SHA-256").digest(it.toByteArray()).joinToString("") { b -> "%02x".format(b) } }
    } catch (_: PackageManager.NameNotFoundException) {
        null
    }

    /** Lo que muestra la pantalla: "go" y "gone" en la app de antes; "copying" y "copied" en la de ahora. */
    fun state(ctx: Context): String = when {
        isBefore(ctx) -> if (isInstalled(ctx, NOW)) "gone" else "go"
        pct in 0..99 -> "copying"
        prefs(ctx).getBoolean(DONE, false) && isInstalled(ctx, BEFORE) -> "copied"
        else -> ""
    }

    fun percent() = pct.coerceIn(0, 100)

    fun openNew(ctx: Context) {
        ctx.packageManager.getLaunchIntentForPackage(NOW.id)?.let { ctx.startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
    }

    fun removeOld(ctx: Context) { // Android pide confirmar
        ctx.startActivity(Intent(Intent.ACTION_DELETE, Uri.parse("package:${BEFORE.id}")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }

    /** En la app de antes, lo suyo tambien toma los nombres de ahora. */
    fun renameOwn(ctx: Context) {
        val old = File(ctx.filesDir, "chinotv")
        if (old.isDirectory) old.renameTo(File(ctx.filesDir, FOLDER))
        val settings = ctx.getSharedPreferences("chinotv_prefs", Context.MODE_PRIVATE)
        if (settings.all.isEmpty()) return
        if (putAll(prefs(ctx), settings.all)) settings.edit().clear().apply()
    }

    private fun putAll(target: SharedPreferences, values: Map<String, Any?>): Boolean = target.edit().apply {
        for ((name, value) in values) if (!target.contains(name)) {
            when (value) {
                is String -> putString(name, value)
                is Boolean -> putBoolean(name, value)
            }
        }
    }.commit()

    // ---- En la app de ahora
    /** Hay que traer lo de la otra. Se pregunta antes de mostrar nada: los ajustes tienen que estar cuando se abre la pantalla. */
    fun pending(ctx: Context) = !isBefore(ctx) && !prefs(ctx).getBoolean(DONE, false) && isInstalled(ctx, BEFORE)

    private val source by lazy { Uri.parse("content://${BEFORE.id}.mudanza") }

    /** Trae los ajustes y devuelve los archivos que hay para traer. null si la de antes todavia no es la 3.0: se prueba la proxima vez. */
    fun bringSettings(ctx: Context): List<Pair<String, Long>>? = try {
        val all = ctx.contentResolver.call(source, "que_hay", null, null)!!
        val settings = all.getBundle("ajustes")!!
        @Suppress("DEPRECATION") putAll(prefs(ctx), settings.keySet().associateWith { settings.get(it) })
        all.getStringArray("archivos")!!.zip(all.getLongArray("pesan")!!.toList()).sortedBy { it.second }
    } catch (e: Exception) {
        Log.w("ZimuStream", "No pude leer lo guardado en la app de antes", e)
        null
    }

    private fun open(ctx: Context, name: String) =
        ctx.contentResolver.openInputStream(source.buildUpon().appendQueryParameter("f", name).build())!!

    /** Copia los archivos y suma la biblioteca. Si algo se corta o no entra, la proxima vez que se abra sigue con lo que falte. */
    fun bringFiles(ctx: Context, store: LocalVideoStore, files: List<Pair<String, Long>>, onProgress: () -> Unit) {
        val folder = File(ctx.filesDir, FOLDER)
        val total = files.sumOf { it.second }.coerceAtLeast(1)
        var done = 0L
        var complete = true
        show(0, onProgress)
        for ((name, bytes) in files.sortedBy { it.first == LIBRARY }) { // al final: un video aparece recien con todo lo suyo
            try {
                val target = inside(folder, name)
                if (name == LIBRARY) {
                    store.adopt(JSONArray(open(ctx, name).use { it.readBytes().toString(Charsets.UTF_8) }))
                } else if (target.length() != bytes) {
                    if (folder.usableSpace < bytes + ROOM_LEFT) throw IOException("no entra $name")
                    target.parentFile!!.mkdirs()
                    val part = File(target.path + ".part")
                    open(ctx, name).use { from -> part.outputStream().use { from.copyTo(it, 1 shl 16) } }
                    if (!part.renameTo(target)) throw IOException("no pude guardar $name")
                }
            } catch (e: Exception) {
                Log.w("ZimuStream", "No pude traer un archivo de la app de antes", e)
                complete = false
            }
            done += bytes
            show((done * 99 / total).toInt(), onProgress)
        }
        if (complete) prefs(ctx).edit().putBoolean(DONE, true).commit()
        show(100, onProgress)
    }

    private fun show(now: Int, onProgress: () -> Unit) {
        if (now == pct) return
        pct = now
        onProgress()
    }

    /** Un archivo de adentro de la carpeta: un nombre que quiera salir de ahi no vale. */
    fun inside(folder: File, name: String): File {
        val file = File(folder, name).canonicalFile
        if (!file.path.startsWith(folder.canonicalPath + File.separator)) throw FileNotFoundException(name)
        return file
    }
}

/** La puerta de la app de antes, solo para leer. En la de ahora esta apagada (AndroidManifest.xml). */
class MudanzaProvider : ContentProvider() {
    override fun onCreate(): Boolean {
        Mudanza.renameOwn(context!!) // Android lo llama antes de abrir cualquier pantalla
        return true
    }

    private fun checkCaller() {
        if (callingPackage != Mudanza.NOW.id || !Mudanza.isInstalled(context!!, Mudanza.NOW)) throw SecurityException("solo para la app de Zimu Stream")
    }

    override fun call(method: String, arg: String?, extras: Bundle?): Bundle {
        checkCaller()
        val folder = File(context!!.filesDir, Mudanza.FOLDER)
        val files = folder.walkTopDown().filter { it.isFile && it.extension !in setOf("part", "tmp") }.toList()
        return Bundle().apply {
            putBundle("ajustes", Bundle().apply {
                for ((name, value) in Mudanza.prefs(context!!).all) when (value) {
                    is String -> putString(name, value)
                    is Boolean -> putBoolean(name, value)
                }
            })
            putStringArray("archivos", files.map { it.relativeTo(folder).invariantSeparatorsPath }.toTypedArray())
            putLongArray("pesan", files.map { it.length() }.toLongArray())
        }
    }

    override fun openFile(uri: Uri, mode: String): ParcelFileDescriptor {
        checkCaller()
        val file = Mudanza.inside(File(context!!.filesDir, Mudanza.FOLDER), uri.getQueryParameter("f") ?: throw FileNotFoundException())
        return ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)
    }

    override fun getType(uri: Uri) = "application/octet-stream"
    override fun query(uri: Uri, projection: Array<String>?, selection: String?, args: Array<String>?, order: String?) = null
    override fun insert(uri: Uri, values: ContentValues?) = null
    override fun delete(uri: Uri, selection: String?, args: Array<String>?) = 0
    override fun update(uri: Uri, values: ContentValues?, selection: String?, args: Array<String>?) = 0
}
