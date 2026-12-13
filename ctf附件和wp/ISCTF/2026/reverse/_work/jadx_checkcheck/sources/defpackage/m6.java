package defpackage;

import android.view.ViewTreeObserver;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class m6 implements ViewTreeObserver.OnPreDrawListener {
    public final /* synthetic */ y7 a;
    public final /* synthetic */ n6 b;

    public m6(n6 n6Var, y7 y7Var) {
        this.b = n6Var;
        this.a = y7Var;
    }

    @Override // android.view.ViewTreeObserver.OnPreDrawListener
    public final boolean onPreDraw() {
        n6 n6Var = this.b;
        if (n6Var.h && n6Var.f != null) {
            this.a.getViewTreeObserver().removeOnPreDrawListener(this);
            n6Var.f = null;
        }
        return n6Var.h;
    }
}
