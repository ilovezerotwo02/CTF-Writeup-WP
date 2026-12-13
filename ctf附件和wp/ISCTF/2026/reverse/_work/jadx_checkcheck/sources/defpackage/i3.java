package defpackage;

import java.io.Serializable;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class i3 implements h3, w3, Serializable {
    public final h3 c;
    public final m3 d;
    public transient h3 e;

    public i3(h3 h3Var) {
        m3 d = h3Var != null ? h3Var.d() : null;
        this.c = h3Var;
        this.d = d;
    }

    @Override // defpackage.w3
    public final w3 b() {
        h3 h3Var = this.c;
        if (h3Var instanceof w3) {
            return (w3) h3Var;
        }
        return null;
    }

    @Override // defpackage.h3
    public final m3 d() {
        m3 m3Var = this.d;
        m3Var.getClass();
        return m3Var;
    }

    public h3 e(h3 h3Var, Object obj) {
        throw new UnsupportedOperationException("create(Any?;Continuation) has not been overridden");
    }

    /* JADX WARN: Multi-variable type inference failed */
    @Override // defpackage.h3
    public final void f(Object obj) {
        while (true) {
            i3 i3Var = this;
            h3 h3Var = i3Var.c;
            h3Var.getClass();
            try {
                obj = i3Var.i(obj);
                if (obj == v3.c) {
                    return;
                }
            } catch (Throwable th) {
                obj = new ge(th);
            }
            h3 h3Var2 = i3Var.e;
            if (h3Var2 != null && h3Var2 != i3Var) {
                m3 m3Var = i3Var.d;
                m3Var.getClass();
                k3 a = m3Var.a(n0.e);
                a.getClass();
                s4 s4Var = (s4) h3Var2;
                AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = s4.j;
                while (atomicReferenceFieldUpdater.get(s4Var) == dh.c) {
                }
                Object obj2 = atomicReferenceFieldUpdater.get(s4Var);
                s1 s1Var = obj2 instanceof s1 ? (s1) obj2 : null;
                if (s1Var != null) {
                    s1Var.n();
                }
            }
            i3Var.e = s2.c;
            if (!(h3Var instanceof i3)) {
                h3Var.f(obj);
                return;
            }
            this = h3Var;
        }
    }

    public abstract Object i(Object obj);

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r4v10, types: [java.lang.Object] */
    /* JADX WARN: Type inference failed for: r4v3, types: [java.lang.StackTraceElement] */
    public String toString() {
        int i;
        String str;
        Method method;
        Object invoke;
        Method method2;
        Object invoke2;
        StringBuilder sb = new StringBuilder("Continuation at ");
        f4 f4Var = (f4) getClass().getAnnotation(f4.class);
        String str2 = null;
        if (f4Var != null && f4Var.v() >= 1) {
            try {
                Field declaredField = getClass().getDeclaredField("label");
                declaredField.setAccessible(true);
                Object obj = declaredField.get(this);
                Integer num = obj instanceof Integer ? (Integer) obj : null;
                i = (num != null ? num.intValue() : 0) - 1;
            } catch (Exception unused) {
                i = -1;
            }
            int i2 = i >= 0 ? f4Var.l()[i] : -1;
            q0 q0Var = dh.d;
            q0 q0Var2 = dh.e;
            if (q0Var2 == null) {
                try {
                    q0 q0Var3 = new q0(Class.class.getDeclaredMethod("getModule", null), getClass().getClassLoader().loadClass("java.lang.Module").getDeclaredMethod("getDescriptor", null), getClass().getClassLoader().loadClass("java.lang.module.ModuleDescriptor").getDeclaredMethod("name", null));
                    dh.e = q0Var3;
                    q0Var2 = q0Var3;
                } catch (Exception unused2) {
                    dh.e = q0Var;
                    q0Var2 = q0Var;
                }
            }
            if (q0Var2 != q0Var && (method = (Method) q0Var2.a) != null && (invoke = method.invoke(getClass(), null)) != null && (method2 = (Method) q0Var2.b) != null && (invoke2 = method2.invoke(invoke, null)) != null) {
                Method method3 = (Method) q0Var2.c;
                String invoke3 = method3 != null ? method3.invoke(invoke2, null) : null;
                if (invoke3 instanceof String) {
                    str2 = invoke3;
                }
            }
            if (str2 == null) {
                str = f4Var.c();
            } else {
                str = str2 + '/' + f4Var.c();
            }
            str2 = new StackTraceElement(str, f4Var.m(), f4Var.f(), i2);
        }
        if (str2 == null) {
            str2 = getClass().getName();
        }
        sb.append((Object) str2);
        return sb.toString();
    }
}
