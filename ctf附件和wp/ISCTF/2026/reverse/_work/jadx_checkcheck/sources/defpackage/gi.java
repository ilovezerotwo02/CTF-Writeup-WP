package defpackage;

import android.view.WindowInsets;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class gi extends fi {
    public o9 m;

    public gi(mi miVar, WindowInsets windowInsets) {
        super(miVar, windowInsets);
        this.m = null;
    }

    @Override // defpackage.ki
    public mi b() {
        return mi.a(this.c.consumeStableInsets());
    }

    @Override // defpackage.ki
    public mi c() {
        return mi.a(this.c.consumeSystemWindowInsets());
    }

    @Override // defpackage.ki
    public final o9 g() {
        if (this.m == null) {
            WindowInsets windowInsets = this.c;
            this.m = o9.a(windowInsets.getStableInsetLeft(), windowInsets.getStableInsetTop(), windowInsets.getStableInsetRight(), windowInsets.getStableInsetBottom());
        }
        return this.m;
    }

    @Override // defpackage.ki
    public boolean k() {
        return this.c.isConsumed();
    }

    @Override // defpackage.ki
    public void p(o9 o9Var) {
        this.m = o9Var;
    }
}
