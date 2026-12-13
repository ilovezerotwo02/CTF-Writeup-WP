package defpackage;

import android.view.View;
import android.view.WindowInsets;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class nh {
    public static mi a(View view) {
        WindowInsets rootWindowInsets = view.getRootWindowInsets();
        if (rootWindowInsets == null) {
            return null;
        }
        mi miVar = new mi(rootWindowInsets);
        ki kiVar = miVar.a;
        kiVar.o(miVar);
        kiVar.d(view.getRootView());
        return miVar;
    }

    public static int b(View view) {
        return view.getScrollIndicators();
    }

    public static void c(View view, int i) {
        view.setScrollIndicators(i);
    }

    public static void d(View view, int i, int i2) {
        view.setScrollIndicators(i, i2);
    }
}
