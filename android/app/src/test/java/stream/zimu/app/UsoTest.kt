package stream.zimu.app

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.io.File
import java.io.IOException
import java.net.InetAddress
import java.net.ServerSocket
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/** El aviso de que alguien usa la app (Uso.kt), con un zimu.stream de mentira. Las mismas pruebas que tiene uso.py en pruebas/test_uso.py. */
class UsoTest {
    private val server = ServerSocket(0, 50, InetAddress.getByName("127.0.0.1"))
    private val got = LinkedBlockingQueue<List<String>>() // primer renglon, cabezas y cuerpo de cada aviso
    private val folder = File.createTempFile("zimu", "uso").apply { delete(); mkdirs() }
    private val file = File(folder, "uso.txt")
    @Volatile private var answer: String? = null // nada: se corta
    private var hour = 1_800_000_000L
    private var steady = 1_000L

    @Before fun open() {
        thread(isDaemon = true) {
            try {
                while (true) server.accept().use { s ->
                    val input = s.getInputStream().bufferedReader()
                    val head = generateSequence(input::readLine).takeWhile { it.isNotEmpty() }.toList()
                    val body = CharArray(head.first { it.startsWith("Content-Length:") }.substringAfter(":").trim().toInt()).also { input.read(it) }
                    got.add(head + String(body))
                    answer?.let {
                        val code = if (it.startsWith("503")) "503 No" else "200 OK"
                        val says = it.removePrefix("503")
                        s.getOutputStream().write("HTTP/1.1 $code\r\nContent-Length: ${says.length}\r\nConnection: close\r\n\r\n$says".toByteArray())
                    }
                }
            } catch (_: IOException) { // se termino la prueba
            }
        }
    }

    @After fun close() {
        server.close()
        folder.deleteRecursively()
    }

    private fun app(new: Boolean = true, to: String = "http://127.0.0.1:${server.localPort}/uso") =
        Uso(file, to, "android", "3.6.0", "es", { new }, { hour }, { steady })

    private fun pass(seconds: Long) {
        hour += seconds
        steady += seconds
    }

    /** La usa, espera a que termine con la respuesta, y devuelve lo que mando, si mando algo. */
    private fun use(x: Uso, touch: Boolean = true, allowed: () -> Boolean = { true }): String? {
        if (touch) x.used()
        repeat(2) { x.report(allowed) } // de a uno: el segundo no manda nada
        val busy = Uso::class.java.getDeclaredField("sending").apply { isAccessible = true }
        while (synchronized(x) { busy.getBoolean(x) }) Thread.sleep(2)
        return got.poll()?.last().also { assertTrue(got.isEmpty()) }
    }

    private fun says(day: String, wait: Long, aside: Boolean = false) = """{"dia":"$day","aparte":$aside,"espera":$wait}"""
    private fun part(body: String?, name: String) = Regex("\"$name\":\"?([^\",}]*)").find(body!!)!!.groupValues[1]

    @Test fun onceADayWithoutSayingWho() {
        answer = says("2027-01-15", 6 * 3600)
        var x = app()
        assertEquals(null, use(x, touch = false)) // abierta, pero no la usa nadie
        x.used()
        x.report { true }
        val sent = got.poll(5, TimeUnit.SECONDS)!!
        assertEquals("POST /uso HTTP/1.1", sent[0])
        assertEquals(setOf("user-agent", "content-type", "content-length", "host", "connection", "accept-encoding"), sent.subList(1, sent.size - 1).map { it.substringBefore(":").lowercase() }.toSet())
        assertTrue("User-Agent: ZimuStream/3.6.0" in sent)
        val first = sent.last()
        // Las mismas cosas, con los mismos nombres, que la PC
        assertEquals("""{"n":"${part(first, "n")}","que":"android","version":"3.6.0","idioma":"es","primera":"","antes":"","nueva":true,"aparte":false}""", first)
        assertTrue(Regex("[0-9a-f]{16}").matches(part(first, "n")))
        while (x.isDue) Thread.sleep(5)
        assertEquals(null, use(x))
        pass(6 * 3600 - 1)
        x = app(new = false) // se cerro y se volvio a abrir
        assertEquals(null, use(x))
        pass(1)
        answer = says("2027-01-16", 6 * 3600)
        val second = use(x)
        assertEquals(listOf("2027-01-15", "2027-01-15", "true"), listOf("primera", "antes", "nueva").map { part(second, it) })
        assertNotEquals(part(first, "n"), part(second, "n")) // no hay un numero que siga a nadie
        pass(30 * 86_400)
        val third = use(x)
        assertEquals(listOf("2027-01-15", "2027-01-16"), listOf("primera", "antes").map { part(third, it) })
        assertEquals(listOf("uso.txt"), folder.list()!!.toList())
    }

    @Test fun sendsTheSameOneUntilItArrives() {
        var x = app()
        val first = use(x)
        val sent = mutableListOf<String?>()
        for (wait in listOf(59L, 1L, 299L, 1L, 1799L, 1L, 1800L)) { // al minuto, a los cinco y a la media hora; despues espera a que la usen de nuevo
            pass(wait)
            sent.add(use(x, touch = false))
        }
        assertEquals(listOf(null, first, null, first, null, first, null), sent)
        x = app(new = false)
        assertEquals(first, use(x))
        answer = says("2027-01-15", 1)
        pass(60)
        assertEquals(first, use(x))
        assertFalse(x.isDue)
        pass(1) // esa respuesta era de otro dia: enseguida cuenta la de hoy
        assertEquals("2027-01-15", part(use(x), "antes"))
    }

    @Test fun aStrangeAnswerIsNotKept() {
        val x = app()
        val before = file.readText()
        val strange = listOf(
            "<html>", "", "[]", "503", "503" + says("2027-01-15", 60), """{"dia":"ayer","aparte":false,"espera":60}""", """{"dia":"2027-01-15 ","aparte":false,"espera":60}""", """{"dia":"2027-01-15","espera":60}""",
            says("2027-01-15", 0), says("2027-01-15", -5), says("2027-01-15", 999_999), says("2027-01-15", 99_999_999_999),
        )
        for (bad in strange) {
            answer = bad
            pass(3600)
            assertTrue(bad, use(x) != null)
            assertTrue(bad, x.isDue)
            assertEquals(bad, before, file.readText())
        }
        answer = says("2027-01-15", 60)
        pass(1800)
        use(x)
        assertFalse(x.isDue)
    }

    @Test fun decidesOnlyOnceIfItIsNew() {
        answer = says("2027-01-15", 60)
        for (new in listOf(true, false)) {
            app(new)
            assertEquals(new.toString(), part(use(app(!new)), "nueva"))
            file.delete()
        }
        for (broken in listOf("", "{", "\\u12", "nueva=si\nn=zz\nvence=x\nprimera=ayer", "nueva=true\nn=zz")) { // roto: no se cuenta como nueva
            file.writeText(broken)
            val sent = use(app())
            assertEquals(broken, listOf("", ""), listOf("primera", "antes").map { part(sent, it) })
            assertEquals(broken, (broken.startsWith("nueva=true")).toString(), part(sent, "nueva"))
            assertTrue(broken, Regex("[0-9a-f]{16}").matches(part(sent, "n")))
        }
    }

    @Test fun aDayThatWasNotCountedChangesNothing() {
        val x = app()
        answer = says("", 60)
        use(x)
        assertTrue(x.isFirst)
        pass(60)
        answer = says("2027-01-15", 60, aside = true)
        use(x)
        pass(60)
        answer = says("2027-01-16", 60)
        assertEquals(listOf("", "2027-01-15", "true"), use(x).let { s -> listOf("primera", "antes", "aparte").map { part(s, it) } })
        pass(60)
        assertEquals(listOf("2027-01-16", "2027-01-16", "false"), use(x).let { s -> listOf("primera", "antes", "aparte").map { part(s, it) } })
    }

    @Test fun onlyIfItMay() {
        answer = says("2027-01-15", 3600)
        assertFalse(app(to = "").isDue)
        assertEquals(null, use(app(to = "")))
        val x = app()
        assertEquals(null, use(x) { false }) // lo apagaron, o la PC no dijo nada todavia
        assertEquals("2027-01-15", use(x).let { file.readLines().first { l -> l.startsWith("antes=") }.substringAfter("=") })
        hour -= 86_400 // le atrasaron el reloj: avisa de mas, y se le contesta que hoy ya se conto
        assertTrue(use(x) != null)
        assertFalse(x.isDue)
    }
}
