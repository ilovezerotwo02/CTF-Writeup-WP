import java.io.*;
import java.nio.file.*;
import java.lang.reflect.*;

public class TestRandom3 {
    public static void main(String[] a) throws Exception {
        PrintStream log = new PrintStream(new FileOutputStream("work\\r3.log"), true, "UTF-8");
        byte[] raw = Files.readAllBytes(Paths.get(a[0]));
        ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw));
        Object back = in.readObject();
        log.println("readObject=" + back.getClass().getName());
        try {
            Method g = back.getClass().getMethod("getUserOverrides", new Class[0]);
            Object m = g.invoke(back, new Object[0]);
            log.println("userOverrides=" + m + " class=" + (m == null ? "null" : m.getClass().getName()));
            if (m != null) log.println("word=" + ((java.util.Map) m).get("word"));
        } catch (Throwable t) { log.println("ERR " + t); }
        log.flush();
        Runtime.getRuntime().halt(0);
    }
}