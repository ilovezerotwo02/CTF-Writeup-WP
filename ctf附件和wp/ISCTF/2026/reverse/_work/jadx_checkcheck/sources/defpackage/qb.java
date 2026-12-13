package defpackage;

import java.util.Collection;
import java.util.Iterator;
import java.util.Map;
import java.util.Set;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class qb implements Set {
    public final /* synthetic */ int c;
    public final /* synthetic */ g0 d;

    public /* synthetic */ qb(g0 g0Var, int i) {
        this.c = i;
        this.d = g0Var;
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean add(Object obj) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                throw new UnsupportedOperationException();
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean addAll(Collection collection) {
        switch (this.c) {
            case 0:
                v0 v0Var = (v0) this.d.d;
                int i = v0Var.e;
                Iterator it = collection.iterator();
                while (it.hasNext()) {
                    Map.Entry entry = (Map.Entry) it.next();
                    v0Var.put(entry.getKey(), entry.getValue());
                }
                return i != v0Var.e;
            default:
                throw new UnsupportedOperationException();
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final void clear() {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
            case 0:
                ((v0) g0Var.d).clear();
                break;
            default:
                ((v0) g0Var.d).clear();
                break;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean contains(Object obj) {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
            case 0:
                if (obj instanceof Map.Entry) {
                    Map.Entry entry = (Map.Entry) obj;
                    int e = ((v0) g0Var.d).e(entry.getKey());
                    if (e >= 0) {
                        Object b = g0Var.b(e, 1);
                        Object value = entry.getValue();
                        if (b == value || (b != null && b.equals(value))) {
                            break;
                        }
                    }
                }
                break;
            default:
                if (((v0) g0Var.d).e(obj) >= 0) {
                    break;
                }
                break;
        }
        return true;
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean containsAll(Collection collection) {
        switch (this.c) {
            case 0:
                Iterator it = collection.iterator();
                while (it.hasNext()) {
                    if (!contains(it.next())) {
                        break;
                    }
                }
                break;
            default:
                v0 v0Var = (v0) this.d.d;
                Iterator it2 = collection.iterator();
                while (it2.hasNext()) {
                    if (!v0Var.containsKey(it2.next())) {
                        break;
                    }
                }
                break;
        }
        return false;
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean equals(Object obj) {
        switch (this.c) {
        }
        return g0.d(this, obj);
    }

    @Override // java.util.Set, java.util.Collection
    public final int hashCode() {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
            case 0:
                int i2 = 0;
                for (int i3 = ((v0) g0Var.d).e - 1; i3 >= 0; i3--) {
                    Object b = g0Var.b(i3, 0);
                    Object b2 = g0Var.b(i3, 1);
                    i2 += (b == null ? 0 : b.hashCode()) ^ (b2 == null ? 0 : b2.hashCode());
                }
                return i2;
            default:
                int i4 = 0;
                for (int i5 = ((v0) g0Var.d).e - 1; i5 >= 0; i5--) {
                    Object b3 = g0Var.b(i5, 0);
                    i4 += b3 == null ? 0 : b3.hashCode();
                }
                return i4;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean isEmpty() {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
            case 0:
                if (((v0) g0Var.d).e == 0) {
                    break;
                }
                break;
            default:
                if (((v0) g0Var.d).e == 0) {
                    break;
                }
                break;
        }
        return true;
    }

    @Override // java.util.Set, java.util.Collection, java.lang.Iterable
    public final Iterator iterator() {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
            case 0:
                return new rb(g0Var);
            default:
                return new pb(g0Var, 0);
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean remove(Object obj) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                g0 g0Var = this.d;
                int e = ((v0) g0Var.d).e(obj);
                if (e < 0) {
                    return false;
                }
                g0Var.c(e);
                return true;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean removeAll(Collection collection) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                v0 v0Var = (v0) this.d.d;
                int i = v0Var.e;
                Iterator it = collection.iterator();
                while (it.hasNext()) {
                    v0Var.remove(it.next());
                }
                return i != v0Var.e;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final boolean retainAll(Collection collection) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                v0 v0Var = (v0) this.d.d;
                int i = v0Var.e;
                Iterator it = ((qb) v0Var.keySet()).iterator();
                while (it.hasNext()) {
                    if (!collection.contains(it.next())) {
                        it.remove();
                    }
                }
                return i != v0Var.e;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final int size() {
        int i = this.c;
        g0 g0Var = this.d;
        switch (i) {
        }
        return ((v0) g0Var.d).e;
    }

    @Override // java.util.Set, java.util.Collection
    public final Object[] toArray() {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                g0 g0Var = this.d;
                int i = ((v0) g0Var.d).e;
                Object[] objArr = new Object[i];
                for (int i2 = 0; i2 < i; i2++) {
                    objArr[i2] = g0Var.b(i2, 0);
                }
                return objArr;
        }
    }

    @Override // java.util.Set, java.util.Collection
    public final Object[] toArray(Object[] objArr) {
        switch (this.c) {
            case 0:
                throw new UnsupportedOperationException();
            default:
                return this.d.g(objArr, 0);
        }
    }
}
