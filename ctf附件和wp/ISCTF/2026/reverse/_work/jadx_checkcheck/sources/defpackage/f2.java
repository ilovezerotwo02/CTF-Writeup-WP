package defpackage;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class f2 implements d2 {
    public static final Map b;
    public final Class a;

    static {
        Map map;
        List asList = Arrays.asList(c8.class, n8.class, r8.class, j1.class, s8.class, t8.class, u8.class, v8.class, w8.class, x8.class, d8.class, e8.class, f8.class, g8.class, h8.class, i8.class, j8.class, k8.class, l8.class, m8.class, o8.class, p8.class, q8.class);
        asList.getClass();
        ArrayList arrayList = new ArrayList(asList.size());
        int i = 0;
        int i2 = 0;
        for (Object obj : asList) {
            int i3 = i2 + 1;
            if (i2 < 0) {
                throw new ArithmeticException("Index overflow has happened.");
            }
            arrayList.add(new gc((Class) obj, Integer.valueOf(i2)));
            i2 = i3;
        }
        int size = arrayList.size();
        if (size == 0) {
            map = e5.c;
        } else if (size != 1) {
            int size2 = arrayList.size();
            if (size2 >= 0) {
                size2 = size2 < 3 ? size2 + 1 : size2 < 1073741824 ? (int) ((size2 / 0.75f) + 1.0f) : Integer.MAX_VALUE;
            }
            map = new LinkedHashMap(size2);
            int size3 = arrayList.size();
            while (i < size3) {
                Object obj2 = arrayList.get(i);
                i++;
                gc gcVar = (gc) obj2;
                map.put(gcVar.c, gcVar.d);
            }
        } else {
            gc gcVar2 = (gc) arrayList.get(0);
            gcVar2.getClass();
            map = Collections.singletonMap(gcVar2.c, gcVar2.d);
            map.getClass();
        }
        b = map;
    }

    public f2(Class cls) {
        cls.getClass();
        this.a = cls;
    }

    @Override // defpackage.d2
    public final Class a() {
        return this.a;
    }

    public final String b() {
        String l;
        Class cls = this.a;
        cls.getClass();
        String str = null;
        if (cls.isAnonymousClass()) {
            return null;
        }
        if (!cls.isLocalClass()) {
            if (!cls.isArray()) {
                String l2 = g4.l(cls.getName());
                return l2 == null ? cls.getSimpleName() : l2;
            }
            Class<?> componentType = cls.getComponentType();
            if (componentType.isPrimitive() && (l = g4.l(componentType.getName())) != null) {
                str = l.concat("Array");
            }
            return str == null ? "Array" : str;
        }
        String simpleName = cls.getSimpleName();
        Method enclosingMethod = cls.getEnclosingMethod();
        if (enclosingMethod != null) {
            return eg.p(simpleName, enclosingMethod.getName() + '$');
        }
        Constructor<?> enclosingConstructor = cls.getEnclosingConstructor();
        if (enclosingConstructor == null) {
            int indexOf = simpleName.indexOf(36, 0);
            return indexOf == -1 ? simpleName : simpleName.substring(indexOf + 1, simpleName.length());
        }
        return eg.p(simpleName, enclosingConstructor.getName() + '$');
    }

    public final boolean equals(Object obj) {
        return (obj instanceof f2) && zi.f(this).equals(zi.f((f2) obj));
    }

    public final int hashCode() {
        return zi.f(this).hashCode();
    }

    public final String toString() {
        return this.a.toString() + " (Kotlin reflection is not available)";
    }
}
