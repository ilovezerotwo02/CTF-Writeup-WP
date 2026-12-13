package defpackage;

/* JADX WARN: Failed to restore enum class, 'enum' modifier and super class removed */
/* JADX WARN: Unknown enum class pattern. Please report as an issue! */
/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class v3 {
    public static final v3 c;
    public static final /* synthetic */ v3[] d;

    static {
        v3 v3Var = new v3("COROUTINE_SUSPENDED", 0);
        c = v3Var;
        d = new v3[]{v3Var, new v3("UNDECIDED", 1), new v3("RESUMED", 2)};
    }

    public static v3 valueOf(String str) {
        return (v3) Enum.valueOf(v3.class, str);
    }

    public static v3[] values() {
        return (v3[]) d.clone();
    }
}
