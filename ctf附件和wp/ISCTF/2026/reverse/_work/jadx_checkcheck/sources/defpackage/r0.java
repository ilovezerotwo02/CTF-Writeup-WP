package defpackage;

import java.util.concurrent.Executors;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r0 extends dh {
    public static volatile r0 n;
    public final Object m;

    public r0(int i) {
        switch (i) {
            case 1:
                this.m = new Object();
                Executors.newFixedThreadPool(4, new l4());
                break;
            default:
                this.m = new r0(1);
                break;
        }
    }

    public static r0 n() {
        if (n != null) {
            return n;
        }
        synchronized (r0.class) {
            try {
                if (n == null) {
                    n = new r0(0);
                }
            } catch (Throwable th) {
                throw th;
            }
        }
        return n;
    }
}
