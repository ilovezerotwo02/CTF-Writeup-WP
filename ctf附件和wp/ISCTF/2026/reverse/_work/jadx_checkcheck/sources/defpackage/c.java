package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class c implements k3 {
    public final l3 c;

    public c(l3 l3Var) {
        this.c = l3Var;
    }

    @Override // defpackage.m3
    public k3 a(l3 l3Var) {
        l3Var.getClass();
        if (p9.a(getKey(), l3Var)) {
            return this;
        }
        return null;
    }

    @Override // defpackage.k3
    public final l3 getKey() {
        return this.c;
    }

    @Override // defpackage.m3
    public m3 h(l3 l3Var) {
        l3Var.getClass();
        return p9.a(getKey(), l3Var) ? b5.c : this;
    }

    @Override // defpackage.m3
    public final Object i(Object obj, r8 r8Var) {
        return r8Var.g(obj, this);
    }

    @Override // defpackage.m3
    public final /* bridge */ m3 j(m3 m3Var) {
        return g4.i(this, m3Var);
    }
}
