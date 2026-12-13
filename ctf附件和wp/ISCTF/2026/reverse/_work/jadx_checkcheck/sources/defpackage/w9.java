package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class w9 extends kb implements x4, k9, n8 {
    public aa f;

    @Override // defpackage.x4
    public final void b() {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater;
        aa n = n();
        while (true) {
            Object x = n.x();
            if (x instanceof w9) {
                if (x != this) {
                    return;
                }
                AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = aa.c;
                z4 z4Var = g4.k;
                while (!atomicReferenceFieldUpdater2.compareAndSet(n, x, z4Var)) {
                    if (atomicReferenceFieldUpdater2.get(n) != x) {
                        break;
                    }
                }
                return;
            }
            if (!(x instanceof k9) || ((k9) x).e() == null) {
                return;
            }
            while (true) {
                Object k = k();
                if (k instanceof yd) {
                    return;
                }
                if (k == this) {
                    return;
                }
                k.getClass();
                kb kbVar = (kb) k;
                AtomicReferenceFieldUpdater atomicReferenceFieldUpdater3 = kb.e;
                yd ydVar = (yd) atomicReferenceFieldUpdater3.get(kbVar);
                if (ydVar == null) {
                    ydVar = new yd(kbVar);
                    atomicReferenceFieldUpdater3.lazySet(kbVar, ydVar);
                }
                do {
                    atomicReferenceFieldUpdater = kb.c;
                    if (atomicReferenceFieldUpdater.compareAndSet(this, k, ydVar)) {
                        kbVar.i();
                        return;
                    }
                } while (atomicReferenceFieldUpdater.get(this) == k);
            }
        }
    }

    @Override // defpackage.k9
    public final bc e() {
        return null;
    }

    @Override // defpackage.k9
    public final boolean f() {
        return true;
    }

    public final aa n() {
        aa aaVar = this.f;
        if (aaVar != null) {
            return aaVar;
        }
        v2 v2Var = new v2("lateinit property job has not been initialized");
        p9.v(v2Var, p9.class.getName());
        throw v2Var;
    }

    public abstract void o(Throwable th);

    @Override // defpackage.kb
    public final String toString() {
        return getClass().getSimpleName() + '@' + g4.d(this) + "[job@" + g4.d(n()) + ']';
    }
}
