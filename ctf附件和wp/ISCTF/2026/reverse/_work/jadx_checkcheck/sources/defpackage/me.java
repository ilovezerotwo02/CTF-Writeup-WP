package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class me extends b implements w3 {
    public final ig f;

    public me(m3 m3Var, ig igVar) {
        super(m3Var, true);
        this.f = igVar;
    }

    @Override // defpackage.w3
    public final w3 b() {
        ig igVar = this.f;
        if (igVar != null) {
            return igVar;
        }
        return null;
    }

    @Override // defpackage.aa
    public final void l(Object obj) {
        h3 e = g4.e(this.f);
        if (obj instanceof t2) {
            Throwable th = ((t2) obj).a;
            th.getClass();
            obj = new ge(th);
        }
        dh.k(e, obj);
    }

    @Override // defpackage.aa
    public final void m(Object obj) {
        if (obj instanceof t2) {
            Throwable th = ((t2) obj).a;
            th.getClass();
            obj = new ge(th);
        }
        this.f.f(obj);
    }
}
