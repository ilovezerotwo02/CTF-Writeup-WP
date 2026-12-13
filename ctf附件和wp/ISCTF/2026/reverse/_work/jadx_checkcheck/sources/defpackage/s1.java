package defpackage;

import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class s1 extends t4 implements w3, th, h3 {
    public static final AtomicIntegerFieldUpdater h = AtomicIntegerFieldUpdater.newUpdater(s1.class, "_decisionAndIndex");
    public static final AtomicReferenceFieldUpdater i = AtomicReferenceFieldUpdater.newUpdater(s1.class, Object.class, "_state");
    public static final AtomicReferenceFieldUpdater j = AtomicReferenceFieldUpdater.newUpdater(s1.class, Object.class, "_parentHandle");
    private volatile int _decisionAndIndex;
    private volatile Object _parentHandle;
    private volatile Object _state;
    public final h3 f;
    public final m3 g;

    public s1(h3 h3Var, int i2) {
        super(i2);
        this.f = h3Var;
        this.g = h3Var.d();
        this._decisionAndIndex = 536870911;
        this._state = k0.a;
    }

    public static void t(z1 z1Var, Object obj) {
        throw new IllegalStateException(("It's prohibited to register multiple handlers, tried to register " + z1Var + ", already has " + obj).toString());
    }

    @Override // defpackage.th
    public final void a(z1 z1Var, int i2) {
        AtomicIntegerFieldUpdater atomicIntegerFieldUpdater;
        int i3;
        do {
            atomicIntegerFieldUpdater = h;
            i3 = atomicIntegerFieldUpdater.get(this);
            if ((i3 & 536870911) != 536870911) {
                o.b("invokeOnCancellation should be called at most once");
                return;
            }
        } while (!atomicIntegerFieldUpdater.compareAndSet(this, i3, ((i3 >> 29) << 29) + i2));
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = i;
            Object obj = atomicReferenceFieldUpdater.get(this);
            if (obj instanceof k0) {
                while (!atomicReferenceFieldUpdater.compareAndSet(this, obj, z1Var)) {
                    if (atomicReferenceFieldUpdater.get(this) != obj) {
                        break;
                    }
                }
                return;
            } else {
                if (obj instanceof ne) {
                    t(z1Var, obj);
                    throw null;
                }
                if (obj instanceof t2) {
                    if (!t2.b.compareAndSet((t2) obj, 0, 1)) {
                        t(z1Var, obj);
                        throw null;
                    }
                    if (obj instanceof t1) {
                        l(z1Var, ((t2) obj).a);
                        return;
                    }
                    return;
                }
                return;
            }
        }
    }

    @Override // defpackage.w3
    public final w3 b() {
        h3 h3Var = this.f;
        if (h3Var instanceof w3) {
            return (w3) h3Var;
        }
        return null;
    }

    @Override // defpackage.t4
    public final void c(Object obj, CancellationException cancellationException) {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = i;
            Object obj2 = atomicReferenceFieldUpdater.get(this);
            if (obj2 instanceof dc) {
                o.b("Not completed");
                return;
            }
            if (obj2 instanceof t2) {
                return;
            }
            if (!(obj2 instanceof r2)) {
                r2 r2Var = new r2(obj2, (n8) null, cancellationException, 14);
                while (!atomicReferenceFieldUpdater.compareAndSet(this, obj2, r2Var)) {
                    if (atomicReferenceFieldUpdater.get(this) != obj2) {
                        break;
                    }
                }
                return;
            }
            r2 r2Var2 = (r2) obj2;
            if (r2Var2.d != null) {
                o.b("Must be called at most once");
                return;
            }
            r2 r2Var3 = new r2(r2Var2.a, r2Var2.b, r2Var2.c, (15 & 16) != 0 ? r2Var2.d : cancellationException);
            while (!atomicReferenceFieldUpdater.compareAndSet(this, obj2, r2Var3)) {
                if (atomicReferenceFieldUpdater.get(this) != obj2) {
                    break;
                }
            }
            n8 n8Var = r2Var2.b;
            if (n8Var != null) {
                k(n8Var, cancellationException);
                return;
            }
            return;
        }
    }

    @Override // defpackage.h3
    public final m3 d() {
        return this.g;
    }

    @Override // defpackage.t4
    public final h3 e() {
        return this.f;
    }

    @Override // defpackage.h3
    public final void f(Object obj) {
        Throwable a = he.a(obj);
        if (a != null) {
            obj = new t2(a, false);
        }
        v(obj, this.e, null);
    }

    @Override // defpackage.t4
    public final Throwable g(Object obj) {
        Throwable g = super.g(obj);
        if (g != null) {
            return g;
        }
        return null;
    }

    @Override // defpackage.t4
    public final Object h(Object obj) {
        return obj instanceof r2 ? ((r2) obj).a : obj;
    }

    @Override // defpackage.t4
    public final Object j() {
        return i.get(this);
    }

    public final void k(n8 n8Var, Throwable th) {
        try {
            n8Var.h(th);
        } catch (Throwable th2) {
            zi.h(this.g, new v2("Exception in resume onCancellation handler for " + this, th2));
        }
    }

    public final void l(ne neVar, Throwable th) {
        m3 m3Var = this.g;
        int i2 = h.get(this) & 536870911;
        if (i2 == 536870911) {
            o.b("The index for Segment.onCancellation(..) is broken");
            return;
        }
        try {
            neVar.g(i2, m3Var);
        } catch (Throwable th2) {
            zi.h(m3Var, new v2("Exception in invokeOnCancellation handler for " + this, th2));
        }
    }

    public final void m(Throwable th) {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = i;
            Object obj = atomicReferenceFieldUpdater.get(this);
            if (obj instanceof dc) {
                t1 t1Var = new t1(this, th, obj instanceof ne);
                while (!atomicReferenceFieldUpdater.compareAndSet(this, obj, t1Var)) {
                    if (atomicReferenceFieldUpdater.get(this) != obj) {
                        break;
                    }
                }
                if (((dc) obj) instanceof ne) {
                    l((ne) obj, th);
                }
                if (!s()) {
                    n();
                }
                o(this.e);
                return;
            }
            return;
        }
    }

    public final void n() {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = j;
        x4 x4Var = (x4) atomicReferenceFieldUpdater.get(this);
        if (x4Var == null) {
            return;
        }
        x4Var.b();
        atomicReferenceFieldUpdater.set(this, cc.c);
    }

    public final void o(int i2) {
        AtomicIntegerFieldUpdater atomicIntegerFieldUpdater;
        int i3;
        do {
            atomicIntegerFieldUpdater = h;
            i3 = atomicIntegerFieldUpdater.get(this);
            int i4 = i3 >> 29;
            if (i4 != 0) {
                if (i4 != 1) {
                    o.b("Already resumed");
                    return;
                }
                boolean z = i2 == 4;
                h3 h3Var = this.f;
                if (!z && (h3Var instanceof s4)) {
                    boolean z2 = i2 == 1 || i2 == 2;
                    int i5 = this.e;
                    if (z2 == (i5 == 1 || i5 == 2)) {
                        s4 s4Var = (s4) h3Var;
                        q3 q3Var = s4Var.f;
                        m3 m3Var = s4Var.g.d;
                        m3Var.getClass();
                        if (q3Var.c()) {
                            q3Var.b(m3Var, this);
                            return;
                        }
                        h5 a = yg.a();
                        if (a.e >= 4294967296L) {
                            t0 t0Var = a.g;
                            if (t0Var == null) {
                                t0Var = new t0();
                                a.g = t0Var;
                            }
                            t0Var.addLast(this);
                            return;
                        }
                        a.g(true);
                        try {
                            g4.k(this, h3Var, true);
                            do {
                            } while (a.m());
                        } finally {
                            try {
                                return;
                            } finally {
                            }
                        }
                        return;
                    }
                }
                g4.k(this, h3Var, z);
                return;
            }
        } while (!atomicIntegerFieldUpdater.compareAndSet(this, i3, 1073741824 + (536870911 & i3)));
    }

    public final Object p() {
        AtomicIntegerFieldUpdater atomicIntegerFieldUpdater;
        int i2;
        aa aaVar;
        boolean s = s();
        do {
            atomicIntegerFieldUpdater = h;
            i2 = atomicIntegerFieldUpdater.get(this);
            int i3 = i2 >> 29;
            if (i3 != 0) {
                if (i3 != 2) {
                    o.b("Already suspended");
                    return null;
                }
                if (s) {
                    u();
                }
                Object obj = i.get(this);
                if (obj instanceof t2) {
                    throw ((t2) obj).a;
                }
                int i4 = this.e;
                if ((i4 != 1 && i4 != 2) || (aaVar = (aa) this.g.a(n0.j)) == null || aaVar.B()) {
                    return h(obj);
                }
                CancellationException u = aaVar.u();
                c(obj, u);
                throw u;
            }
        } while (!atomicIntegerFieldUpdater.compareAndSet(this, i2, 536870912 + (536870911 & i2)));
        if (((x4) j.get(this)) == null) {
            r();
        }
        if (s) {
            u();
        }
        return v3.c;
    }

    public final void q() {
        x4 r = r();
        if (r == null || (i.get(this) instanceof dc)) {
            return;
        }
        r.b();
        j.set(this, cc.c);
    }

    public final x4 r() {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater;
        aa aaVar = (aa) this.g.a(n0.j);
        if (aaVar == null) {
            return null;
        }
        x4 h2 = dh.h(aaVar, new a2(this), 2);
        do {
            atomicReferenceFieldUpdater = j;
            if (atomicReferenceFieldUpdater.compareAndSet(this, null, h2)) {
                break;
            }
        } while (atomicReferenceFieldUpdater.get(this) == null);
        return h2;
    }

    public final boolean s() {
        if (this.e != 2) {
            return false;
        }
        h3 h3Var = this.f;
        h3Var.getClass();
        return s4.j.get((s4) h3Var) != null;
    }

    public final String toString() {
        StringBuilder sb = new StringBuilder("CancellableContinuation(");
        sb.append(g4.m(this.f));
        sb.append("){");
        Object obj = i.get(this);
        sb.append(obj instanceof dc ? "Active" : obj instanceof t1 ? "Cancelled" : "Completed");
        sb.append("}@");
        sb.append(g4.d(this));
        return sb.toString();
    }

    public final void u() {
        h3 h3Var = this.f;
        Throwable th = null;
        s4 s4Var = h3Var instanceof s4 ? (s4) h3Var : null;
        if (s4Var != null) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = s4.j;
            loop0: while (true) {
                Object obj = atomicReferenceFieldUpdater.get(s4Var);
                b8 b8Var = dh.c;
                if (obj == b8Var) {
                    while (!atomicReferenceFieldUpdater.compareAndSet(s4Var, b8Var, this)) {
                        if (atomicReferenceFieldUpdater.get(s4Var) != b8Var) {
                            break;
                        }
                    }
                    break loop0;
                } else {
                    if (!(obj instanceof Throwable)) {
                        o.i("Inconsistent state ", obj);
                        return;
                    }
                    while (!atomicReferenceFieldUpdater.compareAndSet(s4Var, obj, null)) {
                        if (atomicReferenceFieldUpdater.get(s4Var) != obj) {
                            throw new IllegalArgumentException("Failed requirement.");
                        }
                    }
                    th = (Throwable) obj;
                }
            }
            if (th == null) {
                return;
            }
            n();
            m(th);
        }
    }

    public final void v(Object obj, int i2, n8 n8Var) {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = i;
            Object obj2 = atomicReferenceFieldUpdater.get(this);
            if (obj2 instanceof dc) {
                Object r2Var = (!(obj instanceof t2) && (i2 == 1 || i2 == 2) && n8Var != null) ? new r2(obj, n8Var, (CancellationException) null, 16) : obj;
                while (!atomicReferenceFieldUpdater.compareAndSet(this, obj2, r2Var)) {
                    if (atomicReferenceFieldUpdater.get(this) != obj2) {
                        break;
                    }
                }
                if (!s()) {
                    n();
                }
                o(i2);
                return;
            }
            if (obj2 instanceof t1) {
                t1 t1Var = (t1) obj2;
                if (t1.c.compareAndSet(t1Var, 0, 1)) {
                    if (n8Var != null) {
                        k(n8Var, t1Var.a);
                        return;
                    }
                    return;
                }
            }
            o.i("Already resumed, but proposed with update ", obj);
            return;
        }
    }
}
