package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class db implements Runnable {
    public Runnable c;
    public final /* synthetic */ eb d;

    public db(eb ebVar, Runnable runnable) {
        this.d = ebVar;
        this.c = runnable;
    }

    @Override // java.lang.Runnable
    public final void run() {
        eb ebVar = this.d;
        q3 q3Var = ebVar.e;
        int i = 0;
        while (true) {
            try {
                this.c.run();
            } catch (Throwable th) {
                zi.h(b5.c, th);
            }
            Runnable d = ebVar.d();
            if (d == null) {
                return;
            }
            this.c = d;
            i++;
            if (i >= 16 && q3Var.c()) {
                q3Var.b(ebVar, this);
                return;
            }
        }
    }
}
