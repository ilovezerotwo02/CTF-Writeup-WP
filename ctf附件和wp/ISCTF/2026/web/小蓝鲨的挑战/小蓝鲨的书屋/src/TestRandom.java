import java.io.*;
import java.nio.file.*;
import com.sun.net.httpserver.*;

public class TestRandom {
    public static void main(String[] a) throws Exception {
        PrintStream log = new PrintStream(new FileOutputStream("work\\random_test.log"), true, "UTF-8");
        HttpServer s = HttpServer.create(new java.net.InetSocketAddress("127.0.0.1", 18081), 0);
        s.createContext("/", ex -> {
            byte[] b = ex.getRequestBody().readAllBytes();
            log.println("[LOBBY] " + ex.getRequestMethod() + " " + ex.getRequestURI() + " body=" + new String(b, "UTF-8"));
            byte[] r = "accepted. still dark: reflect".getBytes("UTF-8");
            ex.sendResponseHeaders(200, r.length);
            ex.getResponseBody().write(r);
            ex.close();
        });
        s.start();

        byte[] raw = Files.readAllBytes(Paths.get(a[0]));
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        Object back = in.readObject();
        log.println("[RANDOM] readObject=" + back.getClass().getName());

        Class<?> kc = Class.forName("ctf.blueshark.book.KleeBook");
        java.lang.reflect.Method nested = kc.getDeclaredMethod("nested", Object.class);
        nested.setAccessible(true);
        Object word = nested.invoke(null, back);
        log.println("[RANDOM] nested=" + word);
        String ins = (String) kc.getField("INSCRIPTION").get(null);
        log.println("[RANDOM] match=" + ins.equals(word));

        Object r = Class.forName("ctf.blueshark.web.Shell")
                .getMethod("submit", String.class, byte[].class)
                .invoke(null, "random", ins.getBytes("UTF-8"));
        log.println("[RANDOM] submit=" + r);
        log.flush();
        System.exit(0);
    }
}