package defpackage;

import android.hardware.display.DisplayManager;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class qh implements DisplayManager.DisplayListener {
    public final DisplayManager a;
    public final /* synthetic */ sh b;

    public qh(sh shVar, DisplayManager displayManager) {
        this.b = shVar;
        this.a = displayManager;
    }

    @Override // android.hardware.display.DisplayManager.DisplayListener
    public final void onDisplayChanged(int i) {
        if (i == 0) {
            float refreshRate = this.a.getDisplay(0).getRefreshRate();
            sh shVar = this.b;
            shVar.a = (long) (1.0E9d / refreshRate);
            shVar.b.setRefreshRateFPS(refreshRate);
        }
    }

    @Override // android.hardware.display.DisplayManager.DisplayListener
    public final void onDisplayAdded(int i) {
    }

    @Override // android.hardware.display.DisplayManager.DisplayListener
    public final void onDisplayRemoved(int i) {
    }
}
