package defpackage;

/* JADX WARN: Failed to restore enum class, 'enum' modifier and super class removed */
/* JADX WARN: Unknown enum class pattern. Please report as an issue! */
/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class wa {
    public static final wa c;
    public static final wa d;
    public static final wa e;
    public static final wa f;
    public static final wa g;
    public static final /* synthetic */ wa[] h;

    static {
        wa waVar = new wa("DESTROYED", 0);
        c = waVar;
        wa waVar2 = new wa("INITIALIZED", 1);
        d = waVar2;
        wa waVar3 = new wa("CREATED", 2);
        e = waVar3;
        wa waVar4 = new wa("STARTED", 3);
        f = waVar4;
        wa waVar5 = new wa("RESUMED", 4);
        g = waVar5;
        h = new wa[]{waVar, waVar2, waVar3, waVar4, waVar5};
    }

    public static wa valueOf(String str) {
        return (wa) Enum.valueOf(wa.class, str);
    }

    public static wa[] values() {
        return (wa[]) h.clone();
    }
}
