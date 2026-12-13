package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class x2 {
    public static final AtomicReferenceFieldUpdater a = AtomicReferenceFieldUpdater.newUpdater(x2.class, Object.class, "_next");
    public static final AtomicReferenceFieldUpdater b = AtomicReferenceFieldUpdater.newUpdater(x2.class, Object.class, "_prev");
    private volatile Object _next;
    private volatile Object _prev;

    public x2(z1 z1Var) {
        this._prev = z1Var;
    }

    public final void a() {
        b.lazySet(this, null);
    }

    public final x2 b() {
        Object obj = a.get(this);
        if (obj == g4.d) {
            return null;
        }
        return (x2) obj;
    }

    public abstract boolean c();

    public final void d() {
        x2 b2;
        if (b() == null) {
            return;
        }
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = b;
            x2 x2Var = (x2) atomicReferenceFieldUpdater.get(this);
            while (x2Var != null && x2Var.c()) {
                x2Var = (x2) atomicReferenceFieldUpdater.get(x2Var);
            }
            x2 b3 = b();
            b3.getClass();
            while (b3.c() && (b2 = b3.b()) != null) {
                b3 = b2;
            }
            while (true) {
                Object obj = atomicReferenceFieldUpdater.get(b3);
                x2 x2Var2 = ((x2) obj) == null ? null : x2Var;
                while (!atomicReferenceFieldUpdater.compareAndSet(b3, obj, x2Var2)) {
                    if (atomicReferenceFieldUpdater.get(b3) != obj) {
                        break;
                    }
                }
            }
            if (x2Var != null) {
                a.set(x2Var, b3);
            }
            if (!b3.c() || b3.b() == null) {
                if (x2Var == null || !x2Var.c()) {
                    return;
                }
            }
        }
    }
}
