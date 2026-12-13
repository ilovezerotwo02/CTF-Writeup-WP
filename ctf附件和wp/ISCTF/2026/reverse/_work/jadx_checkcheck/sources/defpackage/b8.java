package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class b8 {
    public static final b8 c;
    public static final b8 d;
    public static final b8 e;
    public static final b8 f;
    public static final b8 g;
    public static final b8 h;
    public final /* synthetic */ int a;
    public final String b;

    static {
        int i = 0;
        c = new b8("NONE", i);
        d = new b8("FULL", i);
        int i2 = 1;
        e = new b8("FLAT", i2);
        f = new b8("HALF_OPENED", i2);
        int i3 = 2;
        g = new b8("FOLD", i3);
        h = new b8("HINGE", i3);
    }

    public /* synthetic */ b8(String str, int i) {
        this.a = i;
        this.b = str;
    }

    public final String toString() {
        int i = this.a;
        String str = this.b;
        switch (i) {
            case 0:
            case 1:
            case 2:
                return str;
            default:
                return "<" + str + '>';
        }
    }
}
