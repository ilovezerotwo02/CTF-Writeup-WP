package defpackage;

import android.util.Log;
import android.window.BackEvent;
import android.window.OnBackAnimationCallback;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class j6 implements OnBackAnimationCallback {
    public final /* synthetic */ k6 a;

    public j6(k6 k6Var) {
        this.a = k6Var;
    }

    public final void onBackCancelled() {
        k6 k6Var = this.a;
        if (k6Var.k("cancelBackGesture")) {
            n6 n6Var = k6Var.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                q6Var.j.a.g("cancelBackGesture", null, null);
            } else {
                Log.w("FlutterActivityAndFragmentDelegate", "Invoked cancelBackGesture() before FlutterFragment was attached to an Activity.");
            }
        }
    }

    public final void onBackInvoked() {
        k6 k6Var = this.a;
        if (k6Var.k("commitBackGesture")) {
            n6 n6Var = k6Var.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                q6Var.j.a.g("commitBackGesture", null, null);
            } else {
                Log.w("FlutterActivityAndFragmentDelegate", "Invoked commitBackGesture() before FlutterFragment was attached to an Activity.");
            }
        }
    }

    public final void onBackProgressed(BackEvent backEvent) {
        k6 k6Var = this.a;
        if (k6Var.k("updateBackGestureProgress")) {
            n6 n6Var = k6Var.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                q6Var.j.a.g("updateBackGestureProgress", y0.a(backEvent), null);
            } else {
                Log.w("FlutterActivityAndFragmentDelegate", "Invoked updateBackGestureProgress() before FlutterFragment was attached to an Activity.");
            }
        }
    }

    public final void onBackStarted(BackEvent backEvent) {
        k6 k6Var = this.a;
        if (k6Var.k("startBackGesture")) {
            n6 n6Var = k6Var.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                q6Var.j.a.g("startBackGesture", y0.a(backEvent), null);
            } else {
                Log.w("FlutterActivityAndFragmentDelegate", "Invoked startBackGesture() before FlutterFragment was attached to an Activity.");
            }
        }
    }
}
