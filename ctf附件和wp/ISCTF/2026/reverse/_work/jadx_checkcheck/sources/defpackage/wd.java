package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class wd {
    public static final xd a;

    static {
        xd xdVar = null;
        try {
            xdVar = (xd) Class.forName("kotlin.reflect.jvm.internal.ReflectionFactoryImpl").newInstance();
        } catch (ClassCastException | ClassNotFoundException | IllegalAccessException | InstantiationException unused) {
        }
        if (xdVar == null) {
            xdVar = new xd();
        }
        a = xdVar;
    }

    public static f2 a(Class cls) {
        a.getClass();
        return new f2(cls);
    }
}
