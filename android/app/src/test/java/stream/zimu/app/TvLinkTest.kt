package stream.zimu.app

import org.junit.After
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import java.io.IOException
import java.io.InputStream
import java.math.BigInteger
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.HttpURLConnection
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.net.URL
import java.security.MessageDigest
import kotlin.concurrent.thread

/** La conexion de la tele con la PC, con una PC de mentira en esta misma computadora. */
class TvLinkTest {
    private class Notebook : TvLink.Book {
        val pcs = LinkedHashMap<String, Pair<String, ByteArray>>()
        override fun key(pc: String) = synchronized(pcs) { pcs[pc]?.second }
        override fun save(pc: String, name: String, key: ByteArray) { synchronized(pcs) { pcs[pc] = name to key } }
        override fun forget(pc: String) { synchronized(pcs) { pcs.remove(pc) } }
        override fun names() = synchronized(pcs) { pcs.values.map { it.first } }
    }

    private val book = Notebook()
    private val port = freePort()
    private val localPort = freePort()
    // solo en esta maquina: si no, Windows pregunta en la pantalla si deja pasar a Java por el firewall
    private val here = InetAddress.getByName("127.0.0.1")
    private val tv = TvLink("tele1", "Tele del living", "secreto", book, port, localPort, waitPcMs = 1_500, address = here)

    @Before fun open() = tv.open()
    @After fun close() = tv.close()

    // ---- Lo mismo que hace teles.py, en chico
    private fun freePort() = ServerSocket(0, 1, InetAddress.getByName("127.0.0.1")).use { it.localPort }

    private fun call(): Socket {
        for (i in 1..100) try {
            return Socket("127.0.0.1", port).apply { soTimeout = 5_000 }
        } catch (_: IOException) {
            Thread.sleep(20)
        }
        throw IOException("la tele no escucha")
    }

    private fun Socket.say(line: String) = getOutputStream().write((line + "\n").toByteArray())

    private fun line(input: InputStream): List<String> {
        val text = StringBuilder()
        while (true) {
            val b = input.read()
            if (b < 0) throw IOException("cortaron")
            if (b == 10) return text.toString().split(" ")
            text.append(b.toChar())
        }
    }

    private fun meet(accept: Boolean = true, pc: String = "pc1"): String {
        val s = call()
        val secret = BigInteger("123456789abcdef", 16)
        val public = BigInteger.valueOf(2).modPow(secret, TvLink.PRIME).toString(16)
        val print = TvLink.hex(MessageDigest.getInstance("SHA-256").digest(public.toByteArray()))
        s.say("ZIMU1 conocer $pc ${TvLink.hex("PC de Ana".toByteArray())} $print")
        val answer = line(s.getInputStream())
        val key = TvLink.sharedKey(secret, BigInteger(answer[3], 16))
        s.say("clave $public")
        until { tv.candidates.isNotEmpty() }
        assertEquals(listOf("PC de Ana" to TvLink.number(key)), tv.candidates.map { it.name to it.number })
        s.say("") // un latido mientras el usuario mira el numero
        if (accept) {
            s.say("listo ${TvLink.proof(key, "pc")}")
            assertEquals(listOf("listo", TvLink.proof(key, "tele")), line(s.getInputStream()))
        } else {
            s.close()
        }
        until { tv.candidates.isEmpty() }
        return TvLink.number(key)
    }

    private fun ready(key: ByteArray = book.key("pc1")!!, pc: String = "pc1"): Socket {
        val s = call()
        s.say("ZIMU1 servir $pc abc")
        val (_, who, theirs, proof) = line(s.getInputStream())
        assertEquals("tele1", who)
        if (key.contentEquals(book.key(pc))) assertEquals(TvLink.proof(key, "tele", "abc", theirs), proof)
        s.say("pc ${TvLink.proof(key, "pc", "abc", theirs)}")
        return s
    }

    private fun serve(s: Socket, answer: String, seen: MutableList<String> = mutableListOf()) = thread {
        s.soTimeout = 10_000
        s.say("") // latido que puede cruzarse con el pedido
        val input = s.getInputStream()
        val head = StringBuilder()
        while (!head.endsWith("\r\n\r\n")) head.append(input.read().toChar())
        val length = Regex("(?i)content-length: (\\d+)").find(head)?.groupValues?.get(1)?.toInt() ?: 0
        repeat(length) { head.append(input.read().toChar()) }
        seen += head.toString()
        s.say("") // y otro justo antes de contestar
        s.getOutputStream().write("HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\n\r\n$answer".toByteArray())
        s.close()
    }

    private fun get(path: String, body: String? = null): Pair<Int, String> {
        val c = URL("http://127.0.0.1:$localPort$path").openConnection() as HttpURLConnection
        c.connectTimeout = 5_000
        c.readTimeout = 10_000
        if (body != null) {
            c.doOutput = true
            c.outputStream.use { it.write(body.toByteArray()) }
        }
        val code = c.responseCode
        return code to ((if (code < 400) c.inputStream else c.errorStream)?.readBytes()?.toString(Charsets.UTF_8) ?: "")
    }

    private fun until(what: () -> Boolean) {
        val limit = System.currentTimeMillis() + 5_000
        while (!what()) {
            assertTrue("no paso a tiempo", System.currentTimeMillis() < limit)
            Thread.sleep(10)
        }
    }

    // ---- Pruebas
    /** Los mismos valores que calcula test_teles.py: si una de las dos cambia, la tele y la PC dejan de entenderse. */
    @Test fun samesAsThePc() {
        val CLAVE = "da6eb49bcc9ec94bce970c693ae3d20305cb942a0b9a3eb99464166ce9c85366"
        val NUMERO = "1066"
        val PRUEBA = "d55f6efab782383d168c489f6362608f7b95f318906f45e49f40ae2ad3f2a40a"
        val a = BigInteger("1234567890abcdef", 16).pow(4)
        val b = BigInteger("fedcba0987654321", 16).pow(4)
        val key = TvLink.sharedKey(a, BigInteger.valueOf(2).modPow(b, TvLink.PRIME))
        assertEquals(CLAVE, TvLink.hex(key))
        assertEquals(NUMERO, TvLink.number(key))
        assertEquals(PRUEBA, TvLink.proof(key, "tele", "uno", "dos"))
        assertArrayEquals(key, TvLink.sharedKey(b, BigInteger.valueOf(2).modPow(a, TvLink.PRIME)))
    }

    @Test fun meetsOnceAndThenServes() {
        assertTrue(tv.waitsForPc())
        assertTrue(Regex("\\d{4}").matches(meet()))
        assertEquals(listOf("PC de Ana"), book.names())
        assertTrue(!tv.waitsForPc())
        val seen = mutableListOf<String>()
        serve(ready(), "hola tele", seen)
        until { tv.connected }
        assertEquals(200 to "hola tele", get("/secreto/api/web/add?x=1", "{\"url\":\"ñ\"}"))
        assertTrue(seen[0], seen[0].startsWith("POST /api/web/add?x=1 HTTP/1.1\r\n"))
        assertTrue(seen[0], seen[0].contains("{\"url\":"))
        assertTrue("la clave no sale de la tele", !seen[0].contains("secreto"))
    }

    @Test fun skipsAConnectionThatDied() {
        meet()
        serve(ready(), "buena")
        Thread.sleep(50)
        ready().close()
        until { tv.connected }
        assertEquals(200 to "buena", get("/secreto/tv/"))
    }

    @Test fun nobodyElseGetsIn() {
        meet()
        val refused = try { ready(ByteArray(32)).getInputStream().read() } catch (_: IOException) { -1 }
        assertEquals("una PC sin la clave", -1, refused)
        assertEquals("otra app de la tele", 403, get("/otra/api/web/overview").first)
        assertEquals("sin PC", 503, get("/secreto/tv/").first)
        val s = call()
        s.say("ZIMU1 conocer pc2 ${TvLink.hex("Otra".toByteArray())} 00")
        assertEquals("ya tiene PC", -1, s.getInputStream().read())
    }

    @Test fun leavesItUnsavedIfTheUserDoesNotConnect() {
        meet(accept = false)
        assertTrue(book.names().isEmpty())
    }

    @Test fun answersTheSearchAndForgets() {
        fun ask(): String = DatagramSocket(0, here).use { udp ->
            udp.soTimeout = 2_000
            val q = "ZIMU1 buscar".toByteArray()
            udp.send(DatagramPacket(q, q.size, InetAddress.getByName("127.0.0.1"), port))
            DatagramPacket(ByteArray(600), 600).also { udp.receive(it) }.let { String(it.data, 0, it.length) }
        }
        call().close() // ya escucha
        val name = TvLink.hex("Tele del living".toByteArray())
        assertEquals("ZIMU1 tele tele1 $name 1", ask())
        meet()
        assertEquals("ZIMU1 tele tele1 $name 0", ask())
        val key = book.key("pc1")!!
        call().say("ZIMU1 olvidar pc1 ${TvLink.proof(key, "otra cosa")}")
        Thread.sleep(100)
        assertEquals(listOf("PC de Ana"), book.names())
        call().say("ZIMU1 olvidar pc1 ${TvLink.proof(key, "olvidar")}")
        until { book.names().isEmpty() }
    }
}
