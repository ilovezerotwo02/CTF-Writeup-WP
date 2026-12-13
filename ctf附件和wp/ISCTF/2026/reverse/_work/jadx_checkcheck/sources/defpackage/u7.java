package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class u7 implements a3 {
    public final /* synthetic */ int a;
    public final /* synthetic */ Object b;

    public /* synthetic */ u7(int i, Object obj) {
        this.a = i;
        this.b = obj;
    }

    @Override // defpackage.a3, androidx.window.extensions.core.util.function.Consumer
    public final void accept(Object obj) {
        int i = this.a;
        Object obj2 = this.b;
        switch (i) {
            case 0:
                ((y7) obj2).setWindowInfoListenerDisplayFeatures((ri) obj);
                break;
            default:
                ((id) obj2).c((ri) obj);
                break;
        }
    }
}
