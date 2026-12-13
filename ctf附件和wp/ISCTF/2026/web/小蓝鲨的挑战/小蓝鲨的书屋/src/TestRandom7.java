import java.io.*;
import java.util.*;
public class TestRandom7 {
  public static void main(String[] a) throws Exception {
    byte[] raw = java.nio.file.Files.readAllBytes(java.nio.file.Paths.get(a[0]));
    Object back;
    try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(raw))) { back = in.readObject(); }
    System.out.println("obj=" + back.getClass().getName());
    Object m = back.getClass().getMethod("getUserOverrides", new Class[0]).invoke(back, new Object[0]);
    System.out.println("map=" + m);
    String word = (String) ((Map) m).get("word");
    System.out.println("word=" + word);
    System.out.println("match=" + "c3p0#PoolBackedDataSource".equals(word));
    // full chain to lobby
    Class<?> shell = Class.forName("ctf.blueshark.web.Shell");
    Object r = shell.getMethod("submit", String.class, byte[].class).invoke(null, "random", "c3p0#PoolBackedDataSource".getBytes("UTF-8"));
    System.out.println("submit=" + r);
    Runtime.getRuntime().halt(0);
  }
}