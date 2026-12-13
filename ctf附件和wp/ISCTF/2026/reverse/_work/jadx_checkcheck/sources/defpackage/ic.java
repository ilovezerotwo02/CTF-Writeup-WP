package defpackage;

/* JADX WARN: Failed to restore enum class, 'enum' modifier and super class removed */
/* JADX WARN: Unknown enum class pattern. Please report as an issue! */
/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ic {
    public static final ic c;
    public static final /* synthetic */ ic[] d;

    static {
        ic icVar = new ic("PLAIN_TEXT", 0);
        c = icVar;
        d = new ic[]{icVar};
    }

    public static ic a(String str) {
        for (ic icVar : values()) {
            icVar.getClass();
            if ("text/plain".equals(str)) {
                return icVar;
            }
        }
        o.j("No such ClipboardContentFormat: ", str);
        return null;
    }

    public static ic valueOf(String str) {
        return (ic) Enum.valueOf(ic.class, str);
    }

    public static ic[] values() {
        return (ic[]) d.clone();
    }
}
