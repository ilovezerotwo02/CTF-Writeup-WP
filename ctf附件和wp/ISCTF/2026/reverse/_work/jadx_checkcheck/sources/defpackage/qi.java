package defpackage;

import android.view.View;
import android.view.Window;
import android.view.WindowInsetsController;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class qi extends zi {
    public final WindowInsetsController o;
    public final Window p;

    public qi(Window window) {
        WindowInsetsController insetsController;
        insetsController = window.getInsetsController();
        this.o = insetsController;
        this.p = window;
    }

    @Override // defpackage.zi
    public final void o(boolean z) {
        Window window = this.p;
        if (z) {
            if (window != null) {
                View decorView = window.getDecorView();
                decorView.setSystemUiVisibility(decorView.getSystemUiVisibility() | 16);
            }
            this.o.setSystemBarsAppearance(16, 16);
            return;
        }
        if (window != null) {
            View decorView2 = window.getDecorView();
            decorView2.setSystemUiVisibility(decorView2.getSystemUiVisibility() & (-17));
        }
        this.o.setSystemBarsAppearance(0, 16);
    }

    @Override // defpackage.zi
    public final void p(boolean z) {
        Window window = this.p;
        if (z) {
            if (window != null) {
                View decorView = window.getDecorView();
                decorView.setSystemUiVisibility(decorView.getSystemUiVisibility() | 8192);
            }
            this.o.setSystemBarsAppearance(8, 8);
            return;
        }
        if (window != null) {
            View decorView2 = window.getDecorView();
            decorView2.setSystemUiVisibility(decorView2.getSystemUiVisibility() & (-8193));
        }
        this.o.setSystemBarsAppearance(0, 8);
    }
}
