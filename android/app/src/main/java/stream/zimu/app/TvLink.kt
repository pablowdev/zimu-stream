package stream.zimu.app

import java.io.ByteArrayOutputStream
import java.io.IOException
import java.io.InputStream
import java.math.BigInteger
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.Socket
import java.net.SocketTimeoutException
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.ArrayDeque
import java.util.Collections
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CopyOnWriteArrayList
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec
import kotlin.concurrent.thread

/**
 * Une la tele con la PC por la red de la casa. La que llama es la PC (Windows deja salir y no deja entrar): la tele espera en [port]
 * mientras la app esta abierta.
 *
 * Una PC nueva y la tele muestran el mismo numero de 4 cifras; cuando el usuario toca «Conectar» en la PC, queda guardada en [book].
 * Desde ahi la PC deja varias conexiones listas. Lo que piden la pantalla y el reproductor entra por [localPort], que solo atiende a esta
 * app (hay que saber [token]), y usa una de esas conexiones.
 *
 * Del otro lado esta teles.py, donde se explican los mensajes. Solo usa java.net: se prueba sin una tele.
 */
class TvLink(
    private val id: String,
    private val name: String,
    private val token: String,
    private val book: Book,
    private val port: Int = 47010,
    private val localPort: Int = 47011,
    private val waitPcMs: Long = 20_000,
    private val address: InetAddress? = null, // por donde escucha a la PC; las pruebas, solo en la propia maquina
    private val onChange: () -> Unit = {}
) {
    /** Las PC que ya se conectaron una vez. */
    interface Book {
        fun key(pc: String): ByteArray?
        fun save(pc: String, name: String, key: ByteArray)
        fun forget(pc: String)
        fun names(): List<String>
    }

    /** Una PC que espera que el usuario vea que el numero es el mismo. */
    class Candidate(val name: String, val number: String)

    private class Idle(val socket: Socket, val pc: String) {
        var beat = now()
    }

    val candidates = CopyOnWriteArrayList<Candidate>()

    /** El usuario pidio conectar otra PC aunque ya haya una guardada. */
    @Volatile var welcoming = false

    /** Hay una PC del otro lado. */
    @Volatile var connected = false
        private set

    val url get() = "http://127.0.0.1:$localPort/$token"

    @Volatile private var open = false
    @Volatile private var lastSeen = now() - 60_000
    private val idle = ArrayDeque<Idle>()
    private val sockets: MutableSet<AutoCloseable> = Collections.newSetFromMap(ConcurrentHashMap())

    fun open() {
        if (open) return
        open = true
        background { listen(port, address) { greet(it) } }
        background { listen(localPort, InetAddress.getByName("127.0.0.1")) { relay(it) } }
        background { answerSearches() }
        background { watch() }
    }

    fun close() {
        open = false
        for (s in sockets) quiet { s.close() }
        sockets.clear()
        synchronized(idle) {
            idle.clear()
            (idle as Object).notifyAll()
        }
        candidates.clear()
        connected = false
        lastSeen = now() - 60_000
    }

    // ---- Esperar a la PC
    private fun listen(port: Int, address: InetAddress?, attend: (Socket) -> Unit) {
        while (open) {
            try {
                ServerSocket().use { server ->
                    sockets += server
                    server.reuseAddress = true
                    server.bind(InetSocketAddress(address, port), 50)
                    while (open) {
                        val s = server.accept()
                        sockets += s
                        background {
                            try {
                                attend(s)
                            } catch (_: Exception) { // corto la PC, o no era una PC con Zimu Stream
                                drop(s)
                            }
                        }
                    }
                }
            } catch (_: IOException) { // el puerto sigue ocupado por la vez anterior: se prueba de nuevo
                if (open) Thread.sleep(500)
            }
        }
    }

    /** Contesta a la PC que pregunta en la red si hay alguna tele. */
    private fun answerSearches() {
        while (open) {
            try {
                DatagramSocket(null).use { udp ->
                    sockets += udp
                    udp.reuseAddress = true
                    udp.bind(InetSocketAddress(address, port))
                    val packet = DatagramPacket(ByteArray(600), 600)
                    while (open) {
                        packet.length = 600
                        udp.receive(packet)
                        if (String(packet.data, 0, packet.length) != "ZIMU1 buscar") continue
                        val answer = "ZIMU1 tele $id ${hex(name.toByteArray())} ${if (waitsForPc()) 1 else 0}".toByteArray()
                        udp.send(DatagramPacket(answer, answer.size, packet.socketAddress))
                    }
                }
            } catch (_: IOException) {
                if (open) Thread.sleep(500)
            }
        }
    }

    fun waitsForPc() = welcoming || book.names().isEmpty()

    private fun greet(s: Socket) {
        s.soTimeout = 5_000
        s.tcpNoDelay = true
        val hello = words(s.getInputStream())
        if (hello.size < 4 || hello[0] != "ZIMU1") throw IOException("no es Zimu Stream")
        val pc = hello[2]
        when (hello[1]) {
            "conocer" -> meet(s, pc, text(hello[3]), hello[4])
            "servir" -> serve(s, pc, hello[3])
            "olvidar" -> {
                val key = book.key(pc) ?: throw IOException("no la conozco")
                if (!same(hello[3], proof(key, "olvidar"))) throw IOException("no es esa PC")
                book.forget(pc)
                synchronized(idle) { idle.filter { it.pc == pc }.forEach { idle.remove(it); drop(it.socket) } }
                drop(s)
                connected = false
                lastSeen = now() - 60_000
                onChange()
            }
            else -> throw IOException("no se que pide")
        }
    }

    private fun meet(s: Socket, pc: String, pcName: String, print: String) {
        if (!waitsForPc() || candidates.size >= 4) throw IOException("ya tiene PC")
        val secret = BigInteger(256, random).setBit(0)
        say(s, "tele", id, hex(name.toByteArray()), TWO.modPow(secret, PRIME).toString(16))
        val public = words(s.getInputStream()).let { if (it[0] == "clave") it[1] else throw IOException("falta la clave") }
        if (hex(MessageDigest.getInstance("SHA-256").digest(public.toByteArray())) != print) throw IOException("cambio la clave")
        val key = sharedKey(secret, BigInteger(public, 16))
        val candidate = Candidate(pcName, number(key))
        candidates += candidate
        onChange()
        try {
            s.soTimeout = STALE_MS.toInt() // mientras espera al usuario, la PC manda latidos
            val last = words(s.getInputStream())
            if (last[0] != "listo" || !same(last[1], proof(key, "pc"))) throw IOException("no es la misma PC")
            book.save(pc, pcName, key)
            welcoming = false
            say(s, "listo", proof(key, "tele"))
        } finally {
            candidates -= candidate
            drop(s)
            onChange()
        }
    }

    private fun serve(s: Socket, pc: String, theirs: String) {
        val key = book.key(pc) ?: throw IOException("no la conozco")
        val mine = hex(ByteArray(16).also { random.nextBytes(it) })
        say(s, "tele", id, mine, proof(key, "tele", theirs, mine))
        val answer = words(s.getInputStream())
        if (answer[0] != "pc" || !same(answer[1], proof(key, "pc", theirs, mine))) throw IOException("no es esa PC")
        synchronized(idle) {
            if (!open) return drop(s)
            idle.addLast(Idle(s, pc))
            (idle as Object).notifyAll()
        }
        refresh()
    }

    // ---- Las conexiones que la PC dejo listas
    /** Cada segundo se escuchan los latidos: si la PC se durmio o se apago, no avisa, solo deja de latir. */
    private fun watch() {
        while (open) {
            synchronized(idle) { idle.filter { !beats(it) }.forEach { idle.remove(it); drop(it.socket) } }
            refresh()
            Thread.sleep(1_000)
        }
    }

    private fun beats(c: Idle): Boolean = try {
        c.socket.soTimeout = 1
        val input = c.socket.getInputStream()
        var closed = false
        while (!closed) if (input.read() < 0) closed = true else c.beat = now()
        false
    } catch (_: SocketTimeoutException) { // no hay nada mas para leer
        now() - c.beat < STALE_MS
    } catch (_: IOException) {
        false
    }

    /** Con un video y la pantalla pidiendo a la vez puede no quedar ninguna libre un instante: eso no es que la PC se fue. */
    private fun refresh() {
        if (synchronized(idle) { idle.isNotEmpty() }) lastSeen = now()
        val any = now() - lastSeen < 3_000
        if (any != connected) {
            connected = any
            onChange()
        }
    }

    private fun take(until: Long): Idle? = synchronized(idle) {
        while (open) {
            while (true) {
                val c = idle.pollLast() ?: break
                if (beats(c)) return c
                drop(c.socket)
            }
            val left = until - now()
            if (left <= 0) return null
            (idle as Object).wait(left)
        }
        null
    }

    // ---- Los pedidos de la pantalla y del reproductor
    private fun relay(client: Socket) {
        client.soTimeout = 15_000
        val request = readRequest(client.getInputStream())
        if (request == null) {
            answer(client, "403 Forbidden")
            return
        }
        val until = now() + waitPcMs
        while (true) {
            val pc = take(until) ?: return answer(client, "503 Service Unavailable")
            if (pass(pc, request, client)) return drop(client)
        }
    }

    /** Lee el pedido entero y le saca la clave de la direccion. null si no la trae: lo mando otra app. */
    private fun readRequest(input: InputStream): ByteArray? {
        val head = ByteArrayOutputStream()
        while (true) {
            val b = input.read()
            if (b < 0 || head.size() > 32_768) throw IOException("pedido cortado")
            head.write(b)
            if (b == 10 && head.size() > 3) {
                val h = head.toByteArray()
                if (h[h.size - 2] == 13.toByte() && h[h.size - 3] == 10.toByte()) break
            }
        }
        val text = head.toString("ISO-8859-1")
        val target = text.substringBefore("\r\n").split(" ").getOrElse(1) { "" }
        if (!target.startsWith("/$token/")) return null
        val length = Regex("(?im)^content-length: *(\\d+)").find(text)?.groupValues?.get(1)?.toIntOrNull() ?: 0
        if (length > 1_000_000) return null
        val out = ByteArrayOutputStream()
        out.write(text.replaceFirst("/$token/", "/").toByteArray(Charsets.ISO_8859_1))
        repeat(length) { input.read().let { b -> if (b < 0) throw IOException("pedido cortado") else out.write(b) } }
        return out.toByteArray()
    }

    /** false: esa conexion ya no servia y no contesto nada; se prueba con otra. */
    private fun pass(pc: Idle, request: ByteArray, client: Socket): Boolean {
        try {
            val first = try {
                pc.socket.soTimeout = 4_000
                pc.socket.getOutputStream().write(request)
                firstByte(pc)
            } catch (_: IOException) {
                -1
            }
            if (first < 0) return false
            val out = client.getOutputStream()
            out.write(first)
            val buffer = ByteArray(1 shl 16)
            while (true) {
                val n = patiently { pc.socket.getInputStream().read(buffer) }
                if (n < 0) return true
                out.write(buffer, 0, n)
            }
        } finally {
            drop(pc.socket)
        }
    }

    private fun firstByte(pc: Idle): Int {
        while (true) {
            val b = patiently { pc.socket.getInputStream().read() }
            if (b != 10) return b // un latido que venia en camino
        }
    }

    /** Preparar una respuesta puede llevar un rato: se espera mientras la PC siga ahi. */
    private fun patiently(read: () -> Int): Int {
        val limit = now() + 90_000
        while (true) {
            try {
                return read()
            } catch (e: SocketTimeoutException) {
                if (!connected || now() > limit) throw e
            }
        }
    }

    private fun answer(client: Socket, status: String) {
        quiet { client.getOutputStream().write("HTTP/1.0 $status\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".toByteArray()) }
        drop(client)
    }

    private fun drop(s: Socket) {
        sockets -= s
        quiet { s.close() }
    }

    private fun background(work: () -> Unit) = thread(isDaemon = true, name = "tele") {
        try {
            work()
        } catch (_: Exception) { // se corto algo mientras se cerraba la app
        }
    }

    companion object {
        /** Sin latidos en este tiempo, la PC ya no esta. */
        const val STALE_MS = 13_000L
        private val random = SecureRandom()
        private val TWO = BigInteger.valueOf(2)

        /** El mismo de teles.py: RFC 3526, grupo 14. */
        val PRIME = BigInteger(
            "FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74020BBEA63B139B22514A08798E3404DD" +
                "EF9519B3CD3A431B302B0A6DF25F14374FE1356D6D51C245E485B576625E7EC6F44C42E9A637ED6B0BFF5CB6F406B7ED" +
                "EE386BFB5A899FA5AE9F24117C4B1FE649286651ECE45B3DC2007CB8A163BF0598DA48361C55D39A69163FA8FD24CF5F" +
                "83655D23DCA3AD961C62F356208552BB9ED529077096966D670C354E4ABC9804F1746C08CA18217C32905E462E36CE3B" +
                "E39E772C180E86039B2783A2EC07A28FB5C55DF06F4C52C9DE2BCBF6955817183995497CEA956AE515D2261898FA0510" +
                "15728E5A8AACAA68FFFFFFFFFFFFFFFF",
            16
        )

        private fun now() = System.nanoTime() / 1_000_000

        private inline fun quiet(work: () -> Unit) = try {
            work()
        } catch (_: Exception) {
        }

        fun hex(b: ByteArray) = b.joinToString("") { "%02x".format(it) }

        fun unhex(s: String) = ByteArray(s.length / 2) { s.substring(it * 2, it * 2 + 2).toInt(16).toByte() }

        private fun text(hex: String) = String(unhex(hex)).take(60)

        /** Sale igual en las dos puntas y no viaja nunca. */
        fun sharedKey(secret: BigInteger, public: BigInteger): ByteArray {
            if (public <= BigInteger.ONE || public >= PRIME - BigInteger.ONE) throw IOException("clave invalida")
            val raw = public.modPow(secret, PRIME).toString(16).padStart(512, '0')
            return MessageDigest.getInstance("SHA-256").digest("zimu-tele".toByteArray() + unhex(raw))
        }

        fun proof(key: ByteArray, vararg parts: String): String {
            val mac = Mac.getInstance("HmacSHA256").apply { init(SecretKeySpec(key, "HmacSHA256")) }
            return hex(mac.doFinal(parts.joinToString("|").toByteArray()))
        }

        /** Las 4 cifras que muestran la tele y la PC. */
        fun number(key: ByteArray) = "%04d".format(proof(key, "numero").take(8).toLong(16) % 10_000)

        private fun same(a: String, b: String) = MessageDigest.isEqual(a.toByteArray(), b.toByteArray())

        private fun say(s: Socket, vararg words: String) =
            s.getOutputStream().write((words.joinToString(" ") + "\n").toByteArray())

        /** Un renglon, de a un byte: lo que sigue ya es otra cosa. Los renglones vacios son latidos. */
        private fun words(input: InputStream): List<String> {
            val line = ByteArrayOutputStream()
            while (line.size() < 2_000) {
                val b = input.read()
                if (b < 0) throw IOException("cortaron")
                if (b != 10) line.write(b) else if (line.size() > 0) return line.toString("UTF-8").split(" ")
            }
            throw IOException("renglon demasiado largo")
        }
    }
}
