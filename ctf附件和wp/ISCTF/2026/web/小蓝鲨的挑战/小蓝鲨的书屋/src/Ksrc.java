import java.io.*;
public class K {
    static final int IDX = __IDX__;
    static final int NI = __NI__;
    static int sz() { try { return (int) new File("/flag").length(); } catch (Throwable t) { return 0; } }
    static int at(int i) {
        try {
            FileInputStream in = new FileInputStream("/flag");
            byte[] b = new byte[i + 1];
            int off = 0, n;
            while (off < b.length && (n = in.read(b, off, b.length - off)) > 0) off += n;
            in.close();
            return off > i ? (b[i] & 0xff) : 0;
        } catch (Throwable t) { return 0; }
    }
    public static void open() {
        int v;
        if (IDX < 0) { v = Math.min(sz(), 60); }
        else { int b = at(IDX); v = (NI == 0) ? ((b >> 4) & 15) : (b & 15); }
        try { Thread.sleep(200L + 300L * v); } catch (Throwable t) {}
    }
}