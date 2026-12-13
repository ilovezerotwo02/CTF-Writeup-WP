package defpackage;

import java.util.concurrent.Executor;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class j4 extends j5 implements Executor {
    public static final j4 e = new j4();
    public static final q3 f;

    static {
        q3 q3Var = hh.e;
        int i = kg.a;
        if (64 >= i) {
            i = 64;
        }
        int x = p9.x("kotlinx.coroutines.io.parallelism", i, 12);
        q3Var.getClass();
        if (x < 1) {
            throw new IllegalArgumentException(("Expected positive parallelism level, but got " + x).toString());
        }
        if (x < ng.d) {
            if (x < 1) {
                throw new IllegalArgumentException(("Expected positive parallelism level, but got " + x).toString());
            }
            q3Var = new eb(q3Var, x);
        }
        f = q3Var;
    }

    @Override // defpackage.q3
    public final void b(m3 m3Var, Runnable runnable) {
        f.b(m3Var, runnable);
    }

    @Override // java.io.Closeable, java.lang.AutoCloseable
    public final void close() {
        throw new IllegalStateException("Cannot be invoked on Dispatchers.IO");
    }

    @Override // java.util.concurrent.Executor
    public final void execute(Runnable runnable) {
        b(b5.c, runnable);
    }

    @Override // defpackage.q3
    public final String toString() {
        return "Dispatchers.IO";
    }
}
