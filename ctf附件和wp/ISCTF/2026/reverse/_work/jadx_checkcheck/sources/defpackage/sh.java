package defpackage;

import android.hardware.display.DisplayManager;
import io.flutter.embedding.engine.FlutterJNI;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class sh {
    public static sh e;
    public static qh f;
    public final FlutterJNI b;
    public long a = -1;
    public rh c = new rh(this, 0);
    public final nf d = new nf(3, this);

    public sh(FlutterJNI flutterJNI) {
        this.b = flutterJNI;
    }

    public static sh a(DisplayManager displayManager, FlutterJNI flutterJNI) {
        if (e == null) {
            e = new sh(flutterJNI);
        }
        if (f == null) {
            sh shVar = e;
            Objects.requireNonNull(shVar);
            qh qhVar = new qh(shVar, displayManager);
            f = qhVar;
            displayManager.registerDisplayListener(qhVar, null);
        }
        if (e.a == -1) {
            float refreshRate = displayManager.getDisplay(0).getRefreshRate();
            e.a = (long) (1.0E9d / refreshRate);
            flutterJNI.setRefreshRateFPS(refreshRate);
        }
        return e;
    }
}
