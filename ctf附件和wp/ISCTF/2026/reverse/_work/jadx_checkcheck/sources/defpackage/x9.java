package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class x9 extends w9 {
    public final aa g;
    public final y9 h;
    public final c2 i;
    public final Object j;

    public x9(aa aaVar, y9 y9Var, c2 c2Var, Object obj) {
        this.g = aaVar;
        this.h = y9Var;
        this.i = c2Var;
        this.j = obj;
    }

    @Override // defpackage.n8
    public final /* bridge */ /* synthetic */ Object h(Object obj) {
        o((Throwable) obj);
        return gh.a;
    }

    @Override // defpackage.w9
    public final void o(Throwable th) {
        c2 D = aa.D(this.i);
        aa aaVar = this.g;
        y9 y9Var = this.h;
        Object obj = this.j;
        if (D != null) {
            while (dh.h(D.g, new x9(aaVar, y9Var, D, obj), 1) == cc.c) {
                D = aa.D(D);
                if (D == null) {
                }
            }
            return;
        }
        aaVar.l(aaVar.t(y9Var, obj));
    }
}
