package defpackage;

import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;
import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class aa implements k3 {
    public static final AtomicReferenceFieldUpdater c = AtomicReferenceFieldUpdater.newUpdater(aa.class, Object.class, "_state");
    public static final AtomicReferenceFieldUpdater d = AtomicReferenceFieldUpdater.newUpdater(aa.class, Object.class, "_parentHandle");
    private volatile Object _parentHandle;
    private volatile Object _state;

    public aa(boolean z) {
        this._state = z ? g4.k : g4.j;
    }

    public static c2 D(kb kbVar) {
        while (kbVar.m()) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = kb.d;
            kb i = kbVar.i();
            if (i == null) {
                Object obj = atomicReferenceFieldUpdater.get(kbVar);
                while (true) {
                    kbVar = (kb) obj;
                    if (!kbVar.m()) {
                        break;
                    }
                    obj = atomicReferenceFieldUpdater.get(kbVar);
                }
            } else {
                kbVar = i;
            }
        }
        while (true) {
            kbVar = kbVar.l();
            if (!kbVar.m()) {
                if (kbVar instanceof c2) {
                    return (c2) kbVar;
                }
                if (kbVar instanceof bc) {
                    return null;
                }
            }
        }
    }

    public static String I(Object obj) {
        if (!(obj instanceof y9)) {
            return obj instanceof k9 ? ((k9) obj).f() ? "Active" : "New" : obj instanceof t2 ? "Cancelled" : "Completed";
        }
        y9 y9Var = (y9) obj;
        return y9Var.c() ? "Cancelling" : y9Var.d() ? "Completing" : "Active";
    }

    public final void A(aa aaVar) {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = d;
        cc ccVar = cc.c;
        if (aaVar == null) {
            atomicReferenceFieldUpdater.set(this, ccVar);
            return;
        }
        loop0: while (true) {
            Object x = aaVar.x();
            boolean z = x instanceof z4;
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = c;
            if (!z) {
                if (!(x instanceof j9)) {
                    break;
                }
                bc bcVar = ((j9) x).c;
                while (!atomicReferenceFieldUpdater2.compareAndSet(aaVar, x, bcVar)) {
                    if (atomicReferenceFieldUpdater2.get(aaVar) != x) {
                        break;
                    }
                }
                break loop0;
            }
            if (!((z4) x).c) {
                z4 z4Var = g4.k;
                while (!atomicReferenceFieldUpdater2.compareAndSet(aaVar, x, z4Var)) {
                    if (atomicReferenceFieldUpdater2.get(aaVar) != x) {
                        break;
                    }
                }
                break loop0;
            }
            break;
        }
        b2 b2Var = (b2) dh.h(aaVar, new c2(this), 2);
        atomicReferenceFieldUpdater.set(this, b2Var);
        if (x() instanceof k9) {
            return;
        }
        b2Var.b();
        atomicReferenceFieldUpdater.set(this, ccVar);
    }

    public boolean B() {
        Object x = x();
        return (x instanceof k9) && ((k9) x).f();
    }

    public final Object C(Object obj) {
        Object J;
        do {
            J = J(x(), obj);
            if (J == g4.e) {
                String str = "Job " + this + " is already complete or completing, but is being completed with " + obj;
                t2 t2Var = obj instanceof t2 ? (t2) obj : null;
                throw new IllegalStateException(str, t2Var != null ? t2Var.a : null);
            }
        } while (J == g4.g);
        return J;
    }

    public final void E(bc bcVar, Throwable th) {
        Object k = bcVar.k();
        k.getClass();
        v2 v2Var = null;
        for (kb kbVar = (kb) k; !kbVar.equals(bcVar); kbVar = kbVar.l()) {
            if (kbVar instanceof u9) {
                w9 w9Var = (w9) kbVar;
                try {
                    w9Var.o(th);
                } catch (Throwable th2) {
                    if (v2Var != null) {
                        dh.a(v2Var, th2);
                    } else {
                        v2Var = new v2("Exception in completion handler " + w9Var + " for " + this, th2);
                    }
                }
            }
        }
        if (v2Var != null) {
            z(v2Var);
        }
        p(th);
    }

    public final void H(w9 w9Var) {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater;
        bc bcVar = new bc();
        w9Var.getClass();
        kb.d.lazySet(bcVar, w9Var);
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = kb.c;
        atomicReferenceFieldUpdater2.lazySet(bcVar, w9Var);
        loop0: while (true) {
            if (w9Var.k() == w9Var) {
                while (!atomicReferenceFieldUpdater2.compareAndSet(w9Var, w9Var, bcVar)) {
                    if (atomicReferenceFieldUpdater2.get(w9Var) != w9Var) {
                        break;
                    }
                }
                bcVar.j(w9Var);
                break loop0;
            }
            break;
        }
        kb l = w9Var.l();
        do {
            atomicReferenceFieldUpdater = c;
            if (atomicReferenceFieldUpdater.compareAndSet(this, w9Var, l)) {
                return;
            }
        } while (atomicReferenceFieldUpdater.get(this) == w9Var);
    }

    public final Object J(Object obj, Object obj2) {
        if (!(obj instanceof k9)) {
            return g4.e;
        }
        if (((obj instanceof z4) || (obj instanceof w9)) && !(obj instanceof c2) && !(obj2 instanceof t2)) {
            k9 k9Var = (k9) obj;
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = c;
            Object l9Var = obj2 instanceof k9 ? new l9((k9) obj2) : obj2;
            while (!atomicReferenceFieldUpdater.compareAndSet(this, k9Var, l9Var)) {
                if (atomicReferenceFieldUpdater.get(this) != k9Var) {
                    return g4.g;
                }
            }
            F(obj2);
            r(k9Var, obj2);
            return obj2;
        }
        k9 k9Var2 = (k9) obj;
        bc w = w(k9Var2);
        if (w == null) {
            return g4.g;
        }
        c2 c2Var = null;
        y9 y9Var = k9Var2 instanceof y9 ? (y9) k9Var2 : null;
        if (y9Var == null) {
            y9Var = new y9(w, null);
        }
        synchronized (y9Var) {
            if (y9Var.d()) {
                return g4.e;
            }
            y9.d.set(y9Var, 1);
            if (y9Var != k9Var2) {
                AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = c;
                while (!atomicReferenceFieldUpdater2.compareAndSet(this, k9Var2, y9Var)) {
                    if (atomicReferenceFieldUpdater2.get(this) != k9Var2) {
                        return g4.g;
                    }
                }
            }
            boolean c2 = y9Var.c();
            t2 t2Var = obj2 instanceof t2 ? (t2) obj2 : null;
            if (t2Var != null) {
                y9Var.a(t2Var.a);
            }
            Throwable b = y9Var.b();
            if (c2) {
                b = null;
            }
            if (b != null) {
                E(w, b);
            }
            c2 c2Var2 = k9Var2 instanceof c2 ? (c2) k9Var2 : null;
            if (c2Var2 == null) {
                bc e = k9Var2.e();
                if (e != null) {
                    c2Var = D(e);
                }
            } else {
                c2Var = c2Var2;
            }
            if (c2Var != null) {
                while (dh.h(c2Var.g, new x9(this, y9Var, c2Var, obj2), 1) == cc.c) {
                    c2Var = D(c2Var);
                    if (c2Var == null) {
                    }
                }
                return g4.f;
            }
            return t(y9Var, obj2);
        }
    }

    @Override // defpackage.m3
    public final k3 a(l3 l3Var) {
        l3Var.getClass();
        if (p9.a(n0.j, l3Var)) {
            return this;
        }
        return null;
    }

    public void g(CancellationException cancellationException) {
        if (cancellationException == null) {
            cancellationException = new t9(q(), null, this);
        }
        o(cancellationException);
    }

    @Override // defpackage.k3
    public final l3 getKey() {
        return n0.j;
    }

    @Override // defpackage.m3
    public final m3 h(l3 l3Var) {
        l3Var.getClass();
        return p9.a(n0.j, l3Var) ? b5.c : this;
    }

    @Override // defpackage.m3
    public final Object i(Object obj, r8 r8Var) {
        return r8Var.g(obj, this);
    }

    @Override // defpackage.m3
    public final m3 j(m3 m3Var) {
        return g4.i(this, m3Var);
    }

    public final boolean k(k9 k9Var, bc bcVar, w9 w9Var) {
        kb i;
        z9 z9Var = new z9(w9Var, this, k9Var);
        loop0: while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = kb.d;
            i = bcVar.i();
            if (i == null) {
                Object obj = atomicReferenceFieldUpdater.get(bcVar);
                while (true) {
                    i = (kb) obj;
                    if (!i.m()) {
                        break;
                    }
                    obj = atomicReferenceFieldUpdater.get(i);
                }
            }
            kb.d.lazySet(w9Var, i);
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = kb.c;
            atomicReferenceFieldUpdater2.lazySet(w9Var, bcVar);
            z9Var.c = bcVar;
            while (!atomicReferenceFieldUpdater2.compareAndSet(i, bcVar, z9Var)) {
                if (atomicReferenceFieldUpdater2.get(i) != bcVar) {
                    break;
                }
            }
        }
        return z9Var.b(i) == null;
    }

    public void m(Object obj) {
        l(obj);
    }

    /* JADX WARN: Code restructure failed: missing block: B:12:0x0034, code lost:
    
        if (r0 == defpackage.g4.f) goto L72;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final boolean n(java.lang.Object r10) {
        /*
            Method dump skipped, instructions count: 236
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.aa.n(java.lang.Object):boolean");
    }

    public void o(CancellationException cancellationException) {
        n(cancellationException);
    }

    public final boolean p(Throwable th) {
        if (this instanceof me) {
            return true;
        }
        boolean z = th instanceof CancellationException;
        b2 b2Var = (b2) d.get(this);
        return (b2Var == null || b2Var == cc.c) ? z : b2Var.d(th) || z;
    }

    public String q() {
        return "Job was cancelled";
    }

    public final void r(k9 k9Var, Object obj) {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = d;
        b2 b2Var = (b2) atomicReferenceFieldUpdater.get(this);
        if (b2Var != null) {
            b2Var.b();
            atomicReferenceFieldUpdater.set(this, cc.c);
        }
        v2 v2Var = null;
        t2 t2Var = obj instanceof t2 ? (t2) obj : null;
        Throwable th = t2Var != null ? t2Var.a : null;
        if (k9Var instanceof w9) {
            try {
                ((w9) k9Var).o(th);
                return;
            } catch (Throwable th2) {
                z(new v2("Exception in completion handler " + k9Var + " for " + this, th2));
                return;
            }
        }
        bc e = k9Var.e();
        if (e != null) {
            Object k = e.k();
            k.getClass();
            for (kb kbVar = (kb) k; !kbVar.equals(e); kbVar = kbVar.l()) {
                if (kbVar instanceof w9) {
                    w9 w9Var = (w9) kbVar;
                    try {
                        w9Var.o(th);
                    } catch (Throwable th3) {
                        if (v2Var != null) {
                            dh.a(v2Var, th3);
                        } else {
                            v2Var = new v2("Exception in completion handler " + w9Var + " for " + this, th3);
                        }
                    }
                }
            }
            if (v2Var != null) {
                z(v2Var);
            }
        }
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r0v10, types: [java.lang.Throwable] */
    /* JADX WARN: Type inference failed for: r0v6, types: [java.lang.Throwable] */
    public final Throwable s(Object obj) {
        CancellationException cancellationException;
        if (obj instanceof Throwable) {
            return (Throwable) obj;
        }
        aa aaVar = (aa) obj;
        Object x = aaVar.x();
        if (x instanceof y9) {
            cancellationException = ((y9) x).b();
        } else if (x instanceof t2) {
            cancellationException = ((t2) x).a;
        } else {
            if (x instanceof k9) {
                o.i("Cannot be cancelling child in this state: ", x);
                return null;
            }
            cancellationException = null;
        }
        CancellationException cancellationException2 = cancellationException instanceof CancellationException ? cancellationException : null;
        return cancellationException2 == null ? new t9("Parent job is ".concat(I(x)), cancellationException, aaVar) : cancellationException2;
    }

    /* JADX WARN: Multi-variable type inference failed */
    public final Object t(y9 y9Var, Object obj) {
        Throwable th = null;
        t2 t2Var = obj instanceof t2 ? (t2) obj : null;
        Throwable th2 = t2Var != null ? t2Var.a : null;
        synchronized (y9Var) {
            y9Var.c();
            ArrayList g = y9Var.g(th2);
            if (!g.isEmpty()) {
                int size = g.size();
                int i = 0;
                while (true) {
                    if (i >= size) {
                        break;
                    }
                    Object obj2 = g.get(i);
                    i++;
                    if (!(((Throwable) obj2) instanceof CancellationException)) {
                        th = obj2;
                        break;
                    }
                }
                th = th;
                if (th == null) {
                    th = (Throwable) g.get(0);
                }
            } else if (y9Var.c()) {
                th = new t9(q(), null, this);
            }
            if (th != null && g.size() > 1) {
                Set newSetFromMap = Collections.newSetFromMap(new IdentityHashMap(g.size()));
                int size2 = g.size();
                int i2 = 0;
                while (i2 < size2) {
                    Object obj3 = g.get(i2);
                    i2++;
                    Throwable th3 = (Throwable) obj3;
                    if (th3 != th && th3 != th && !(th3 instanceof CancellationException) && newSetFromMap.add(th3)) {
                        dh.a(th, th3);
                    }
                }
            }
        }
        if (th != null && th != th2) {
            obj = new t2(th, false);
        }
        if (th != null && (p(th) || y(th))) {
            obj.getClass();
            t2.b.compareAndSet((t2) obj, 0, 1);
        }
        F(obj);
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = c;
        Object l9Var = obj instanceof k9 ? new l9((k9) obj) : obj;
        while (!atomicReferenceFieldUpdater.compareAndSet(this, y9Var, l9Var) && atomicReferenceFieldUpdater.get(this) == y9Var) {
        }
        r(y9Var, obj);
        return obj;
    }

    public final String toString() {
        StringBuilder sb = new StringBuilder();
        sb.append(getClass().getSimpleName() + '{' + I(x()) + '}');
        sb.append('@');
        sb.append(g4.d(this));
        return sb.toString();
    }

    public final CancellationException u() {
        CancellationException cancellationException;
        Object x = x();
        if (x instanceof y9) {
            Throwable b = ((y9) x).b();
            if (b == null) {
                o.i("Job is still new or active: ", this);
                return null;
            }
            String concat = getClass().getSimpleName().concat(" is cancelling");
            cancellationException = b instanceof CancellationException ? (CancellationException) b : null;
            return cancellationException == null ? new t9(concat, b, this) : cancellationException;
        }
        if (x instanceof k9) {
            o.i("Job is still new or active: ", this);
            return null;
        }
        if (!(x instanceof t2)) {
            return new t9(getClass().getSimpleName().concat(" has completed normally"), null, this);
        }
        Throwable th = ((t2) x).a;
        cancellationException = th instanceof CancellationException ? (CancellationException) th : null;
        return cancellationException == null ? new t9(q(), th, this) : cancellationException;
    }

    public boolean v() {
        return true;
    }

    public final bc w(k9 k9Var) {
        bc e = k9Var.e();
        if (e != null) {
            return e;
        }
        if (k9Var instanceof z4) {
            return new bc();
        }
        if (k9Var instanceof w9) {
            H((w9) k9Var);
            return null;
        }
        o.i("State should have list: ", k9Var);
        return null;
    }

    public final Object x() {
        while (true) {
            Object obj = c.get(this);
            if (!(obj instanceof x0)) {
                return obj;
            }
            ((x0) obj).b(this);
        }
    }

    public boolean y(Throwable th) {
        return false;
    }

    public void F(Object obj) {
    }

    public void l(Object obj) {
    }

    public void z(v2 v2Var) {
        throw v2Var;
    }

    public void G() {
    }
}
