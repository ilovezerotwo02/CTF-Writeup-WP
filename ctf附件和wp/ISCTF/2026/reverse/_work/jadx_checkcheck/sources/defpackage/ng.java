package defpackage;

import java.util.concurrent.TimeUnit;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class ng {
    public static final String a;
    public static final long b;
    public static final int c;
    public static final int d;
    public static final long e;
    public static final n0 f;
    public static final ja g;
    public static final ja h;

    static {
        String str;
        int i = kg.a;
        try {
            str = System.getProperty("kotlinx.coroutines.scheduler.default.name");
        } catch (SecurityException unused) {
            str = null;
        }
        if (str == null) {
            str = "DefaultDispatcher";
        }
        a = str;
        b = p9.w("kotlinx.coroutines.scheduler.resolution.ns", 100000L, 1L, Long.MAX_VALUE);
        int i2 = kg.a;
        if (i2 < 2) {
            i2 = 2;
        }
        c = p9.x("kotlinx.coroutines.scheduler.core.pool.size", i2, 8);
        d = p9.x("kotlinx.coroutines.scheduler.max.pool.size", 2097150, 4);
        e = TimeUnit.SECONDS.toNanos(p9.w("kotlinx.coroutines.scheduler.keep.alive.sec", 60L, 1L, Long.MAX_VALUE));
        f = n0.k;
        g = new ja(0);
        h = new ja(1);
    }
}
