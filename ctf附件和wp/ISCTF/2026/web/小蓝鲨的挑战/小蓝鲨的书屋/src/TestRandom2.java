import java.io.*;
import java.nio.file.*;

public class TestRandom2 {
    public static void main(String[] a) throws Exception {
        PrintStream log = new PrintStream(new FileOutputStream("work\\r2.log"), true, "UTF-8");
        byte[] raw = Files.readAllBytes(Paths.get(a[0]));
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        Object back = in.readObject();
        log.println("readObject=" + back.getClass().getName());
        Class<?> kc = Class.forName("ctf.blueshark.book.KleeBook");
        java.lang.reflect.Method nested = kc.getDeclaredMethod("nested", Object.class);
        nested.setAccessible(true);
        Object word = nested.invoke(null, back);
        log.println("nested=" + word);
        log.flush();
        Runtime.getRuntime().halt(0);
    }
}