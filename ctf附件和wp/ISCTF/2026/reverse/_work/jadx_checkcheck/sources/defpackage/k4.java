package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class k4 extends j5 {
    public static final k4 f;
    public t3 e;

    static {
        int i = ng.c;
        int i2 = ng.d;
        long j = ng.e;
        String str = ng.a;
        k4 k4Var = new k4();
        k4Var.e = new t3(i, i2, j, str);
        f = k4Var;
    }

    @Override // defpackage.q3
    public final void b(m3 m3Var, Runnable runnable) {
        this.e.b(runnable, ng.g);
    }

    @Override // java.io.Closeable, java.lang.AutoCloseable
    public final void close() {
        throw new UnsupportedOperationException("Dispatchers.Default cannot be closed");
    }

    @Override // defpackage.q3
    public final String toString() {
        return "Dispatchers.Default";
    }
}
