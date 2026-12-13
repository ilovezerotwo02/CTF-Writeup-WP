package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class i1 implements th {
    public Object c = m1.p;
    public s1 d;
    public final /* synthetic */ k1 e;

    public i1(k1 k1Var) {
        this.e = k1Var;
    }

    @Override // defpackage.th
    public final void a(z1 z1Var, int i) {
        s1 s1Var = this.d;
        if (s1Var != null) {
            s1Var.a(z1Var, i);
        }
    }

    public final Object b(g6 g6Var) {
        z1 z1Var;
        Boolean bool;
        z1 z1Var2;
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = k1.i;
        k1 k1Var = this.e;
        z1 z1Var3 = (z1) atomicReferenceFieldUpdater.get(k1Var);
        while (!k1Var.o(k1.d.get(k1Var), true)) {
            long andIncrement = k1.e.getAndIncrement(k1Var);
            long j = m1.b;
            long j2 = andIncrement / j;
            int i = (int) (andIncrement % j);
            if (z1Var3.c != j2) {
                z1Var = k1Var.j(j2, z1Var3);
                if (z1Var == null) {
                    continue;
                }
            } else {
                z1Var = z1Var3;
            }
            Object w = k1Var.w(z1Var, i, andIncrement, null);
            b8 b8Var = m1.m;
            if (w == b8Var) {
                o.b("unreachable");
                return null;
            }
            b8 b8Var2 = m1.o;
            if (w != b8Var2) {
                if (w != m1.n) {
                    z1Var.a();
                    this.c = w;
                    return Boolean.TRUE;
                }
                s1 g = zi.g(g4.e(g6Var));
                try {
                    this.d = g;
                    Object w2 = k1Var.w(z1Var, i, andIncrement, this);
                    if (w2 == b8Var) {
                        a(z1Var, i);
                    } else {
                        if (w2 == b8Var2) {
                            if (andIncrement < k1Var.m()) {
                                z1Var.a();
                            }
                            z1 z1Var4 = (z1) k1.i.get(k1Var);
                            while (true) {
                                if (k1Var.o(k1.d.get(k1Var), true)) {
                                    s1 s1Var = this.d;
                                    s1Var.getClass();
                                    this.d = null;
                                    this.c = m1.l;
                                    Throwable k = k1Var.k();
                                    if (k == null) {
                                        s1Var.f(Boolean.FALSE);
                                    } else {
                                        s1Var.f(new ge(k));
                                    }
                                } else {
                                    long andIncrement2 = k1.e.getAndIncrement(k1Var);
                                    long j3 = m1.b;
                                    long j4 = andIncrement2 / j3;
                                    int i2 = (int) (andIncrement2 % j3);
                                    if (z1Var4.c != j4) {
                                        z1 j5 = k1Var.j(j4, z1Var4);
                                        if (j5 != null) {
                                            z1Var2 = j5;
                                        }
                                    } else {
                                        z1Var2 = z1Var4;
                                    }
                                    Object w3 = k1Var.w(z1Var2, i2, andIncrement2, this);
                                    z1 z1Var5 = z1Var2;
                                    if (w3 == m1.m) {
                                        a(z1Var5, i2);
                                        break;
                                    }
                                    if (w3 == m1.o) {
                                        if (andIncrement2 < k1Var.m()) {
                                            z1Var5.a();
                                        }
                                        z1Var4 = z1Var5;
                                    } else {
                                        if (w3 == m1.n) {
                                            throw new IllegalStateException("unexpected");
                                        }
                                        z1Var5.a();
                                        this.c = w3;
                                        this.d = null;
                                        bool = Boolean.TRUE;
                                    }
                                }
                            }
                        } else {
                            z1Var.a();
                            this.c = w2;
                            this.d = null;
                            bool = Boolean.TRUE;
                        }
                        g.v(bool, g.e, null);
                    }
                    return g.p();
                } catch (Throwable th) {
                    g.u();
                    throw th;
                }
            }
            if (andIncrement < k1Var.m()) {
                z1Var.a();
            }
            z1Var3 = z1Var;
        }
        this.c = m1.l;
        Throwable k2 = k1Var.k();
        if (k2 == null) {
            return Boolean.FALSE;
        }
        int i3 = pf.a;
        throw k2;
    }
}
