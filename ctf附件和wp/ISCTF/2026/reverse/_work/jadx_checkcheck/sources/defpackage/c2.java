package defpackage;

import java.util.concurrent.CancellationException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class c2 extends u9 implements b2 {
    public final aa g;

    public c2(aa aaVar) {
        this.g = aaVar;
    }

    @Override // defpackage.b2
    public final boolean d(Throwable th) {
        aa n = n();
        if (th instanceof CancellationException) {
            return true;
        }
        return n.n(th) && n.v();
    }

    @Override // defpackage.n8
    public final /* bridge */ /* synthetic */ Object h(Object obj) {
        o((Throwable) obj);
        return gh.a;
    }

    @Override // defpackage.w9
    public final void o(Throwable th) {
        this.g.n(n());
    }
}
