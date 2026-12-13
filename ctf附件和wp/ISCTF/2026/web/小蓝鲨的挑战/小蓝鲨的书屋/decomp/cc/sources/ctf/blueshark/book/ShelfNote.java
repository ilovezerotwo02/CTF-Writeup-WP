package ctf.blueshark.book;

/* loaded from: ShelfNote.class */
public final class ShelfNote implements java.io.Serializable {
    private static final long serialVersionUID = 1;
    private static final java.lang.ThreadLocal<java.lang.Boolean> SPOKEN = java.lang.ThreadLocal.withInitial(() -> {
        return java.lang.Boolean.FALSE;
    });
    public static final java.lang.String INSCRIPTION = "FactoryTransformer#InstantiateFactory";
    private byte[] spoken = INSCRIPTION.getBytes(java.nio.charset.StandardCharsets.UTF_8);

    public ShelfNote() {
        SPOKEN.set(java.lang.Boolean.TRUE);
    }

    public static boolean spoken() {
        boolean hit = java.lang.Boolean.TRUE.equals(SPOKEN.get());
        SPOKEN.remove();
        return hit;
    }

    private void readObject(java.io.ObjectInputStream in) throws java.io.IOException, java.lang.ClassNotFoundException {
        in.defaultReadObject();
    }

    public java.lang.String deliver() {
        return ctf.blueshark.web.Shell.submit("cc", this.spoken);
    }
}
