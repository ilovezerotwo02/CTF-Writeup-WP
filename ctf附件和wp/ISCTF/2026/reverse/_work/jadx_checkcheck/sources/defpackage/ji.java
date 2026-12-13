package defpackage;

import android.view.View;
import android.view.WindowInsets;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ji extends ii {
    public static final /* synthetic */ int q = 0;

    static {
        WindowInsets windowInsets;
        windowInsets = WindowInsets.CONSUMED;
        mi.a(windowInsets);
    }

    public ji(mi miVar, WindowInsets windowInsets) {
        super(miVar, windowInsets);
    }

    @Override // defpackage.fi, defpackage.ki
    public boolean m(int i) {
        boolean isVisible;
        isVisible = this.c.isVisible(li.a(i));
        return isVisible;
    }

    @Override // defpackage.fi, defpackage.ki
    public final void d(View view) {
    }
}
