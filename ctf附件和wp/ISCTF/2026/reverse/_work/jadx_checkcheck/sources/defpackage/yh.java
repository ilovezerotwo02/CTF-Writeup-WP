package defpackage;

import android.content.Context;
import java.math.BigInteger;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class yh {
    public static final /* synthetic */ yh a = new yh();
    public static final jg b;
    public static final n0 c;

    static {
        wd.a(zh.class).b();
        b = new jg(xh.d);
        c = n0.g;
    }

    public static nf a(Context context) {
        context.getClass();
        vh vhVar = (vh) b.a();
        if (vhVar == null) {
            gf gfVar = gf.c;
            if (gf.c == null) {
                ReentrantLock reentrantLock = gf.d;
                reentrantLock.lock();
                try {
                    if (gf.c == null) {
                        ef efVar = null;
                        try {
                            jh b2 = cf.b();
                            if (b2 != null) {
                                jh jhVar = jh.h;
                                jhVar.getClass();
                                Object a2 = b2.g.a();
                                a2.getClass();
                                Object a3 = jhVar.g.a();
                                a3.getClass();
                                if (((BigInteger) a2).compareTo((BigInteger) a3) >= 0) {
                                    ef efVar2 = new ef(context);
                                    if (efVar2.e()) {
                                        efVar = efVar2;
                                    }
                                }
                            }
                        } catch (Throwable unused) {
                        }
                        gf.c = new gf(efVar);
                    }
                } finally {
                    reentrantLock.unlock();
                }
            }
            vhVar = gf.c;
            vhVar.getClass();
        }
        int i = vi.b;
        nf nfVar = new nf(vhVar);
        c.getClass();
        return nfVar;
    }
}
