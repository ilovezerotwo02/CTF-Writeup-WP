package defpackage;

import java.lang.reflect.Array;
import java.util.AbstractList;
import java.util.Arrays;
import java.util.Collection;
import java.util.Iterator;
import java.util.List;
import java.util.NoSuchElementException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class t0 extends AbstractList implements List {
    public static final Object[] f = new Object[0];
    public int c;
    public Object[] d = f;
    public int e;

    public final void a(int i, Collection collection) {
        Iterator it = collection.iterator();
        int length = this.d.length;
        while (i < length && it.hasNext()) {
            this.d[i] = it.next();
            i++;
        }
        int i2 = this.c;
        for (int i3 = 0; i3 < i2 && it.hasNext(); i3++) {
            this.d[i3] = it.next();
        }
        this.e = collection.size() + this.e;
    }

    @Override // java.util.AbstractList, java.util.List
    public final void add(int i, Object obj) {
        int i2;
        int i3 = this.e;
        if (i < 0 || i > i3) {
            o.e("index: ", i, ", size: ", i3);
            return;
        }
        if (i == i3) {
            addLast(obj);
            return;
        }
        if (i == 0) {
            addFirst(obj);
            return;
        }
        g();
        b(this.e + 1);
        int f2 = f(this.c + i);
        int i4 = this.e;
        if (i < ((i4 + 1) >> 1)) {
            if (f2 == 0) {
                Object[] objArr = this.d;
                objArr.getClass();
                i2 = objArr.length - 1;
            } else {
                i2 = f2 - 1;
            }
            int i5 = this.c;
            if (i5 == 0) {
                Object[] objArr2 = this.d;
                objArr2.getClass();
                i5 = objArr2.length;
            }
            int i6 = i5 - 1;
            int i7 = this.c;
            Object[] objArr3 = this.d;
            if (i2 >= i7) {
                objArr3[i6] = objArr3[i7];
                w0.I(objArr3, objArr3, i7, i7 + 1, i2 + 1);
            } else {
                w0.I(objArr3, objArr3, i7 - 1, i7, objArr3.length);
                Object[] objArr4 = this.d;
                objArr4[objArr4.length - 1] = objArr4[0];
                w0.I(objArr4, objArr4, 0, 1, i2 + 1);
            }
            this.d[i2] = obj;
            this.c = i6;
        } else {
            int f3 = f(this.c + i4);
            Object[] objArr5 = this.d;
            if (f2 < f3) {
                w0.I(objArr5, objArr5, f2 + 1, f2, f3);
            } else {
                w0.I(objArr5, objArr5, 1, 0, f3);
                Object[] objArr6 = this.d;
                objArr6[0] = objArr6[objArr6.length - 1];
                w0.I(objArr6, objArr6, f2 + 1, f2, objArr6.length - 1);
            }
            this.d[f2] = obj;
        }
        this.e++;
    }

    @Override // java.util.AbstractList, java.util.List
    public final boolean addAll(int i, Collection collection) {
        collection.getClass();
        int i2 = this.e;
        if (i < 0 || i > i2) {
            o.e("index: ", i, ", size: ", i2);
            return false;
        }
        if (collection.isEmpty()) {
            return false;
        }
        if (i == this.e) {
            return addAll(collection);
        }
        g();
        b(collection.size() + this.e);
        int f2 = f(this.c + this.e);
        int f3 = f(this.c + i);
        int size = collection.size();
        if (i >= ((this.e + 1) >> 1)) {
            int i3 = f3 + size;
            Object[] objArr = this.d;
            if (f3 < f2) {
                int i4 = size + f2;
                if (i4 <= objArr.length) {
                    w0.I(objArr, objArr, i3, f3, f2);
                } else if (i3 >= objArr.length) {
                    w0.I(objArr, objArr, i3 - objArr.length, f3, f2);
                } else {
                    int length = f2 - (i4 - objArr.length);
                    w0.I(objArr, objArr, 0, length, f2);
                    Object[] objArr2 = this.d;
                    w0.I(objArr2, objArr2, i3, f3, length);
                }
            } else {
                w0.I(objArr, objArr, size, 0, f2);
                Object[] objArr3 = this.d;
                if (i3 >= objArr3.length) {
                    w0.I(objArr3, objArr3, i3 - objArr3.length, f3, objArr3.length);
                } else {
                    w0.I(objArr3, objArr3, 0, objArr3.length - size, objArr3.length);
                    Object[] objArr4 = this.d;
                    w0.I(objArr4, objArr4, i3, f3, objArr4.length - size);
                }
            }
            a(f3, collection);
            return true;
        }
        int i5 = this.c;
        int i6 = i5 - size;
        Object[] objArr5 = this.d;
        if (f3 < i5) {
            w0.I(objArr5, objArr5, i6, i5, objArr5.length);
            Object[] objArr6 = this.d;
            if (size >= f3) {
                w0.I(objArr6, objArr6, objArr6.length - size, 0, f3);
            } else {
                w0.I(objArr6, objArr6, objArr6.length - size, 0, size);
                Object[] objArr7 = this.d;
                w0.I(objArr7, objArr7, 0, size, f3);
            }
        } else if (i6 >= 0) {
            w0.I(objArr5, objArr5, i6, i5, f3);
        } else {
            i6 += objArr5.length;
            int i7 = f3 - i5;
            int length2 = objArr5.length - i6;
            if (length2 >= i7) {
                w0.I(objArr5, objArr5, i6, i5, f3);
            } else {
                w0.I(objArr5, objArr5, i6, i5, i5 + length2);
                Object[] objArr8 = this.d;
                w0.I(objArr8, objArr8, 0, this.c + length2, f3);
            }
        }
        this.c = i6;
        a(d(f3 - size), collection);
        return true;
    }

    public final void addFirst(Object obj) {
        g();
        b(this.e + 1);
        int i = this.c;
        if (i == 0) {
            Object[] objArr = this.d;
            objArr.getClass();
            i = objArr.length;
        }
        int i2 = i - 1;
        this.c = i2;
        this.d[i2] = obj;
        this.e++;
    }

    public final void addLast(Object obj) {
        g();
        b(this.e + 1);
        this.d[f(this.c + this.e)] = obj;
        this.e++;
    }

    public final void b(int i) {
        if (i < 0) {
            o.b("Deque is too big.");
            return;
        }
        Object[] objArr = this.d;
        if (i <= objArr.length) {
            return;
        }
        if (objArr == f) {
            if (i < 10) {
                i = 10;
            }
            this.d = new Object[i];
            return;
        }
        int length = objArr.length;
        int i2 = length + (length >> 1);
        if (i2 - i < 0) {
            i2 = i;
        }
        if (i2 - 2147483639 > 0) {
            i2 = i > 2147483639 ? Integer.MAX_VALUE : 2147483639;
        }
        Object[] objArr2 = new Object[i2];
        w0.I(objArr, objArr2, 0, this.c, objArr.length);
        Object[] objArr3 = this.d;
        int length2 = objArr3.length;
        int i3 = this.c;
        w0.I(objArr3, objArr2, length2 - i3, 0, i3);
        this.c = 0;
        this.d = objArr2;
    }

    public final int c(int i) {
        this.d.getClass();
        if (i == r0.length - 1) {
            return 0;
        }
        return i + 1;
    }

    @Override // java.util.AbstractList, java.util.AbstractCollection, java.util.Collection, java.util.List
    public final void clear() {
        if (!isEmpty()) {
            g();
            e(this.c, f(this.c + this.e));
        }
        this.c = 0;
        this.e = 0;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean contains(Object obj) {
        return indexOf(obj) != -1;
    }

    public final int d(int i) {
        return i < 0 ? i + this.d.length : i;
    }

    public final void e(int i, int i2) {
        Object[] objArr = this.d;
        if (i < i2) {
            objArr.getClass();
            Arrays.fill(objArr, i, i2, (Object) null);
        } else {
            Arrays.fill(objArr, i, objArr.length, (Object) null);
            Object[] objArr2 = this.d;
            objArr2.getClass();
            Arrays.fill(objArr2, 0, i2, (Object) null);
        }
    }

    public final int f(int i) {
        Object[] objArr = this.d;
        return i >= objArr.length ? i - objArr.length : i;
    }

    public final void g() {
        ((AbstractList) this).modCount++;
    }

    @Override // java.util.AbstractList, java.util.List
    public final Object get(int i) {
        int i2 = this.e;
        if (i >= 0 && i < i2) {
            return this.d[f(this.c + i)];
        }
        o.e("index: ", i, ", size: ", i2);
        return null;
    }

    public final Object h(int i) {
        int i2 = this.e;
        if (i < 0 || i >= i2) {
            o.e("index: ", i, ", size: ", i2);
            return null;
        }
        if (i == i2 - 1) {
            return removeLast();
        }
        if (i == 0) {
            return removeFirst();
        }
        g();
        int f2 = f(this.c + i);
        Object[] objArr = this.d;
        Object obj = objArr[f2];
        int i3 = this.e;
        int i4 = i3 >> 1;
        int i5 = this.c;
        if (i < i4) {
            if (f2 >= i5) {
                w0.I(objArr, objArr, i5 + 1, i5, f2);
            } else {
                w0.I(objArr, objArr, 1, 0, f2);
                Object[] objArr2 = this.d;
                objArr2[0] = objArr2[objArr2.length - 1];
                int i6 = this.c;
                w0.I(objArr2, objArr2, i6 + 1, i6, objArr2.length - 1);
            }
            Object[] objArr3 = this.d;
            int i7 = this.c;
            objArr3[i7] = null;
            this.c = c(i7);
        } else {
            int f3 = f((i3 - 1) + i5);
            Object[] objArr4 = this.d;
            if (f2 <= f3) {
                w0.I(objArr4, objArr4, f2, f2 + 1, f3 + 1);
            } else {
                w0.I(objArr4, objArr4, f2, f2 + 1, objArr4.length);
                Object[] objArr5 = this.d;
                objArr5[objArr5.length - 1] = objArr5[0];
                w0.I(objArr5, objArr5, 0, 1, f3 + 1);
            }
            this.d[f3] = null;
        }
        this.e--;
        return obj;
    }

    @Override // java.util.AbstractList, java.util.List
    public final int indexOf(Object obj) {
        int i;
        int f2 = f(this.c + this.e);
        int i2 = this.c;
        if (i2 < f2) {
            while (i2 < f2) {
                if (p9.a(obj, this.d[i2])) {
                    i = this.c;
                } else {
                    i2++;
                }
            }
            return -1;
        }
        if (isEmpty() || (i2 = this.c) < f2) {
            return -1;
        }
        int length = this.d.length;
        while (true) {
            if (i2 >= length) {
                for (int i3 = 0; i3 < f2; i3++) {
                    if (p9.a(obj, this.d[i3])) {
                        i2 = i3 + this.d.length;
                        i = this.c;
                    }
                }
                return -1;
            }
            if (p9.a(obj, this.d[i2])) {
                i = this.c;
                break;
            }
            i2++;
        }
        return i2 - i;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean isEmpty() {
        return this.e == 0;
    }

    @Override // java.util.AbstractList, java.util.List
    public final int lastIndexOf(Object obj) {
        int length;
        int i;
        int f2 = f(this.c + this.e);
        int i2 = this.c;
        if (i2 < f2) {
            length = f2 - 1;
            if (i2 <= length) {
                while (!p9.a(obj, this.d[length])) {
                    if (length != i2) {
                        length--;
                    }
                }
                i = this.c;
                return length - i;
            }
            return -1;
        }
        if (!isEmpty() && this.c >= f2) {
            while (true) {
                f2--;
                Object[] objArr = this.d;
                if (-1 >= f2) {
                    objArr.getClass();
                    length = objArr.length - 1;
                    int i3 = this.c;
                    if (i3 <= length) {
                        while (!p9.a(obj, this.d[length])) {
                            if (length != i3) {
                                length--;
                            }
                        }
                        i = this.c;
                    }
                } else if (p9.a(obj, objArr[f2])) {
                    length = f2 + this.d.length;
                    i = this.c;
                    break;
                }
            }
            return length - i;
        }
        return -1;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean remove(Object obj) {
        int indexOf = indexOf(obj);
        if (indexOf == -1) {
            return false;
        }
        h(indexOf);
        return true;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean removeAll(Collection collection) {
        int f2;
        Object[] objArr;
        collection.getClass();
        boolean z = false;
        z = false;
        z = false;
        if (!isEmpty() && this.d.length != 0) {
            int f3 = f(this.c + this.e);
            int i = this.c;
            if (i < f3) {
                f2 = i;
                while (true) {
                    objArr = this.d;
                    if (i >= f3) {
                        break;
                    }
                    Object obj = objArr[i];
                    if (collection.contains(obj)) {
                        z = true;
                    } else {
                        this.d[f2] = obj;
                        f2++;
                    }
                    i++;
                }
                objArr.getClass();
                Arrays.fill(objArr, f2, f3, (Object) null);
            } else {
                int length = this.d.length;
                boolean z2 = false;
                int i2 = i;
                while (i < length) {
                    Object[] objArr2 = this.d;
                    Object obj2 = objArr2[i];
                    objArr2[i] = null;
                    if (collection.contains(obj2)) {
                        z2 = true;
                    } else {
                        this.d[i2] = obj2;
                        i2++;
                    }
                    i++;
                }
                f2 = f(i2);
                for (int i3 = 0; i3 < f3; i3++) {
                    Object[] objArr3 = this.d;
                    Object obj3 = objArr3[i3];
                    objArr3[i3] = null;
                    if (collection.contains(obj3)) {
                        z2 = true;
                    } else {
                        this.d[f2] = obj3;
                        f2 = c(f2);
                    }
                }
                z = z2;
            }
            if (z) {
                g();
                this.e = d(f2 - this.c);
            }
        }
        return z;
    }

    public final Object removeFirst() {
        if (isEmpty()) {
            throw new NoSuchElementException("ArrayDeque is empty.");
        }
        g();
        Object[] objArr = this.d;
        int i = this.c;
        Object obj = objArr[i];
        objArr[i] = null;
        this.c = c(i);
        this.e--;
        return obj;
    }

    public final Object removeLast() {
        if (isEmpty()) {
            throw new NoSuchElementException("ArrayDeque is empty.");
        }
        g();
        int f2 = f((size() - 1) + this.c);
        Object[] objArr = this.d;
        Object obj = objArr[f2];
        objArr[f2] = null;
        this.e--;
        return obj;
    }

    @Override // java.util.AbstractList
    public final void removeRange(int i, int i2) {
        dh.d(i, i2, this.e);
        int i3 = i2 - i;
        if (i3 == 0) {
            return;
        }
        if (i3 == this.e) {
            clear();
            return;
        }
        if (i3 == 1) {
            h(i);
            return;
        }
        g();
        int i4 = this.e - i2;
        int i5 = this.c;
        if (i < i4) {
            int f2 = f((i - 1) + i5);
            int f3 = f(this.c + (i2 - 1));
            while (i > 0) {
                int i6 = f2 + 1;
                int min = Math.min(i, Math.min(i6, f3 + 1));
                Object[] objArr = this.d;
                int i7 = f3 - min;
                int i8 = f2 - min;
                w0.I(objArr, objArr, i7 + 1, i8 + 1, i6);
                f2 = d(i8);
                f3 = d(i7);
                i -= min;
            }
            int f4 = f(this.c + i3);
            e(this.c, f4);
            this.c = f4;
        } else {
            int f5 = f(i5 + i2);
            int f6 = f(this.c + i);
            int i9 = this.e;
            while (true) {
                i9 -= i2;
                if (i9 <= 0) {
                    break;
                }
                Object[] objArr2 = this.d;
                i2 = Math.min(i9, Math.min(objArr2.length - f5, objArr2.length - f6));
                Object[] objArr3 = this.d;
                int i10 = f5 + i2;
                w0.I(objArr3, objArr3, f6, f5, i10);
                f5 = f(i10);
                f6 = f(f6 + i2);
            }
            int f7 = f(this.c + this.e);
            e(d(f7 - i3), f7);
        }
        this.e -= i3;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean retainAll(Collection collection) {
        int f2;
        Object[] objArr;
        collection.getClass();
        boolean z = false;
        z = false;
        z = false;
        if (!isEmpty() && this.d.length != 0) {
            int f3 = f(this.c + this.e);
            int i = this.c;
            if (i < f3) {
                f2 = i;
                while (true) {
                    objArr = this.d;
                    if (i >= f3) {
                        break;
                    }
                    Object obj = objArr[i];
                    if (collection.contains(obj)) {
                        this.d[f2] = obj;
                        f2++;
                    } else {
                        z = true;
                    }
                    i++;
                }
                objArr.getClass();
                Arrays.fill(objArr, f2, f3, (Object) null);
            } else {
                int length = this.d.length;
                boolean z2 = false;
                int i2 = i;
                while (i < length) {
                    Object[] objArr2 = this.d;
                    Object obj2 = objArr2[i];
                    objArr2[i] = null;
                    if (collection.contains(obj2)) {
                        this.d[i2] = obj2;
                        i2++;
                    } else {
                        z2 = true;
                    }
                    i++;
                }
                f2 = f(i2);
                for (int i3 = 0; i3 < f3; i3++) {
                    Object[] objArr3 = this.d;
                    Object obj3 = objArr3[i3];
                    objArr3[i3] = null;
                    if (collection.contains(obj3)) {
                        this.d[f2] = obj3;
                        f2 = c(f2);
                    } else {
                        z2 = true;
                    }
                }
                z = z2;
            }
            if (z) {
                g();
                this.e = d(f2 - this.c);
            }
        }
        return z;
    }

    @Override // java.util.AbstractList, java.util.List
    public final Object set(int i, Object obj) {
        int i2 = this.e;
        if (i < 0 || i >= i2) {
            o.e("index: ", i, ", size: ", i2);
            return null;
        }
        int f2 = f(this.c + i);
        Object[] objArr = this.d;
        Object obj2 = objArr[f2];
        objArr[f2] = obj;
        return obj2;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final int size() {
        return this.e;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final Object[] toArray(Object[] objArr) {
        objArr.getClass();
        int length = objArr.length;
        int i = this.e;
        if (length < i) {
            Object newInstance = Array.newInstance(objArr.getClass().getComponentType(), i);
            newInstance.getClass();
            objArr = (Object[]) newInstance;
        }
        int f2 = f(this.c + this.e);
        int i2 = this.c;
        if (i2 < f2) {
            w0.I(this.d, objArr, 0, i2, f2);
        } else if (!isEmpty()) {
            Object[] objArr2 = this.d;
            w0.I(objArr2, objArr, 0, this.c, objArr2.length);
            Object[] objArr3 = this.d;
            w0.I(objArr3, objArr, objArr3.length - this.c, 0, f2);
        }
        int i3 = this.e;
        if (i3 < objArr.length) {
            objArr[i3] = null;
        }
        return objArr;
    }

    @Override // java.util.AbstractList, java.util.List
    public final /* bridge */ Object remove(int i) {
        return h(i);
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final Object[] toArray() {
        return toArray(new Object[this.e]);
    }

    @Override // java.util.AbstractList, java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean add(Object obj) {
        addLast(obj);
        return true;
    }

    @Override // java.util.AbstractCollection, java.util.Collection, java.util.List
    public final boolean addAll(Collection collection) {
        collection.getClass();
        if (collection.isEmpty()) {
            return false;
        }
        g();
        b(collection.size() + this.e);
        a(f(this.c + this.e), collection);
        return true;
    }
}
