import java.io.*;
public class TestCc2 {
  public static void main(String[] a) throws Exception {
    byte[] raw = java.nio.file.Files.readAllBytes(java.nio.file.Paths.get(a[0]));
    Class<?> sk = Class.forName("ctf.blueshark.book.SerialKiller");
    Object obj = sk.getMethod("deserialize", byte[].class).invoke(null, (Object) raw);
    System.out.println("deserialized=" + obj.getClass().getName());
    Object r = obj.getClass().getMethod("deliver", new Class[0]).invoke(obj, new Object[0]);
    System.out.println("deliver=" + r);
    Runtime.getRuntime().halt(0);
  }
}