package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class n3 extends sa implements r8 {
    public static final n3 e;
    public static final n3 f;
    public static final n3 g;
    public static final n3 h;
    public static final n3 i;
    public final /* synthetic */ int d;

    static {
        int i2 = 2;
        e = new n3(i2, 0);
        f = new n3(i2, 1);
        g = new n3(i2, 2);
        h = new n3(i2, 3);
        i = new n3(i2, 4);
    }

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public /* synthetic */ n3(int i2, int i3) {
        super(i2);
        this.d = i3;
    }

    @Override // defpackage.r8
    public final Object g(Object obj, Object obj2) {
        switch (this.d) {
            case 0:
                return ((m3) obj).j((k3) obj2);
            case 1:
                Boolean bool = (Boolean) obj;
                bool.getClass();
                return bool;
            case 2:
                return obj;
            case 3:
                if (obj == null) {
                    return null;
                }
                o.a();
                return null;
            case 4:
                return (ah) obj;
            default:
                return ((m3) obj).j((k3) obj2);
        }
    }
}
