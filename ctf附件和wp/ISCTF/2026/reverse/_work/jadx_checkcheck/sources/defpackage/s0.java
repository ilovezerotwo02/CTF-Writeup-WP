package defpackage;

import java.util.Arrays;
import java.util.Collection;
import java.util.Iterator;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class s0 implements Collection {
    public final /* synthetic */ int c;
    public final Object d;

    public /* synthetic */ s0(int i, Object obj) {
        this.c = i;
        this.d = obj;
    }

    @Override // java.util.Collection
    public final boolean add(Object obj) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                throw new UnsupportedOperationException();
        }
    }

    @Override // java.util.Collection
    public final boolean addAll(Collection collection) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                throw new UnsupportedOperationException();
        }
    }

    @Override // java.util.Collection
    public final void clear() {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                ((v0) ((g0) this.d).d).clear();
                return;
        }
    }

    @Override // java.util.Collection
    public final boolean contains(Object obj) {
        int i;
        int i2 = this.c;
        Object obj2 = this.d;
        switch (i2) {
            case 0:
                Object[] objArr = (Object[]) obj2;
                if (obj == null) {
                    int length = objArr.length;
                    i = 0;
                    while (i < length) {
                        if (objArr[i] != null) {
                            i++;
                        }
                    }
                    i = -1;
                } else {
                    int length2 = objArr.length;
                    for (int i3 = 0; i3 < length2; i3++) {
                        if (obj.equals(objArr[i3])) {
                            i = i3;
                        }
                    }
                    i = -1;
                }
                if (i >= 0) {
                    break;
                }
                break;
            default:
                if (((v0) ((g0) obj2).d).g(obj) >= 0) {
                    break;
                }
                break;
        }
        return true;
    }

    @Override // java.util.Collection
    public final boolean containsAll(Collection collection) {
        switch (this.c) {
            case 0:
                collection.getClass();
                if (!collection.isEmpty()) {
                    Iterator it = collection.iterator();
                    while (it.hasNext()) {
                        if (!contains(it.next())) {
                            break;
                        }
                    }
                    break;
                }
                break;
            default:
                Iterator it2 = collection.iterator();
                while (it2.hasNext()) {
                    if (!contains(it2.next())) {
                        break;
                    }
                }
                break;
        }
        return false;
    }

    @Override // java.util.Collection
    public final boolean isEmpty() {
        int i = this.c;
        Object obj = this.d;
        switch (i) {
            case 0:
                if (((Object[]) obj).length == 0) {
                    break;
                }
                break;
            default:
                if (((v0) ((g0) obj).d).e == 0) {
                    break;
                }
                break;
        }
        return true;
    }

    @Override // java.util.Collection, java.lang.Iterable
    public final Iterator iterator() {
        int i = this.c;
        Object obj = this.d;
        switch (i) {
            case 0:
                return new u0((Object[]) obj);
            default:
                return new pb((g0) obj, 1);
        }
    }

    @Override // java.util.Collection
    public final boolean remove(Object obj) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                g0 g0Var = (g0) this.d;
                int g = ((v0) g0Var.d).g(obj);
                if (g < 0) {
                    return false;
                }
                g0Var.c(g);
                return true;
        }
    }

    @Override // java.util.Collection
    public final boolean removeAll(Collection collection) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                g0 g0Var = (g0) this.d;
                int i = ((v0) g0Var.d).e;
                int i2 = 0;
                boolean z = false;
                while (i2 < i) {
                    if (collection.contains(g0Var.b(i2, 1))) {
                        g0Var.c(i2);
                        i2--;
                        i--;
                        z = true;
                    }
                    i2++;
                }
                return z;
        }
    }

    @Override // java.util.Collection
    public final boolean retainAll(Collection collection) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException("Operation is not supported for read-only collection");
            default:
                g0 g0Var = (g0) this.d;
                int i = ((v0) g0Var.d).e;
                int i2 = 0;
                boolean z = false;
                while (i2 < i) {
                    if (!collection.contains(g0Var.b(i2, 1))) {
                        g0Var.c(i2);
                        i2--;
                        i--;
                        z = true;
                    }
                    i2++;
                }
                return z;
        }
    }

    @Override // java.util.Collection
    public final int size() {
        int i = this.c;
        Object obj = this.d;
        switch (i) {
            case 0:
                return ((Object[]) obj).length;
            default:
                return ((v0) ((g0) obj).d).e;
        }
    }

    @Override // java.util.Collection
    public final Object[] toArray() {
        int i = this.c;
        Object obj = this.d;
        switch (i) {
            case 0:
                Object[] objArr = (Object[]) obj;
                if (objArr.getClass().equals(Object[].class)) {
                    return objArr;
                }
                Object[] copyOf = Arrays.copyOf(objArr, objArr.length, Object[].class);
                copyOf.getClass();
                return copyOf;
            default:
                g0 g0Var = (g0) obj;
                int i2 = ((v0) g0Var.d).e;
                Object[] objArr2 = new Object[i2];
                for (int i3 = 0; i3 < i2; i3++) {
                    objArr2[i3] = g0Var.b(i3, 1);
                }
                return objArr2;
        }
    }

    @Override // java.util.Collection
    public final Object[] toArray(Object[] objArr) {
        switch (this.c) {
            case 0:
                objArr.getClass();
                return zi.t(this, objArr);
            default:
                return ((g0) this.d).g(objArr, 1);
        }
    }
}
