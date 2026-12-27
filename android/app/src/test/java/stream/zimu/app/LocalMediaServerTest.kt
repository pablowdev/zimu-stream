package stream.zimu.app

import okhttp3.OkHttpClient
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.net.InetAddress
import java.net.ServerSocket
import java.net.Socket
import java.util.Collections
import kotlin.concurrent.thread

class LocalMediaServerTest {
    private val data = ByteArray(8_000_000) { (it * 31).toByte() }

    private fun pide(url: String, range: String = "") = Socket("127.0.0.1", java.net.URI(url).port).apply {
        soTimeout = 5_000
        getOutputStream().write("GET ${java.net.URI(url).path} HTTP/1.1\r\n$range\r\n".toByteArray())
    }

    private fun entero(url: String, range: String = ""): Pair<String, ByteArray> {
        val all = pide(url, range).use { it.getInputStream().readBytes() }
        val head = String(all, Charsets.ISO_8859_1).substringBefore("\r\n\r\n")
        return head to all.copyOfRange(head.length + 4, all.size)
    }

    /** La pantalla corta los pedidos a cada rato: al saltar por el video, al tener bastante y al cerrarlo. La app se cerraba con cualquiera. */
    @Test
    fun siLaPantallaCortaElPedidoLaAppNoSeCierra() {
        val file = File.createTempFile("zimu", ".mp4").apply { writeBytes(data) }
        val closed = Collections.synchronizedList(mutableListOf<Throwable>()) // lo que en el telefono cierra la app
        val before = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { _, e -> closed.add(e) }
        ServerSocket(0, 50, InetAddress.getByName("127.0.0.1")).use { pc -> // la PC: manda la mitad y corta
            thread(isDaemon = true) {
                try {
                    while (true) pc.accept().use { s ->
                        s.getInputStream().bufferedReader().let { r -> generateSequence(r::readLine).takeWhile { it.isNotEmpty() }.count() }
                        s.getOutputStream().write("HTTP/1.1 200 OK\r\nContent-Length: 1000\r\nConnection: close\r\n\r\n".toByteArray() + data.copyOf(500))
                    }
                } catch (_: java.io.IOException) { // se termino la prueba
                }
            }
            val server = LocalMediaServer({ file }, { OkHttpClient() }, { "http://127.0.0.1:${pc.localPort}" }, { "" }, { "" })
            try {
                server.start()
                repeat(8) {
                    pide(server.localMediaUrl("GbDCWkTeOgA")).apply { getInputStream().read(); setSoLinger(true, 0) }.close()
                }
                val (head, body) = entero(server.localMediaUrl("GbDCWkTeOgA"), "Range: bytes=100-199\r\n")
                assertTrue(head, head.startsWith("HTTP/1.1 206") && head.contains("Content-Range: bytes 100-199/8000000"))
                assertTrue(body.contentEquals(data.copyOfRange(100, 200)))
                assertTrue(entero(server.localMediaUrl("GbDCWkTeOgA")).second.contentEquals(data))
                assertTrue("lo que llega cortado de la PC no lleva nada de mas", entero(server.pcProxyUrl("/video.mp4")).second.contentEquals(data.copyOf(500)))
                Thread.sleep(300)
                assertEquals(emptyList<Throwable>(), closed)
            } finally {
                server.stop()
                Thread.setDefaultUncaughtExceptionHandler(before)
                file.delete()
            }
        }
    }
}
