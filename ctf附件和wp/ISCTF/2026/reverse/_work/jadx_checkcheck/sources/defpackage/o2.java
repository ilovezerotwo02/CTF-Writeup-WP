package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class o2 implements r8 {
    public final /* synthetic */ int c;

    public /* synthetic */ o2(int i) {
        this.c = i;
    }

    @Override // defpackage.r8
    public final Object g(Object obj, Object obj2) {
        p2 p2Var;
        switch (this.c) {
            case 0:
                String str = (String) obj;
                k3 k3Var = (k3) obj2;
                str.getClass();
                if (str.length() == 0) {
                    return k3Var.toString();
                }
                return str + ", " + k3Var;
            default:
                m3 m3Var = (m3) obj;
                k3 k3Var2 = (k3) obj2;
                m3Var.getClass();
                m3 h = m3Var.h(k3Var2.getKey());
                b5 b5Var = b5.c;
                if (h == b5Var) {
                    return k3Var2;
                }
                n0 n0Var = n0.e;
                q3 q3Var = (q3) h.a(n0Var);
                if (q3Var == null) {
                    p2Var = new p2(k3Var2, h);
                } else {
                    m3 h2 = h.h(n0Var);
                    if (h2 == b5Var) {
                        return new p2(q3Var, k3Var2);
                    }
                    p2Var = new p2(q3Var, new p2(k3Var2, h2));
                }
                return p2Var;
        }
    }
}
