package defpackage;

import android.view.accessibility.AccessibilityManager;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q implements AccessibilityManager.AccessibilityStateChangeListener {
    public final /* synthetic */ b a;

    public q(b bVar) {
        this.a = bVar;
    }

    @Override // android.view.accessibility.AccessibilityManager.AccessibilityStateChangeListener
    public final void onAccessibilityStateChanged(boolean z) {
        b bVar = this.a;
        q0 q0Var = bVar.b;
        if (bVar.t) {
            return;
        }
        if (z) {
            ((FlutterJNI) q0Var.b).setSemanticsEnabled(true);
        } else {
            bVar.j(false);
            ((FlutterJNI) q0Var.b).setSemanticsEnabled(false);
        }
        b0 b0Var = bVar.r;
        if (b0Var != null) {
            boolean isTouchExplorationEnabled = bVar.c.isTouchExplorationEnabled();
            y7 y7Var = (y7) b0Var.d;
            if (y7Var.i.b.a.getIsSoftwareRenderingEnabled()) {
                y7Var.setWillNotDraw(false);
            } else {
                y7Var.setWillNotDraw((z || isTouchExplorationEnabled) ? false : true);
            }
        }
    }
}
