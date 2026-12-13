import java.io.*;
import java.nio.file.*;
import java.lang.reflect.*;

public class TestRandom6 {
    static PrintStream log;
    public static void main(String[] a) throws Exception {
        log = new PrintStream(new FileOutputStream("work\\r6.log"), true, "UTF-8");
        try {
            byte[] raw = Files.readAllBytes(Paths.get(a[0]));
            ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
            Object back = in.readObject();
            log.println("1 readObject=" + back.getClass().getName());
            Method nested = Class.forName("ctf.blueshark.book.KleeBook").getDeclaredMethod("nested", Object.class);
            nested.setAccessible(true);
            Object word = nested.invoke(null, back);
            log.println("2 nested=" + word + " match=" + "c3p0#PoolBackedDataSource".equals(word));
            Method sub = Class.forName("ctf.blueshark.web.Shell").getMethod("submit", String.class, byte[].class);
            Object r = sub.invoke(null, "random", "c3p0#PoolBackedDataSource".getBytes("UTF-8"));
            log.println("3 submit=" + r);
        } catch (Throwable t) {
            log.println("EX " + t.toString());
            Throwable c = t.getCause();
            while (c != null) { log.println("  cause " + c); c = c.getCause(); }
        }
        log.flush();
        Runtime.getRuntime().halt(0);
    }
}