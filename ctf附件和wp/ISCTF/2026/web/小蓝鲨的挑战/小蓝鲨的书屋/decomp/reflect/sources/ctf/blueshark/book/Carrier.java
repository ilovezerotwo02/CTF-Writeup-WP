package ctf.blueshark.book;

/* loaded from: Carrier.class */
public final class Carrier implements java.io.Serializable {
    private static final long serialVersionUID = 1;
    private final byte[] code;

    public Carrier(byte[] code) {
        this.code = code;
    }

    private void readObject(java.io.ObjectInputStream in) throws java.lang.Exception {
        in.defaultReadObject();
        java.lang.String name = name(this.code);
        java.lang.Class<?> type = new ctf.blueshark.book.Carrier.Loader().define(name, this.code);
        type.getMethod("open", new java.lang.Class[0]).invoke(null, new java.lang.Object[0]);
    }

    static java.lang.String name(byte[] code) {
        if (code == null || code.length < 10 || (code[0] & 255) != 202 || (code[1] & 255) != 254) {
            throw new java.lang.IllegalArgumentException("not a class");
        }
        int count = u2(code, 8);
        java.lang.String[] utf = new java.lang.String[count];
        int[] className = new int[count];
        int p = 10;
        int i = 1;
        while (i < count && p < code.length) {
            int i2 = p;
            int p2 = p + 1;
            int tag = code[i2] & 255;
            switch (tag) {
                case 1:
                    int n = u2(code, p2);
                    int p3 = p2 + 2;
                    utf[i] = new java.lang.String(code, p3, n, java.nio.charset.StandardCharsets.UTF_8);
                    p = p3 + n;
                    break;
                case 2:
                case 13:
                case 14:
                default:
                    throw new java.lang.IllegalArgumentException("bad class");
                case 3:
                case 4:
                case 9:
                case 10:
                case 11:
                case 12:
                case 17:
                case 18:
                    p = p2 + 4;
                    break;
                case 5:
                case 6:
                    p = p2 + 8;
                    i++;
                    break;
                case 7:
                    className[i] = u2(code, p2);
                    p = p2 + 2;
                    break;
                case 8:
                case 16:
                case 19:
                case 20:
                    p = p2 + 2;
                    break;
                case 15:
                    p = p2 + 3;
                    break;
            }
            i++;
        }
        int thisClass = u2(code, p + 2);
        int nameIndex = className[thisClass];
        java.lang.String binary = utf[nameIndex];
        if (binary.indexOf(47) >= 0 || !binary.matches("[A-Za-z][A-Za-z0-9]{0,40}")) {
            throw new java.lang.IllegalArgumentException("plain name only");
        }
        return binary;
    }

    private static int u2(byte[] code, int p) {
        return ((code[p] & 255) << 8) | (code[p + 1] & 255);
    }

    /* loaded from: Carrier$Loader.class */
    static final class Loader extends java.lang.ClassLoader {
        Loader() {
            super(ctf.blueshark.book.Carrier.class.getClassLoader());
        }

        java.lang.Class<?> define(java.lang.String name, byte[] code) {
            return defineClass(name, code, 0, code.length);
        }
    }
}
