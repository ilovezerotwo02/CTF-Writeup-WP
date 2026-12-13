package defpackage;

import java.util.Collection;
import java.util.ConcurrentModificationException;
import java.util.Map;
import java.util.Set;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class v0 implements Map {
    public static Object[] g;
    public static int h;
    public static Object[] i;
    public static int j;
    public int[] c = p9.b;
    public Object[] d = p9.c;
    public int e = 0;
    public g0 f;

    public static int b(int[] iArr, int i2, int i3) {
        int i4 = i2 - 1;
        int i5 = 0;
        while (i5 <= i4) {
            int i6 = (i5 + i4) >>> 1;
            try {
                int i7 = iArr[i6];
                if (i7 < i3) {
                    i5 = i6 + 1;
                } else {
                    if (i7 <= i3) {
                        return i6;
                    }
                    i4 = i6 - 1;
                }
            } catch (ArrayIndexOutOfBoundsException unused) {
                throw new ConcurrentModificationException();
            }
        }
        return ~i5;
    }

    public static void c(int[] iArr, Object[] objArr, int i2) {
        if (iArr.length == 8) {
            synchronized (v0.class) {
                try {
                    if (j < 10) {
                        objArr[0] = i;
                        objArr[1] = iArr;
                        for (int i3 = (i2 << 1) - 1; i3 >= 2; i3--) {
                            objArr[i3] = null;
                        }
                        i = objArr;
                        j++;
                    }
                } finally {
                }
            }
            return;
        }
        if (iArr.length == 4) {
            synchronized (v0.class) {
                try {
                    if (h < 10) {
                        objArr[0] = g;
                        objArr[1] = iArr;
                        for (int i4 = (i2 << 1) - 1; i4 >= 2; i4--) {
                            objArr[i4] = null;
                        }
                        g = objArr;
                        h++;
                    }
                } finally {
                }
            }
        }
    }

    public final void a(int i2) {
        if (i2 == 8) {
            synchronized (v0.class) {
                try {
                    Object[] objArr = i;
                    if (objArr != null) {
                        this.d = objArr;
                        i = (Object[]) objArr[0];
                        this.c = (int[]) objArr[1];
                        objArr[1] = null;
                        objArr[0] = null;
                        j--;
                        return;
                    }
                } finally {
                }
            }
        } else if (i2 == 4) {
            synchronized (v0.class) {
                try {
                    Object[] objArr2 = g;
                    if (objArr2 != null) {
                        this.d = objArr2;
                        g = (Object[]) objArr2[0];
                        this.c = (int[]) objArr2[1];
                        objArr2[1] = null;
                        objArr2[0] = null;
                        h--;
                        return;
                    }
                } finally {
                }
            }
        }
        this.c = new int[i2];
        this.d = new Object[i2 << 1];
    }

    @Override // java.util.Map
    public final void clear() {
        int i2 = this.e;
        if (i2 > 0) {
            int[] iArr = this.c;
            Object[] objArr = this.d;
            this.c = p9.b;
            this.d = p9.c;
            this.e = 0;
            c(iArr, objArr, i2);
        }
        if (this.e > 0) {
            throw new ConcurrentModificationException();
        }
    }

    @Override // java.util.Map
    public final boolean containsKey(Object obj) {
        return e(obj) >= 0;
    }

    @Override // java.util.Map
    public final boolean containsValue(Object obj) {
        return g(obj) >= 0;
    }

    public final int d(int i2, Object obj) {
        int i3 = this.e;
        if (i3 == 0) {
            return -1;
        }
        int b = b(this.c, i3, i2);
        if (b < 0 || obj.equals(this.d[b << 1])) {
            return b;
        }
        int i4 = b + 1;
        while (i4 < i3 && this.c[i4] == i2) {
            if (obj.equals(this.d[i4 << 1])) {
                return i4;
            }
            i4++;
        }
        for (int i5 = b - 1; i5 >= 0 && this.c[i5] == i2; i5--) {
            if (obj.equals(this.d[i5 << 1])) {
                return i5;
            }
        }
        return ~i4;
    }

    public final int e(Object obj) {
        return obj == null ? f() : d(obj.hashCode(), obj);
    }

    @Override // java.util.Map
    public final Set entrySet() {
        if (this.f == null) {
            this.f = new g0(this);
        }
        g0 g0Var = this.f;
        if (((qb) g0Var.a) == null) {
            g0Var.a = new qb(g0Var, 0);
        }
        return (qb) g0Var.a;
    }

    @Override // java.util.Map
    public final boolean equals(Object obj) {
        int i2;
        int i3;
        if (this == obj) {
            return true;
        }
        if (obj instanceof v0) {
            v0 v0Var = (v0) obj;
            if (this.e == v0Var.e) {
                for (0; i3 < this.e; i3 + 1) {
                    Object[] objArr = this.d;
                    int i4 = i3 << 1;
                    Object obj2 = objArr[i4];
                    Object obj3 = objArr[i4 + 1];
                    Object orDefault = v0Var.getOrDefault(obj2, null);
                    if (obj3 == null) {
                        i3 = (orDefault == null && v0Var.containsKey(obj2)) ? i3 + 1 : 0;
                    } else if (obj3.equals(orDefault)) {
                    }
                }
                return true;
            }
            return false;
        }
        if (obj instanceof Map) {
            Map map = (Map) obj;
            if (this.e == map.size()) {
                for (0; i2 < this.e; i2 + 1) {
                    Object[] objArr2 = this.d;
                    int i5 = i2 << 1;
                    Object obj4 = objArr2[i5];
                    Object obj5 = objArr2[i5 + 1];
                    Object obj6 = map.get(obj4);
                    if (obj5 == null) {
                        i2 = (obj6 == null && map.containsKey(obj4)) ? i2 + 1 : 0;
                    } else if (obj5.equals(obj6)) {
                    }
                }
                return true;
            }
        }
        return false;
        return false;
    }

    public final int f() {
        int i2 = this.e;
        if (i2 == 0) {
            return -1;
        }
        int b = b(this.c, i2, 0);
        if (b < 0 || this.d[b << 1] == null) {
            return b;
        }
        int i3 = b + 1;
        while (i3 < i2 && this.c[i3] == 0) {
            if (this.d[i3 << 1] == null) {
                return i3;
            }
            i3++;
        }
        for (int i4 = b - 1; i4 >= 0 && this.c[i4] == 0; i4--) {
            if (this.d[i4 << 1] == null) {
                return i4;
            }
        }
        return ~i3;
    }

    public final int g(Object obj) {
        int i2 = this.e * 2;
        Object[] objArr = this.d;
        if (obj == null) {
            for (int i3 = 1; i3 < i2; i3 += 2) {
                if (objArr[i3] == null) {
                    return i3 >> 1;
                }
            }
            return -1;
        }
        for (int i4 = 1; i4 < i2; i4 += 2) {
            if (obj.equals(objArr[i4])) {
                return i4 >> 1;
            }
        }
        return -1;
    }

    @Override // java.util.Map
    public final Object get(Object obj) {
        return getOrDefault(obj, null);
    }

    @Override // java.util.Map
    public final Object getOrDefault(Object obj, Object obj2) {
        int e = e(obj);
        return e >= 0 ? this.d[(e << 1) + 1] : obj2;
    }

    public final Object h(int i2) {
        Object[] objArr = this.d;
        int i3 = i2 << 1;
        Object obj = objArr[i3 + 1];
        int i4 = this.e;
        int[] iArr = this.c;
        int i5 = 0;
        if (i4 <= 1) {
            c(iArr, objArr, i4);
            this.c = p9.b;
            this.d = p9.c;
        } else {
            int i6 = i4 - 1;
            if (iArr.length <= 8 || i4 >= iArr.length / 3) {
                if (i2 < i6) {
                    int i7 = i2 + 1;
                    int i8 = i6 - i2;
                    System.arraycopy(iArr, i7, iArr, i2, i8);
                    Object[] objArr2 = this.d;
                    System.arraycopy(objArr2, i7 << 1, objArr2, i3, i8 << 1);
                }
                Object[] objArr3 = this.d;
                int i9 = i6 << 1;
                objArr3[i9] = null;
                objArr3[i9 + 1] = null;
            } else {
                a(i4 > 8 ? i4 + (i4 >> 1) : 8);
                if (i4 != this.e) {
                    throw new ConcurrentModificationException();
                }
                if (i2 > 0) {
                    System.arraycopy(iArr, 0, this.c, 0, i2);
                    System.arraycopy(objArr, 0, this.d, 0, i3);
                }
                if (i2 < i6) {
                    int i10 = i2 + 1;
                    int i11 = i6 - i2;
                    System.arraycopy(iArr, i10, this.c, i2, i11);
                    System.arraycopy(objArr, i10 << 1, this.d, i3, i11 << 1);
                }
            }
            i5 = i6;
        }
        if (i4 != this.e) {
            throw new ConcurrentModificationException();
        }
        this.e = i5;
        return obj;
    }

    @Override // java.util.Map
    public final int hashCode() {
        int[] iArr = this.c;
        Object[] objArr = this.d;
        int i2 = this.e;
        int i3 = 1;
        int i4 = 0;
        int i5 = 0;
        while (i4 < i2) {
            Object obj = objArr[i3];
            i5 += (obj == null ? 0 : obj.hashCode()) ^ iArr[i4];
            i4++;
            i3 += 2;
        }
        return i5;
    }

    @Override // java.util.Map
    public final boolean isEmpty() {
        return this.e <= 0;
    }

    @Override // java.util.Map
    public final Set keySet() {
        if (this.f == null) {
            this.f = new g0(this);
        }
        g0 g0Var = this.f;
        if (((qb) g0Var.b) == null) {
            g0Var.b = new qb(g0Var, 1);
        }
        return (qb) g0Var.b;
    }

    @Override // java.util.Map
    public final Object put(Object obj, Object obj2) {
        int i2;
        int d;
        int i3 = this.e;
        if (obj == null) {
            d = f();
            i2 = 0;
        } else {
            int hashCode = obj.hashCode();
            i2 = hashCode;
            d = d(hashCode, obj);
        }
        if (d >= 0) {
            int i4 = (d << 1) + 1;
            Object[] objArr = this.d;
            Object obj3 = objArr[i4];
            objArr[i4] = obj2;
            return obj3;
        }
        int i5 = ~d;
        int[] iArr = this.c;
        if (i3 >= iArr.length) {
            int i6 = 8;
            if (i3 >= 8) {
                i6 = (i3 >> 1) + i3;
            } else if (i3 < 4) {
                i6 = 4;
            }
            Object[] objArr2 = this.d;
            a(i6);
            if (i3 != this.e) {
                throw new ConcurrentModificationException();
            }
            int[] iArr2 = this.c;
            if (iArr2.length > 0) {
                System.arraycopy(iArr, 0, iArr2, 0, iArr.length);
                System.arraycopy(objArr2, 0, this.d, 0, objArr2.length);
            }
            c(iArr, objArr2, i3);
        }
        if (i5 < i3) {
            int[] iArr3 = this.c;
            int i7 = i5 + 1;
            System.arraycopy(iArr3, i5, iArr3, i7, i3 - i5);
            Object[] objArr3 = this.d;
            System.arraycopy(objArr3, i5 << 1, objArr3, i7 << 1, (this.e - i5) << 1);
        }
        int i8 = this.e;
        if (i3 == i8) {
            int[] iArr4 = this.c;
            if (i5 < iArr4.length) {
                iArr4[i5] = i2;
                Object[] objArr4 = this.d;
                int i9 = i5 << 1;
                objArr4[i9] = obj;
                objArr4[i9 + 1] = obj2;
                this.e = i8 + 1;
                return null;
            }
        }
        throw new ConcurrentModificationException();
    }

    @Override // java.util.Map
    public final void putAll(Map map) {
        int size = map.size() + this.e;
        int i2 = this.e;
        int[] iArr = this.c;
        if (iArr.length < size) {
            Object[] objArr = this.d;
            a(size);
            if (this.e > 0) {
                System.arraycopy(iArr, 0, this.c, 0, i2);
                System.arraycopy(objArr, 0, this.d, 0, i2 << 1);
            }
            c(iArr, objArr, i2);
        }
        if (this.e != i2) {
            throw new ConcurrentModificationException();
        }
        for (Map.Entry entry : map.entrySet()) {
            put(entry.getKey(), entry.getValue());
        }
    }

    @Override // java.util.Map
    public final Object putIfAbsent(Object obj, Object obj2) {
        Object orDefault = getOrDefault(obj, null);
        return orDefault == null ? put(obj, obj2) : orDefault;
    }

    @Override // java.util.Map
    public final boolean remove(Object obj, Object obj2) {
        int e = e(obj);
        if (e < 0) {
            return false;
        }
        Object obj3 = this.d[(e << 1) + 1];
        if (obj2 != obj3 && (obj2 == null || !obj2.equals(obj3))) {
            return false;
        }
        h(e);
        return true;
    }

    @Override // java.util.Map
    public final boolean replace(Object obj, Object obj2, Object obj3) {
        int e = e(obj);
        if (e < 0) {
            return false;
        }
        int i2 = (e << 1) + 1;
        Object obj4 = this.d[i2];
        if (obj4 != obj2 && (obj2 == null || !obj2.equals(obj4))) {
            return false;
        }
        Object[] objArr = this.d;
        Object obj5 = objArr[i2];
        objArr[i2] = obj3;
        return true;
    }

    @Override // java.util.Map
    public final int size() {
        return this.e;
    }

    public final String toString() {
        if (isEmpty()) {
            return "{}";
        }
        StringBuilder sb = new StringBuilder(this.e * 28);
        sb.append('{');
        for (int i2 = 0; i2 < this.e; i2++) {
            if (i2 > 0) {
                sb.append(", ");
            }
            int i3 = i2 << 1;
            Object obj = this.d[i3];
            if (obj != this) {
                sb.append(obj);
            } else {
                sb.append("(this Map)");
            }
            sb.append('=');
            Object obj2 = this.d[i3 + 1];
            if (obj2 != this) {
                sb.append(obj2);
            } else {
                sb.append("(this Map)");
            }
        }
        sb.append('}');
        return sb.toString();
    }

    @Override // java.util.Map
    public final Collection values() {
        if (this.f == null) {
            this.f = new g0(this);
        }
        g0 g0Var = this.f;
        if (((s0) g0Var.c) == null) {
            g0Var.c = new s0(1, g0Var);
        }
        return (s0) g0Var.c;
    }

    @Override // java.util.Map
    public final Object remove(Object obj) {
        int e = e(obj);
        if (e >= 0) {
            return h(e);
        }
        return null;
    }

    @Override // java.util.Map
    public final Object replace(Object obj, Object obj2) {
        int e = e(obj);
        if (e < 0) {
            return null;
        }
        int i2 = (e << 1) + 1;
        Object[] objArr = this.d;
        Object obj3 = objArr[i2];
        objArr[i2] = obj2;
        return obj3;
    }
}
