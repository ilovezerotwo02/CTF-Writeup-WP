package defpackage;

import android.app.Activity;
import android.content.Context;
import android.content.ContextWrapper;
import android.graphics.Point;
import android.graphics.Rect;
import android.inputmethodservice.InputMethodService;
import android.os.Build;
import android.view.Display;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.WindowMetrics;
import androidx.window.extensions.layout.FoldingFeature;
import androidx.window.extensions.layout.WindowLayoutInfo;
import java.util.ArrayList;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class y5 {
    public static e9 a(ti tiVar, FoldingFeature foldingFeature) {
        b8 b8Var;
        b8 b8Var2;
        int i;
        int type = foldingFeature.getType();
        if (type != 1) {
            if (type == 2) {
                b8Var = b8.h;
            }
            return null;
        }
        b8Var = b8.g;
        int state = foldingFeature.getState();
        if (state != 1) {
            if (state == 2) {
                b8Var2 = b8.f;
            }
            return null;
        }
        b8Var2 = b8.e;
        Rect bounds = foldingFeature.getBounds();
        bounds.getClass();
        int i2 = bounds.left;
        int i3 = bounds.top;
        int i4 = bounds.right;
        int i5 = bounds.bottom;
        if (i2 > i4) {
            o.h("Left must be less than or equal to right, left: ", i2, ", right: ", i4);
            return null;
        }
        if (i3 > i5) {
            o.h("top must be less than or equal to bottom, top: ", i3, ", bottom: ", i5);
            return null;
        }
        Rect a = tiVar.a.a();
        int i6 = i5 - i3;
        if ((i6 != 0 || i4 - i2 != 0) && (((i = i4 - i2) == a.width() || i6 == a.height()) && ((i >= a.width() || i6 >= a.height()) && (i != a.width() || i6 != a.height())))) {
            Rect bounds2 = foldingFeature.getBounds();
            bounds2.getClass();
            return new e9(new h1(bounds2), b8Var, b8Var2);
        }
        return null;
    }

    public static ri b(ti tiVar, WindowLayoutInfo windowLayoutInfo) {
        e9 e9Var;
        windowLayoutInfo.getClass();
        List<FoldingFeature> displayFeatures = windowLayoutInfo.getDisplayFeatures();
        displayFeatures.getClass();
        ArrayList arrayList = new ArrayList();
        for (FoldingFeature foldingFeature : displayFeatures) {
            if (foldingFeature instanceof FoldingFeature) {
                foldingFeature.getClass();
                e9Var = a(tiVar, foldingFeature);
            } else {
                e9Var = null;
            }
            if (e9Var != null) {
                arrayList.add(e9Var);
            }
        }
        return new ri(arrayList);
    }

    public static ri c(Context context, WindowLayoutInfo windowLayoutInfo) {
        ti tiVar;
        WindowMetrics currentWindowMetrics;
        WindowInsets windowInsets;
        WindowMetrics currentWindowMetrics2;
        Rect bounds;
        windowLayoutInfo.getClass();
        int i = Build.VERSION.SDK_INT;
        if (i < 30) {
            if (i < 29 || !(context instanceof Activity)) {
                throw new UnsupportedOperationException("Display Features are only supported after Q. Display features for non-Activity contexts are not expected to be reported on devices running Q.");
            }
            int i2 = vi.b;
            return b(vi.a((Activity) context), windowLayoutInfo);
        }
        int i3 = vi.b;
        if (i < 30) {
            Context context2 = context;
            while (context2 instanceof ContextWrapper) {
                boolean z = context2 instanceof Activity;
                if (!z && !(context2 instanceof InputMethodService)) {
                    ContextWrapper contextWrapper = (ContextWrapper) context2;
                    if (contextWrapper.getBaseContext() != null) {
                        context2 = contextWrapper.getBaseContext();
                        context2.getClass();
                    }
                }
                if (z) {
                    tiVar = vi.a((Activity) context);
                } else {
                    if (!(context2 instanceof InputMethodService)) {
                        throw new IllegalArgumentException(context + " is not a UiContext");
                    }
                    Object systemService = context.getSystemService("window");
                    systemService.getClass();
                    Display defaultDisplay = ((WindowManager) systemService).getDefaultDisplay();
                    defaultDisplay.getClass();
                    Point point = new Point();
                    defaultDisplay.getRealSize(point);
                    Rect rect = new Rect(0, 0, point.x, point.y);
                    int i4 = Build.VERSION.SDK_INT;
                    mi b = (i4 >= 30 ? new di() : i4 >= 29 ? new ci() : new bi()).b();
                    b.getClass();
                    tiVar = new ti(new h1(rect), b);
                }
            }
            throw new IllegalArgumentException("Context " + context + " is not a UiContext");
        }
        WindowManager windowManager = (WindowManager) context.getSystemService(WindowManager.class);
        currentWindowMetrics = windowManager.getCurrentWindowMetrics();
        windowInsets = currentWindowMetrics.getWindowInsets();
        mi a = mi.a(windowInsets);
        currentWindowMetrics2 = windowManager.getCurrentWindowMetrics();
        bounds = currentWindowMetrics2.getBounds();
        bounds.getClass();
        tiVar = new ti(new h1(bounds), a);
        return b(tiVar, windowLayoutInfo);
    }
}
