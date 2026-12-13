package defpackage;

import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.math.BigInteger;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class je extends sa implements c8 {
    public final /* synthetic */ int d;
    public final /* synthetic */ Object e;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public /* synthetic */ je(int i, Object obj) {
        super(0);
        this.d = i;
        this.e = obj;
    }

    @Override // defpackage.c8
    public final Object a() {
        int i = this.d;
        Object obj = this.e;
        switch (i) {
            case 0:
                d3 d3Var = (d3) obj;
                Class<?> loadClass = d3Var.a.loadClass("androidx.window.extensions.WindowExtensionsProvider");
                loadClass.getClass();
                Method declaredMethod = loadClass.getDeclaredMethod("getWindowExtensions", null);
                Class<?> loadClass2 = d3Var.a.loadClass("androidx.window.extensions.WindowExtensions");
                loadClass2.getClass();
                declaredMethod.getClass();
                return Boolean.valueOf(declaredMethod.getReturnType().equals(loadClass2) && Modifier.isPublic(declaredMethod.getModifiers()));
            default:
                jh jhVar = (jh) obj;
                return BigInteger.valueOf(jhVar.c).shiftLeft(32).or(BigInteger.valueOf(jhVar.d)).shiftLeft(32).or(BigInteger.valueOf(jhVar.e));
        }
    }
}
