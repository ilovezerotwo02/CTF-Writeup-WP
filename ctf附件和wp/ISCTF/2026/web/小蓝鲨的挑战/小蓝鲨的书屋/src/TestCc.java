import java.io.*;
import java.nio.file.*;
import com.sun.net.httpserver.*;

public class TestCc {
    public static void main(String[] a) throws Exception {
        HttpServer s = HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 18080), 0);
        s.createContext("/", ex -> {
            byte[] b = ex.getRequestBody().readAllBytes();
            System.out.println("[LOBBY] " + ex.getRequestMethod() + " " + ex.getRequestURI() + " body=" + new String(b, "UTF-8"));
            byte[] r = "accepted. still dark: random reflect".getBytes("UTF-8");
            ex.sendResponseHeaders(200, r.length);
            ex.getResponseBody().write(r);
            ex.close();
        });
        s.start();
        System.setProperty("x", "1");

        byte[] raw = Files.readAllBytes(Paths.get(a[0]));
        Object obj = Class.forName("ctf.blueshark.book.SerialKiller")
                .getMethod("deserialize", byte[].class).invoke(null, (Object) raw);
        System.out.println("[CC] deserialized=" + obj.getClass().getName());
        if (obj instanceof java.io.Serializable) {
            Object r = obj.getClass().getMethod("deliver").invoke(obj);
            System.out.println("[CC] deliver=" + r);
        }
        s.stop(0);
    }
}