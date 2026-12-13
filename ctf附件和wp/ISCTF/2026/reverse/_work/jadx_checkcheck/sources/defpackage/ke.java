package defpackage;

import android.app.Activity;
import android.content.Context;
import android.graphics.Rect;
import androidx.window.extensions.core.util.function.Consumer;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ke extends sa implements c8 {
    public final /* synthetic */ int d;
    public final /* synthetic */ le e;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public /* synthetic */ ke(le leVar, int i) {
        super(0);
        this.d = i;
        this.e = leVar;
    }

    @Override // defpackage.c8
    public final Object a() {
        int i = this.d;
        Class<?> cls = null;
        boolean z = false;
        le leVar = this.e;
        switch (i) {
            case 0:
                Class<?> loadClass = leVar.a.loadClass("androidx.window.extensions.layout.FoldingFeature");
                loadClass.getClass();
                Method method = loadClass.getMethod("getBounds", null);
                Method method2 = loadClass.getMethod("getType", null);
                Method method3 = loadClass.getMethod("getState", null);
                method.getClass();
                if (dh.f(method, wd.a(Rect.class)) && Modifier.isPublic(method.getModifiers())) {
                    method2.getClass();
                    Class cls2 = Integer.TYPE;
                    if (dh.f(method2, wd.a(cls2)) && Modifier.isPublic(method2.getModifiers())) {
                        method3.getClass();
                        if (dh.f(method3, wd.a(cls2)) && Modifier.isPublic(method3.getModifiers())) {
                            z = true;
                        }
                    }
                }
                return Boolean.valueOf(z);
            case 1:
                try {
                    Class<?> loadClass2 = leVar.b.a.loadClass("java.util.function.Consumer");
                    loadClass2.getClass();
                    cls = loadClass2;
                } catch (ClassNotFoundException unused) {
                }
                if (cls == null) {
                    return Boolean.FALSE;
                }
                Class<?> loadClass3 = leVar.a.loadClass("androidx.window.extensions.layout.WindowLayoutComponent");
                loadClass3.getClass();
                Method method4 = loadClass3.getMethod("addWindowLayoutInfoListener", Activity.class, cls);
                Method method5 = loadClass3.getMethod("removeWindowLayoutInfoListener", cls);
                method4.getClass();
                if (Modifier.isPublic(method4.getModifiers())) {
                    method5.getClass();
                    if (Modifier.isPublic(method5.getModifiers())) {
                        z = true;
                    }
                }
                return Boolean.valueOf(z);
            case 2:
                Class<?> loadClass4 = leVar.a.loadClass("androidx.window.extensions.layout.WindowLayoutComponent");
                loadClass4.getClass();
                Method method6 = loadClass4.getMethod("addWindowLayoutInfoListener", Context.class, Consumer.class);
                Method method7 = loadClass4.getMethod("removeWindowLayoutInfoListener", Consumer.class);
                method6.getClass();
                if (Modifier.isPublic(method6.getModifiers())) {
                    method7.getClass();
                    if (Modifier.isPublic(method7.getModifiers())) {
                        z = true;
                    }
                }
                return Boolean.valueOf(z);
            default:
                Class<?> loadClass5 = leVar.c.a.loadClass("androidx.window.extensions.WindowExtensions");
                loadClass5.getClass();
                Method method8 = loadClass5.getMethod("getWindowLayoutComponent", null);
                Class<?> loadClass6 = leVar.a.loadClass("androidx.window.extensions.layout.WindowLayoutComponent");
                loadClass6.getClass();
                method8.getClass();
                if (Modifier.isPublic(method8.getModifiers()) && method8.getReturnType().equals(loadClass6)) {
                    z = true;
                }
                return Boolean.valueOf(z);
        }
    }
}
