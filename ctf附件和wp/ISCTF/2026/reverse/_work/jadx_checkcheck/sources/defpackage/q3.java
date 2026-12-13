package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class q3 extends c implements k3 {
    public static final p3 d = new p3(n0.e, o3.d);

    public q3() {
        super(n0.e);
    }

    @Override // defpackage.c, defpackage.m3
    public final k3 a(l3 l3Var) {
        k3 a;
        l3Var.getClass();
        if (l3Var instanceof p3) {
            p3 p3Var = (p3) l3Var;
            l3 l3Var2 = this.c;
            if ((l3Var2 == p3Var || p3Var.d == l3Var2) && (a = p3Var.a(this)) != null) {
                return a;
            }
        } else if (n0.e == l3Var) {
            return this;
        }
        return null;
    }

    public abstract void b(m3 m3Var, Runnable runnable);

    public boolean c() {
        return !(this instanceof eh);
    }

    @Override // defpackage.c, defpackage.m3
    public final m3 h(l3 l3Var) {
        l3Var.getClass();
        if (l3Var instanceof p3) {
            p3 p3Var = (p3) l3Var;
            l3 l3Var2 = this.c;
            if (l3Var2 != p3Var && p3Var.d != l3Var2) {
                return this;
            }
            if (p3Var.a(this) == null) {
                return this;
            }
        } else if (n0.e != l3Var) {
            return this;
        }
        return b5.c;
    }

    public String toString() {
        return getClass().getSimpleName() + '@' + g4.d(this);
    }
}
