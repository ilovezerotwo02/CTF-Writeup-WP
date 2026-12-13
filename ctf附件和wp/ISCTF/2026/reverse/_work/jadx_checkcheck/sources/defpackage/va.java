package defpackage;

/* JADX WARN: Failed to restore enum class, 'enum' modifier and super class removed */
/* JADX WARN: Unknown enum class pattern. Please report as an issue! */
/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class va {
    private static final /* synthetic */ va[] $VALUES;
    public static final ta Companion;
    public static final va ON_ANY;
    public static final va ON_CREATE;
    public static final va ON_DESTROY;
    public static final va ON_PAUSE;
    public static final va ON_RESUME;
    public static final va ON_START;
    public static final va ON_STOP;

    static {
        va vaVar = new va("ON_CREATE", 0);
        ON_CREATE = vaVar;
        va vaVar2 = new va("ON_START", 1);
        ON_START = vaVar2;
        va vaVar3 = new va("ON_RESUME", 2);
        ON_RESUME = vaVar3;
        va vaVar4 = new va("ON_PAUSE", 3);
        ON_PAUSE = vaVar4;
        va vaVar5 = new va("ON_STOP", 4);
        ON_STOP = vaVar5;
        va vaVar6 = new va("ON_DESTROY", 5);
        ON_DESTROY = vaVar6;
        va vaVar7 = new va("ON_ANY", 6);
        ON_ANY = vaVar7;
        $VALUES = new va[]{vaVar, vaVar2, vaVar3, vaVar4, vaVar5, vaVar6, vaVar7};
        Companion = new ta();
    }

    public static va valueOf(String str) {
        return (va) Enum.valueOf(va.class, str);
    }

    public static va[] values() {
        return (va[]) $VALUES.clone();
    }
}
