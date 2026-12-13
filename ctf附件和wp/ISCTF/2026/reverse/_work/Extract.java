import jstego.Jstego;
import java.io.File;
public class Extract {
  public static void main(String[] args) throws Exception {
    Jstego j = new Jstego(new File(args[0]));
    System.out.println("type=" + j.getStegoType() + " max=" + j.jstegMaxFileSize());
    j.huffmanDecode();
    j.jstegoSeek();
    System.out.println("done");
  }
}
