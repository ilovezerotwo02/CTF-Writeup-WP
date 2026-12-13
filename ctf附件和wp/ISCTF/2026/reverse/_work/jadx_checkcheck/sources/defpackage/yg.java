package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class yg {
    public static final ThreadLocal a = new ThreadLocal();

    public static h5 a() {
        ThreadLocal threadLocal = a;
        h5 h5Var = (h5) threadLocal.get();
        if (h5Var != null) {
            return h5Var;
        }
        g1 g1Var = new g1(Thread.currentThread());
        threadLocal.set(g1Var);
        return g1Var;
    }
}
