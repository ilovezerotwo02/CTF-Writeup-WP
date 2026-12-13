package defpackage;

import android.view.accessibility.AccessibilityManager;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r implements AccessibilityManager.TouchExplorationStateChangeListener {
    public final /* synthetic */ AccessibilityManager a;
    public final /* synthetic */ b b;

    public r(b bVar, AccessibilityManager accessibilityManager) {
        this.b = bVar;
        this.a = accessibilityManager;
    }

    @Override // android.view.accessibility.AccessibilityManager.TouchExplorationStateChangeListener
    public final void onTouchExplorationStateChanged(boolean z) {
        b bVar = this.b;
        if (bVar.t) {
            return;
        }
        boolean z2 = false;
        if (!z) {
            bVar.j(false);
            a0 a0Var = bVar.o;
            if (a0Var != null) {
                bVar.g(a0Var.b, 256);
                bVar.o = null;
            }
        }
        b0 b0Var = bVar.r;
        if (b0Var != null) {
            boolean isEnabled = this.a.isEnabled();
            y7 y7Var = (y7) b0Var.d;
            if (y7Var.i.b.a.getIsSoftwareRenderingEnabled()) {
                y7Var.setWillNotDraw(false);
                return;
            }
            if (!isEnabled && !z) {
                z2 = true;
            }
            y7Var.setWillNotDraw(z2);
        }
    }
}
