package defpackage;

import android.graphics.Rect;
import android.os.Build;
import android.util.Log;
import android.view.View;
import android.view.WindowInsets;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class fi extends ki {
    public static boolean h = false;
    public static Method i;
    public static Class j;
    public static Field k;
    public static Field l;
    public final WindowInsets c;
    public o9[] d;
    public o9 e;
    public mi f;
    public o9 g;

    public fi(mi miVar, WindowInsets windowInsets) {
        super(miVar);
        this.e = null;
        this.c = windowInsets;
    }

    private o9 r() {
        mi miVar = this.f;
        return miVar != null ? miVar.a.g() : o9.e;
    }

    private o9 s(View view) {
        if (Build.VERSION.SDK_INT >= 30) {
            throw new UnsupportedOperationException("getVisibleInsets() should not be called on API >= 30. Use WindowInsets.isVisible() instead.");
        }
        if (!h) {
            u();
        }
        Method method = i;
        if (method != null && j != null && k != null) {
            try {
                Object invoke = method.invoke(view, null);
                if (invoke == null) {
                    Log.w("WindowInsetsCompat", "Failed to get visible insets. getViewRootImpl() returned null from the provided view. This means that the view is either not attached or the method has been overridden", new NullPointerException());
                    return null;
                }
                Rect rect = (Rect) k.get(l.get(invoke));
                if (rect != null) {
                    return o9.a(rect.left, rect.top, rect.right, rect.bottom);
                }
                return null;
            } catch (ReflectiveOperationException e) {
                Log.e("WindowInsetsCompat", "Failed to get visible insets. (Reflection error). " + e.getMessage(), e);
            }
        }
        return null;
    }

    private static void u() {
        try {
            i = View.class.getDeclaredMethod("getViewRootImpl", null);
            Class<?> cls = Class.forName("android.view.View$AttachInfo");
            j = cls;
            k = cls.getDeclaredField("mVisibleInsets");
            l = Class.forName("android.view.ViewRootImpl").getDeclaredField("mAttachInfo");
            k.setAccessible(true);
            l.setAccessible(true);
        } catch (ReflectiveOperationException e) {
            Log.e("WindowInsetsCompat", "Failed to get visible insets. (Reflection error). " + e.getMessage(), e);
        }
        h = true;
    }

    @Override // defpackage.ki
    public void d(View view) {
        o9 s = s(view);
        if (s == null) {
            s = o9.e;
        }
        v(s);
    }

    @Override // defpackage.ki
    public boolean equals(Object obj) {
        if (super.equals(obj)) {
            return Objects.equals(this.g, ((fi) obj).g);
        }
        return false;
    }

    @Override // defpackage.ki
    public final o9 i() {
        if (this.e == null) {
            WindowInsets windowInsets = this.c;
            this.e = o9.a(windowInsets.getSystemWindowInsetLeft(), windowInsets.getSystemWindowInsetTop(), windowInsets.getSystemWindowInsetRight(), windowInsets.getSystemWindowInsetBottom());
        }
        return this.e;
    }

    @Override // defpackage.ki
    public boolean l() {
        return this.c.isRound();
    }

    @Override // defpackage.ki
    public boolean m(int i2) {
        for (int i3 = 1; i3 <= 256; i3 <<= 1) {
            if ((i2 & i3) != 0 && !t(i3)) {
                return false;
            }
        }
        return true;
    }

    @Override // defpackage.ki
    public void n(o9[] o9VarArr) {
        this.d = o9VarArr;
    }

    @Override // defpackage.ki
    public void o(mi miVar) {
        this.f = miVar;
    }

    public o9 q(int i2, boolean z) {
        o9 g;
        int i3;
        if (i2 == 1) {
            return z ? o9.a(0, Math.max(r().b, i().b), 0, 0) : o9.a(0, i().b, 0, 0);
        }
        if (i2 == 2) {
            if (z) {
                o9 r = r();
                o9 g2 = g();
                return o9.a(Math.max(r.a, g2.a), 0, Math.max(r.c, g2.c), Math.max(r.d, g2.d));
            }
            o9 i4 = i();
            mi miVar = this.f;
            g = miVar != null ? miVar.a.g() : null;
            int i5 = i4.d;
            if (g != null) {
                i5 = Math.min(i5, g.d);
            }
            return o9.a(i4.a, 0, i4.c, i5);
        }
        o9 o9Var = o9.e;
        if (i2 == 8) {
            o9[] o9VarArr = this.d;
            g = o9VarArr != null ? o9VarArr[3] : null;
            if (g != null) {
                return g;
            }
            o9 i6 = i();
            o9 r2 = r();
            int i7 = i6.d;
            if (i7 > r2.d) {
                return o9.a(0, 0, 0, i7);
            }
            o9 o9Var2 = this.g;
            if (o9Var2 != null && !o9Var2.equals(o9Var) && (i3 = this.g.d) > r2.d) {
                return o9.a(0, 0, 0, i3);
            }
        } else {
            if (i2 == 16) {
                return h();
            }
            if (i2 == 32) {
                return f();
            }
            if (i2 == 64) {
                return j();
            }
            if (i2 == 128) {
                mi miVar2 = this.f;
                w4 e = miVar2 != null ? miVar2.a.e() : e();
                if (e != null) {
                    int i8 = Build.VERSION.SDK_INT;
                    return o9.a(i8 >= 28 ? v4.d(e.a) : 0, i8 >= 28 ? v4.f(e.a) : 0, i8 >= 28 ? v4.e(e.a) : 0, i8 >= 28 ? v4.c(e.a) : 0);
                }
            }
        }
        return o9Var;
    }

    public boolean t(int i2) {
        if (i2 != 1 && i2 != 2) {
            if (i2 == 4) {
                return false;
            }
            if (i2 != 8 && i2 != 128) {
                return true;
            }
        }
        return !q(i2, false).equals(o9.e);
    }

    public void v(o9 o9Var) {
        this.g = o9Var;
    }
}
