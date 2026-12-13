package defpackage;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.util.Map;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class b3 implements InvocationHandler {
    public final f2 a;
    public final u5 b;

    public b3(f2 f2Var, u5 u5Var) {
        this.a = f2Var;
        this.b = u5Var;
    }

    /* JADX WARN: Multi-variable type inference failed */
    @Override // java.lang.reflect.InvocationHandler
    public final Object invoke(Object obj, Method method, Object[] objArr) {
        boolean isInstance;
        String a;
        obj.getClass();
        method.getClass();
        boolean a2 = p9.a(method.getName(), "accept");
        u5 u5Var = this.b;
        r2 = null;
        r2 = null;
        r2 = null;
        String str = null;
        if (!a2 || objArr == null || objArr.length != 1) {
            if ((p9.a(method.getName(), "equals") && method.getReturnType().equals(Boolean.TYPE) && objArr != null && objArr.length == 1) == true) {
                return Boolean.valueOf(obj == (objArr != null ? objArr[0] : null));
            }
            if ((p9.a(method.getName(), "hashCode") && method.getReturnType().equals(Integer.TYPE) && objArr == null) == true) {
                return Integer.valueOf(u5Var.hashCode());
            }
            if (p9.a(method.getName(), "toString") && method.getReturnType().equals(String.class) && objArr == null) {
                r3 = true;
            }
            if (r3) {
                return u5Var.toString();
            }
            throw new UnsupportedOperationException("Unexpected method call object:" + obj + ", method: " + method + ", args: " + objArr);
        }
        Object obj2 = objArr[0];
        Class cls = this.a.a;
        cls.getClass();
        Map map = f2.b;
        map.getClass();
        Integer num = (Integer) map.get(cls);
        if (num != null) {
            isInstance = dh.j(num.intValue(), obj2);
        } else {
            isInstance = (cls.isPrimitive() ? zi.f(wd.a(cls)) : cls).isInstance(obj2);
        }
        if (isInstance) {
            obj2.getClass();
            u5Var.h(obj2);
            return gh.a;
        }
        StringBuilder sb = new StringBuilder("Value cannot be cast to ");
        if (!cls.isAnonymousClass() && !cls.isLocalClass()) {
            if (cls.isArray()) {
                Class<?> componentType = cls.getComponentType();
                if (componentType.isPrimitive() && (a = g4.a(componentType.getName())) != null) {
                    str = a.concat("Array");
                }
                if (str == null) {
                    str = "kotlin.Array";
                }
            } else {
                str = g4.a(cls.getName());
                if (str == null) {
                    str = cls.getCanonicalName();
                }
            }
        }
        sb.append(str);
        throw new ClassCastException(sb.toString());
    }
}
