package ctf.blueshark.book;

/* loaded from: ModuleGate.class */
public final class ModuleGate {
    public static final java.lang.String INSCRIPTION = "IMPL_LOOKUP#staticFieldOffset";
    public static final java.lang.String TARGET = "jdk.internal.access.SharedSecrets";
    public static final java.lang.String METHOD = "getJavaLangAccess";

    private ModuleGate() {
    }

    public static java.lang.String examine(byte[] raw) throws java.lang.Exception {
        if (raw == null || raw.length < 4 || raw.length > 20000) {
            return "need a payload";
        }
        try {
            java.io.ObjectInputStream in = new java.io.ObjectInputStream(new java.io.ByteArrayInputStream(raw));
            try {
                if (!(in.readObject() instanceof ctf.blueshark.book.Carrier)) {
                    in.close();
                    return "not a Carrier";
                }
                in.close();
                try {
                    java.lang.Class<?> secrets = java.lang.Class.forName(TARGET);
                    java.lang.reflect.Method method = secrets.getMethod(METHOD, new java.lang.Class[0]);
                    method.setAccessible(true);
                    java.lang.Object access = method.invoke(null, new java.lang.Object[0]);
                    if (access == null) {
                        return "still closed";
                    }
                    return ctf.blueshark.web.Shell.submit("reflect", INSCRIPTION.getBytes(java.nio.charset.StandardCharsets.UTF_8));
                } catch (java.lang.Throwable th) {
                    return "still closed";
                }
            } finally {
            }
        } catch (java.lang.ClassNotFoundException e) {
            return "that class is not here";
        } catch (java.lang.IllegalArgumentException bad) {
            return bad.getMessage();
        }
    }
}
