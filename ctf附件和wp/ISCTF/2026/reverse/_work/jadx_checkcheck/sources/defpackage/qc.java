package defpackage;

import android.app.Activity;
import android.os.Build;
import android.view.Window;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class qc {
    public final Activity a;
    public final p0 b;
    public final k6 c;
    public jc d;
    public int e;
    public boolean f = false;

    public qc(k6 k6Var, p0 p0Var, k6 k6Var2) {
        b0 b0Var = new b0(13, this);
        this.a = k6Var;
        this.b = p0Var;
        p0Var.e = b0Var;
        this.c = k6Var2;
        this.e = 1280;
    }

    public final void a(jc jcVar) {
        Window window = this.a.getWindow();
        window.getDecorView();
        int i = Build.VERSION.SDK_INT;
        zi qiVar = i >= 30 ? new qi(window) : i >= 26 ? new oi(window) : new ni(window);
        int i2 = Build.VERSION.SDK_INT;
        if (i2 < 30) {
            window.addFlags(Integer.MIN_VALUE);
            window.clearFlags(201326592);
        }
        int i3 = jcVar.b;
        if (i3 != 0) {
            int f = d6.f(i3);
            if (f == 0) {
                qiVar.p(false);
            } else if (f == 1) {
                qiVar.p(true);
            }
        }
        Integer num = jcVar.a;
        if (num != null && i2 < 35) {
            window.setStatusBarColor(num.intValue());
        }
        Boolean bool = jcVar.c;
        if (bool != null && i2 >= 29) {
            window.setStatusBarContrastEnforced(bool.booleanValue());
        }
        if (i2 >= 26) {
            int i4 = jcVar.e;
            if (i4 != 0) {
                int f2 = d6.f(i4);
                if (f2 == 0) {
                    qiVar.o(false);
                } else if (f2 == 1) {
                    qiVar.o(true);
                }
            }
            Integer num2 = jcVar.d;
            if (num2 != null && i2 < 35) {
                window.setNavigationBarColor(num2.intValue());
            }
        }
        Integer num3 = jcVar.f;
        if (num3 != null && i2 >= 28 && i2 < 35) {
            window.setNavigationBarDividerColor(num3.intValue());
        }
        Boolean bool2 = jcVar.g;
        if (bool2 != null && i2 >= 29) {
            window.setNavigationBarContrastEnforced(bool2.booleanValue());
        }
        this.d = jcVar;
    }

    public final void b() {
        boolean z = this.f;
        Activity activity = this.a;
        if (z) {
            activity.getWindow().getDecorView().setSystemUiVisibility(0);
            dh.l(activity.getWindow(), false);
        } else {
            activity.getWindow().getDecorView().setSystemUiVisibility(this.e);
        }
        jc jcVar = this.d;
        if (jcVar != null) {
            a(jcVar);
        }
    }
}
