package defpackage;

import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class id extends b implements v1, oe {
    public final k1 f;

    public id(m3 m3Var, k1 k1Var) {
        super(m3Var, true);
        this.f = k1Var;
    }

    @Override // defpackage.b
    public final void K(Throwable th, boolean z) {
        if (this.f.e(th, false) || z) {
            return;
        }
        zi.h(this.e, th);
    }

    @Override // defpackage.b
    public final void L(Object obj) {
        this.f.e(null, false);
    }

    public final void N(hd hdVar) {
        k1 k1Var = this.f;
        k1Var.getClass();
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = k1.l;
        while (!atomicReferenceFieldUpdater.compareAndSet(k1Var, null, hdVar)) {
            if (atomicReferenceFieldUpdater.get(k1Var) != null) {
                while (true) {
                    Object obj = atomicReferenceFieldUpdater.get(k1Var);
                    b8 b8Var = m1.q;
                    if (obj != b8Var) {
                        if (obj == m1.r) {
                            o.b("Another handler was already registered and successfully invoked");
                            return;
                        } else {
                            o.i("Another handler is already registered: ", obj);
                            return;
                        }
                    }
                    b8 b8Var2 = m1.r;
                    while (!atomicReferenceFieldUpdater.compareAndSet(k1Var, b8Var, b8Var2)) {
                        if (atomicReferenceFieldUpdater.get(k1Var) != b8Var) {
                            break;
                        }
                    }
                    hdVar.h(k1Var.k());
                    return;
                }
            }
        }
    }

    @Override // defpackage.oe
    public final Object c(Object obj) {
        return this.f.c(obj);
    }

    @Override // defpackage.aa, defpackage.v1
    public final void g(CancellationException cancellationException) {
        Object x = x();
        if (x instanceof t2) {
            return;
        }
        if ((x instanceof y9) && ((y9) x).c()) {
            return;
        }
        if (cancellationException == null) {
            cancellationException = new t9(q(), null, this);
        }
        o(cancellationException);
    }

    @Override // defpackage.aa
    public final void o(CancellationException cancellationException) {
        this.f.e(cancellationException, true);
        n(cancellationException);
    }
}
