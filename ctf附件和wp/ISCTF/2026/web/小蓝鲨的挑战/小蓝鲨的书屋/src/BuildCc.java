import java.io.*;
import java.lang.reflect.*;
public class BuildCc {
  static byte[] ser(Object o) throws Exception {
    ByteArrayOutputStream b = new ByteArrayOutputStream();
    try (ObjectOutputStream out = new ObjectOutputStream(b)) { out.writeObject(o); }
    return b.toByteArray();
  }
  public static void main(String[] a) throws Exception {
    Class<?> c = Class.forName("ctf.blueshark.book.ShelfNote");
    Field f = c.getDeclaredField("spoken"); f.setAccessible(true);
    for (int i = 0; i < a.length; i++) {
      Object o = c.getDeclaredConstructor().newInstance();
      f.set(o, a[i].getBytes("UTF-8"));
      byte[] raw = ser(o);
      System.out.println("@@ " + a[i] + " " + raw.length);
      System.out.write(raw); System.out.flush();
    }
  }
}