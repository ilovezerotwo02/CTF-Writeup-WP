import java.io.*;
import java.nio.file.*;
import java.lang.reflect.*;

public class TestRandom5 {
    static PrintStream log;
    public static void main(String[] a) throws Exception {
        log = new PrintStream(new FileOutputStream("work\\r5.log"), true, "UTF-8");
        try {
            byte[] raw = Files.readAllBytes(Paths.get(a[0]));
            ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
            Object back = in.readObject();
            log.println("1 readObject=" + back.getClass().getName());
            Class<?> kc = Class.forName("ctf.blueshark.book.KleeBook");
            Method nested = kc.getDeclaredMethod("nested", Object.class);
            nested.setAccessible(true);
            Object word = nested.invoke(null, back);
            String ins = (String) kc.getField("INSCRIPTION").get(null);
            log.println("2 nested=" + word + " match=" + ins.equals(word));
            Object r = Class.forName("ctf.blueshark.web.Shell")
                    .getMethod("submit", String.class, byte[].class)
                    .invoke(null, "random", ins.getBytes("UTF-8"));
            log.println("3 submit=" + r);
        } catch (Throwable t) {
            log.println("EX " + t);
        }
        log.flush();
        Runtime.getRuntime().halt(0);
    }
}