package defpackage;

import androidx.window.extensions.layout.WindowLayoutComponent;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class xh extends sa implements c8 {
    public static final xh d = new xh(0);

    @Override // defpackage.c8
    public final Object a() {
        WindowLayoutComponent a;
        try {
            ClassLoader classLoader = zh.class.getClassLoader();
            le leVar = classLoader != null ? new le(classLoader, new d3(classLoader)) : null;
            if (leVar == null || (a = leVar.a()) == null) {
                return null;
            }
            classLoader.getClass();
            d3 d3Var = new d3(classLoader);
            int a2 = x5.a();
            return a2 >= 2 ? new w5(a) : a2 == 1 ? new v5(a, d3Var) : new t5();
        } catch (Throwable unused) {
            yh yhVar = yh.a;
            return null;
        }
    }
}
