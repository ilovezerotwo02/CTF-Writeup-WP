package defpackage;

import android.app.Activity;
import android.content.Context;
import androidx.window.extensions.WindowExtensionsProvider;
import androidx.window.extensions.layout.WindowLayoutComponent;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class le {
    public final ClassLoader a;
    public final d3 b;
    public final d3 c;

    public le(ClassLoader classLoader, d3 d3Var) {
        this.a = classLoader;
        this.b = d3Var;
        this.c = new d3(classLoader);
    }

    public final WindowLayoutComponent a() {
        d3 d3Var = this.c;
        d3Var.getClass();
        boolean z = false;
        z = false;
        z = false;
        z = false;
        z = false;
        z = false;
        z = false;
        z = false;
        try {
            d3Var.a.loadClass("androidx.window.extensions.WindowExtensionsProvider").getClass();
            if (dh.m("WindowExtensionsProvider#getWindowExtensions is not valid", new je(0, d3Var)) && dh.m("WindowExtensions#getWindowLayoutComponent is not valid", new ke(this, 3)) && dh.m("FoldingFeature class is not valid", new ke(this, z ? 1 : 0))) {
                int a = x5.a();
                if (a == 1) {
                    z = b();
                } else {
                    int i = 2;
                    if (2 <= a && a <= Integer.MAX_VALUE && b()) {
                        if (dh.m("WindowLayoutComponent#addWindowLayoutInfoListener(" + Context.class.getName() + ", androidx.window.extensions.core.util.function.Consumer) is not valid", new ke(this, i))) {
                            z = true;
                        }
                    }
                }
            }
        } catch (ClassNotFoundException | NoClassDefFoundError unused) {
        }
        if (!z) {
            return null;
        }
        try {
            return WindowExtensionsProvider.getWindowExtensions().getWindowLayoutComponent();
        } catch (UnsupportedOperationException unused2) {
            return null;
        }
    }

    public final boolean b() {
        return dh.m("WindowLayoutComponent#addWindowLayoutInfoListener(" + Activity.class.getName() + ", java.util.function.Consumer) is not valid", new ke(this, 1));
    }
}
