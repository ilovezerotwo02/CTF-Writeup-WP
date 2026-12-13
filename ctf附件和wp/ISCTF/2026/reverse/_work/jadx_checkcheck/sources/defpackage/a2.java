package defpackage;

import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class a2 extends u9 {
    public final s1 g;

    public a2(s1 s1Var) {
        this.g = s1Var;
    }

    @Override // defpackage.n8
    public final /* bridge */ /* synthetic */ Object h(Object obj) {
        o((Throwable) obj);
        return gh.a;
    }

    @Override // defpackage.w9
    public final void o(Throwable th) {
        CancellationException u = n().u();
        s1 s1Var = this.g;
        if (s1Var.s()) {
            h3 h3Var = s1Var.f;
            h3Var.getClass();
            s4 s4Var = (s4) h3Var;
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = s4.j;
            loop0: while (true) {
                Object obj = atomicReferenceFieldUpdater.get(s4Var);
                b8 b8Var = dh.c;
                if (!p9.a(obj, b8Var)) {
                    if (!(obj instanceof Throwable)) {
                        while (!atomicReferenceFieldUpdater.compareAndSet(s4Var, obj, null)) {
                            if (atomicReferenceFieldUpdater.get(s4Var) != obj) {
                                break;
                            }
                        }
                        break loop0;
                    }
                    return;
                }
                while (!atomicReferenceFieldUpdater.compareAndSet(s4Var, b8Var, u)) {
                    if (atomicReferenceFieldUpdater.get(s4Var) != b8Var) {
                        break;
                    }
                }
                return;
            }
        }
        s1Var.m(u);
        if (s1Var.s()) {
            return;
        }
        s1Var.n();
    }
}
