package defpackage;

import android.app.Activity;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class ae {
    /* JADX WARN: Multi-variable type inference failed */
    public static void a(Activity activity, va vaVar) {
        cb a;
        vaVar.getClass();
        if (!(activity instanceof bb) || (a = ((bb) activity).a()) == null) {
            return;
        }
        a.a(vaVar);
    }
}
