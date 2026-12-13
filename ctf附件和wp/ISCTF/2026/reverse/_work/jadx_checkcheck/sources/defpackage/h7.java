package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class h7 implements Runnable {
    public final /* synthetic */ int c;
    public final /* synthetic */ Object d;

    public /* synthetic */ h7(int i, Object obj) {
        this.c = i;
        this.d = obj;
    }

    @Override // java.lang.Runnable
    public final void run() {
        int i = this.c;
        Object obj = this.d;
        switch (i) {
            case 0:
                ((i7) obj).b.f.prefetchDefaultFontManager();
                break;
            case 1:
                ((bd) obj).d(false);
                break;
            default:
                ed edVar = (ed) obj;
                cb cbVar = edVar.f;
                if (edVar.b == 0) {
                    edVar.c = true;
                    cbVar.a(va.ON_PAUSE);
                }
                if (edVar.a == 0 && edVar.c) {
                    cbVar.a(va.ON_STOP);
                    edVar.d = true;
                    break;
                }
                break;
        }
    }
}
