package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ka {
    public boolean a = false;
    public final /* synthetic */ la b;

    public ka(la laVar) {
        this.b = laVar;
    }

    public final void a(boolean z) {
        if (this.a) {
            o.b("The onKeyEventHandledCallback should be called exactly once.");
            return;
        }
        this.a = true;
        la laVar = this.b;
        int i = laVar.b - 1;
        laVar.b = i;
        boolean z2 = z | laVar.c;
        laVar.c = z2;
        if (i != 0 || z2) {
            return;
        }
        laVar.d.h(laVar.a);
    }
}
