package defpackage;

import android.graphics.Insets;
import android.view.WindowInsets;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class ii extends hi {
    public o9 n;
    public o9 o;
    public o9 p;

    public ii(mi miVar, WindowInsets windowInsets) {
        super(miVar, windowInsets);
        this.n = null;
        this.o = null;
        this.p = null;
    }

    @Override // defpackage.ki
    public o9 f() {
        Insets mandatorySystemGestureInsets;
        if (this.o == null) {
            mandatorySystemGestureInsets = this.c.getMandatorySystemGestureInsets();
            this.o = o9.b(mandatorySystemGestureInsets);
        }
        return this.o;
    }

    @Override // defpackage.ki
    public o9 h() {
        Insets systemGestureInsets;
        if (this.n == null) {
            systemGestureInsets = this.c.getSystemGestureInsets();
            this.n = o9.b(systemGestureInsets);
        }
        return this.n;
    }

    @Override // defpackage.ki
    public o9 j() {
        Insets tappableElementInsets;
        if (this.p == null) {
            tappableElementInsets = this.c.getTappableElementInsets();
            this.p = o9.b(tappableElementInsets);
        }
        return this.p;
    }

    @Override // defpackage.gi, defpackage.ki
    public void p(o9 o9Var) {
    }
}
