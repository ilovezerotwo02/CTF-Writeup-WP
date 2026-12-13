package defpackage;

import android.view.MotionEvent;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class nc extends c7 {
    public c0 h;

    @Override // android.view.View
    public final boolean onHoverEvent(MotionEvent motionEvent) {
        c0 c0Var = this.h;
        if (c0Var != null) {
            b bVar = c0Var.a;
            if (bVar == null ? false : bVar.e(motionEvent, true)) {
                return true;
            }
        }
        return super.onHoverEvent(motionEvent);
    }
}
