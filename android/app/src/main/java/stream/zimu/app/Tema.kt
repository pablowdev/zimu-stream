package stream.zimu.app

import android.content.Context
import android.graphics.Color

/** Los colores elegidos en la pantalla (assets/tema.js en el celular, web/tema.js en la tele), para pintar igual lo que queda alrededor. */
class Tema(ctx: Context) {
    private val prefs = ctx.getSharedPreferences("tema", Context.MODE_PRIVATE)

    val light get() = prefs.getBoolean("claro", false)
    val background get() = pick("#262624", "#F0EEE6")
    val card get() = pick("#3A3A37", "#DEDACA")
    val text get() = pick("#F5F3EC", "#2B2A26")
    val soft get() = pick("#DEDACF", "#4A4841")
    val muted get() = pick("#B8B4A8", "#635F55")
    val accent get() = pick("#C44E3C", "#B8442F")
    val accentText get() = pick("#F09A83", "#A83C28")

    fun keep(name: String) = prefs.edit().putBoolean("claro", name == "claro").apply()

    private fun pick(dark: String, light: String) = Color.parseColor(if (this.light) light else dark)
}
