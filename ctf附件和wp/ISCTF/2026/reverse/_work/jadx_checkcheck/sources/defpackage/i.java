package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class i extends zi {
    @Override // defpackage.zi
    public final boolean a(k kVar, g gVar) {
        g gVar2 = g.b;
        synchronized (kVar) {
            try {
                if (kVar.d != gVar) {
                    return false;
                }
                kVar.d = gVar2;
                return true;
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    @Override // defpackage.zi
    public final boolean b(k kVar, Object obj, Object obj2) {
        synchronized (kVar) {
            try {
                if (kVar.c != obj) {
                    return false;
                }
                kVar.c = obj2;
                return true;
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    @Override // defpackage.zi
    public final boolean c(k kVar, j jVar, j jVar2) {
        synchronized (kVar) {
            try {
                if (kVar.e != jVar) {
                    return false;
                }
                kVar.e = jVar2;
                return true;
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    @Override // defpackage.zi
    public final void l(j jVar, j jVar2) {
        jVar.b = jVar2;
    }

    @Override // defpackage.zi
    public final void m(j jVar, Thread thread) {
        jVar.a = thread;
    }
}
