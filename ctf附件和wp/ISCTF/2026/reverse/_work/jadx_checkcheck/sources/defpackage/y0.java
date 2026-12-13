package defpackage;

import android.window.BackEvent;
import java.util.Arrays;
import java.util.HashMap;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class y0 {
    public final q0 a;

    public y0(z3 z3Var, int i) {
        switch (i) {
            case 1:
                n0 n0Var = new n0(19);
                q0 q0Var = new q0(z3Var, "flutter/navigation", n0.i);
                this.a = q0Var;
                q0Var.k(n0Var);
                break;
            default:
                n0 n0Var2 = new n0(11);
                q0 q0Var2 = new q0(z3Var, "flutter/backgesture", tf.c);
                this.a = q0Var2;
                q0Var2.k(n0Var2);
                break;
        }
    }

    public static HashMap a(BackEvent backEvent) {
        float touchX;
        float touchY;
        float progress;
        int swipeEdge;
        HashMap hashMap = new HashMap(3);
        touchX = backEvent.getTouchX();
        touchY = backEvent.getTouchY();
        hashMap.put("touchOffset", (Float.isNaN(touchX) || Float.isNaN(touchY)) ? null : Arrays.asList(Float.valueOf(touchX), Float.valueOf(touchY)));
        progress = backEvent.getProgress();
        hashMap.put("progress", Float.valueOf(progress));
        swipeEdge = backEvent.getSwipeEdge();
        hashMap.put("swipeEdge", Integer.valueOf(swipeEdge));
        return hashMap;
    }
}
