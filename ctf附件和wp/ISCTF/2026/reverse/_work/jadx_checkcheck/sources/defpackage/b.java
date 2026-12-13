package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class b extends aa implements h3, u3 {
    public final m3 e;

    public b(m3 m3Var, boolean z) {
        super(z);
        A((aa) m3Var.a(n0.j));
        this.e = m3Var.j(this);
    }

    @Override // defpackage.aa
    public final void F(Object obj) {
        if (!(obj instanceof t2)) {
            L(obj);
        } else {
            t2 t2Var = (t2) obj;
            K(t2Var.a, t2.b.get(t2Var) != 0);
        }
    }

    /* JADX WARN: Multi-variable type inference failed */
    public final void M(int i, b bVar, r8 r8Var) {
        int f = d6.f(i);
        gh ghVar = gh.a;
        if (f == 0) {
            try {
                dh.k(g4.e(((i3) r8Var).e(this, bVar)), ghVar);
                return;
            } finally {
                f(new ge(th));
            }
        }
        if (f != 1) {
            if (f == 2) {
                g4.e(((i3) r8Var).e(this, bVar)).f(ghVar);
                return;
            }
            if (f != 3) {
                throw new v2();
            }
            try {
                m3 m3Var = this.e;
                Object A = p9.A(m3Var, null);
                try {
                    dh.c(2, r8Var);
                    Object g = r8Var.g(bVar, this);
                    if (g != v3.c) {
                        f(g);
                    }
                } finally {
                    p9.u(m3Var, A);
                }
            } catch (Throwable th) {
            }
        }
    }

    @Override // defpackage.h3
    public final m3 d() {
        return this.e;
    }

    @Override // defpackage.u3
    public final m3 e() {
        return this.e;
    }

    @Override // defpackage.h3
    public final void f(Object obj) {
        Throwable a = he.a(obj);
        if (a != null) {
            obj = new t2(a, false);
        }
        Object C = C(obj);
        if (C == g4.f) {
            return;
        }
        m(C);
    }

    @Override // defpackage.aa
    public final String q() {
        return getClass().getSimpleName().concat(" was cancelled");
    }

    @Override // defpackage.aa
    public final void z(v2 v2Var) {
        zi.h(this.e, v2Var);
    }

    public void L(Object obj) {
    }

    public void K(Throwable th, boolean z) {
    }
}
