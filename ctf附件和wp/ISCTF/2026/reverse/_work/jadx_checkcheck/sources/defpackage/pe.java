package defpackage;

import android.app.Activity;
import android.os.Build;
import android.view.View;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class pe {
    public Activity a;
    public final int b;
    public final b0 c;

    public pe(int i, k6 k6Var, b0 b0Var) {
        this.a = k6Var;
        this.b = i;
        this.c = b0Var;
        b0Var.d = this;
    }

    public final int a() {
        int contentSensitivity;
        if (Build.VERSION.SDK_INT < 35) {
            return 2;
        }
        Activity activity = this.a;
        int i = this.b;
        View findViewById = activity.findViewById(i);
        if (findViewById != null) {
            contentSensitivity = findViewById.getContentSensitivity();
            return contentSensitivity;
        }
        throw new IllegalArgumentException("FlutterView with ID " + i + "not found");
    }

    public final void b(int i) {
        int contentSensitivity;
        if (Build.VERSION.SDK_INT < 35) {
            o.b("isSupported() should be called before attempting to set content sensitivity as it is not supported on this device.");
            return;
        }
        Activity activity = this.a;
        int i2 = this.b;
        View findViewById = activity.findViewById(i2);
        if (findViewById == null) {
            throw new IllegalArgumentException("FlutterView with ID " + i2 + "not found");
        }
        contentSensitivity = findViewById.getContentSensitivity();
        if (contentSensitivity == i) {
            return;
        }
        findViewById.setContentSensitivity(i);
        findViewById.invalidate();
    }
}
