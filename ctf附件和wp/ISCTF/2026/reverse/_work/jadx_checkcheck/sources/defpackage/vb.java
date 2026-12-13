package defpackage;

import android.util.Log;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class vb {
    public final /* synthetic */ int a;
    public final /* synthetic */ Object b;
    public final /* synthetic */ Object c;

    public /* synthetic */ vb(int i, Object obj, Object obj2) {
        this.a = i;
        this.c = obj;
        this.b = obj2;
    }

    public final void a(String str, String str2, Object obj) {
        switch (this.a) {
            case 0:
                ((d4) this.b).a(((xb) ((q0) ((p0) this.c).e).c).j(str, str2, obj));
                break;
            default:
                Log.e("RestorationChannel", "Error " + str + " while sending restoration data to framework: " + str2);
                break;
        }
    }

    public final void b() {
        switch (this.a) {
            case 0:
                ((d4) this.b).a(null);
                break;
        }
    }

    public final void d(Object obj) {
        int i = this.a;
        Object obj2 = this.b;
        Object obj3 = this.c;
        switch (i) {
            case 0:
                ((d4) obj2).a(((xb) ((q0) ((p0) obj3).e).c).e(obj));
                break;
            default:
                ((fe) obj3).b = (byte[]) obj2;
                break;
        }
    }

    private final void c() {
    }
}
