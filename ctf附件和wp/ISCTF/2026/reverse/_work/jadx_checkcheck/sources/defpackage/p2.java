package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class p2 implements m3, Serializable {
    public final m3 c;
    public final k3 d;

    public p2(k3 k3Var, m3 m3Var) {
        m3Var.getClass();
        this.c = m3Var;
        this.d = k3Var;
    }

    @Override // defpackage.m3
    public final k3 a(l3 l3Var) {
        l3Var.getClass();
        while (true) {
            k3 a = this.d.a(l3Var);
            if (a != null) {
                return a;
            }
            m3 m3Var = this.c;
            if (!(m3Var instanceof p2)) {
                return m3Var.a(l3Var);
            }
            this = (p2) m3Var;
        }
    }

    public final boolean equals(Object obj) {
        boolean z;
        if (this == obj) {
            return true;
        }
        if (obj instanceof p2) {
            p2 p2Var = (p2) obj;
            int i = 2;
            p2 p2Var2 = p2Var;
            int i2 = 2;
            while (true) {
                m3 m3Var = p2Var2.c;
                p2Var2 = m3Var instanceof p2 ? (p2) m3Var : null;
                if (p2Var2 == null) {
                    break;
                }
                i2++;
            }
            p2 p2Var3 = this;
            while (true) {
                m3 m3Var2 = p2Var3.c;
                p2Var3 = m3Var2 instanceof p2 ? (p2) m3Var2 : null;
                if (p2Var3 == null) {
                    break;
                }
                i++;
            }
            if (i2 == i) {
                while (true) {
                    k3 k3Var = this.d;
                    if (!p9.a(p2Var.a(k3Var.getKey()), k3Var)) {
                        z = false;
                        break;
                    }
                    m3 m3Var3 = this.c;
                    if (!(m3Var3 instanceof p2)) {
                        m3Var3.getClass();
                        k3 k3Var2 = (k3) m3Var3;
                        z = p9.a(p2Var.a(k3Var2.getKey()), k3Var2);
                        break;
                    }
                    this = (p2) m3Var3;
                }
                if (z) {
                    return true;
                }
            }
        }
        return false;
    }

    @Override // defpackage.m3
    public final m3 h(l3 l3Var) {
        l3Var.getClass();
        k3 k3Var = this.d;
        k3 a = k3Var.a(l3Var);
        m3 m3Var = this.c;
        if (a != null) {
            return m3Var;
        }
        m3 h = m3Var.h(l3Var);
        return h == m3Var ? this : h == b5.c ? k3Var : new p2(k3Var, h);
    }

    public final int hashCode() {
        return this.d.hashCode() + this.c.hashCode();
    }

    @Override // defpackage.m3
    public final Object i(Object obj, r8 r8Var) {
        return r8Var.g(this.c.i(obj, r8Var), this.d);
    }

    @Override // defpackage.m3
    public final /* bridge */ m3 j(m3 m3Var) {
        return zi.j(this, m3Var);
    }

    public final String toString() {
        return "[" + ((String) i("", new o2(0))) + ']';
    }
}
