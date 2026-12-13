package defpackage;

import java.util.concurrent.atomic.AtomicLongFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class nb {
    public static final AtomicReferenceFieldUpdater e = AtomicReferenceFieldUpdater.newUpdater(nb.class, Object.class, "_next");
    public static final AtomicLongFieldUpdater f = AtomicLongFieldUpdater.newUpdater(nb.class, "_state");
    public static final b8 g = new b8("REMOVE_FROZEN", 3);
    private volatile Object _next;
    private volatile long _state;
    public final int a;
    public final boolean b;
    public final int c;
    public final AtomicReferenceArray d;

    public nb(int i, boolean z) {
        this.a = i;
        this.b = z;
        int i2 = i - 1;
        this.c = i2;
        this.d = new AtomicReferenceArray(i);
        if (i2 > 1073741823) {
            o.b("Check failed.");
            throw null;
        }
        if ((i & i2) == 0) {
            return;
        }
        o.b("Check failed.");
        throw null;
    }

    public final int a(Object obj) {
        while (true) {
            AtomicLongFieldUpdater atomicLongFieldUpdater = f;
            long j = atomicLongFieldUpdater.get(this);
            if ((3458764513820540928L & j) != 0) {
                return (2305843009213693952L & j) != 0 ? 2 : 1;
            }
            int i = (int) (1073741823 & j);
            int i2 = (int) ((1152921503533105152L & j) >> 30);
            int i3 = this.c;
            if (((i2 + 2) & i3) == (i & i3)) {
                return 1;
            }
            boolean z = this.b;
            AtomicReferenceArray atomicReferenceArray = this.d;
            if (z || atomicReferenceArray.get(i2 & i3) == null) {
                nb nbVar = this;
                if (f.compareAndSet(nbVar, j, ((-1152921503533105153L) & j) | (((i2 + 1) & 1073741823) << 30))) {
                    atomicReferenceArray.set(i2 & i3, obj);
                    nb nbVar2 = nbVar;
                    while ((atomicLongFieldUpdater.get(nbVar2) & 1152921504606846976L) != 0) {
                        nbVar2 = nbVar2.c();
                        AtomicReferenceArray atomicReferenceArray2 = nbVar2.d;
                        int i4 = nbVar2.c & i2;
                        Object obj2 = atomicReferenceArray2.get(i4);
                        if ((obj2 instanceof mb) && ((mb) obj2).a == i2) {
                            atomicReferenceArray2.set(i4, obj);
                        } else {
                            nbVar2 = null;
                        }
                        if (nbVar2 == null) {
                            return 0;
                        }
                    }
                    return 0;
                }
                this = nbVar;
            } else {
                int i5 = this.a;
                if (i5 < 1024 || ((i2 - i) & 1073741823) > (i5 >> 1)) {
                    return 1;
                }
            }
        }
    }

    public final boolean b() {
        while (true) {
            AtomicLongFieldUpdater atomicLongFieldUpdater = f;
            long j = atomicLongFieldUpdater.get(this);
            if ((j & 2305843009213693952L) != 0) {
                return true;
            }
            if ((1152921504606846976L & j) != 0) {
                return false;
            }
            nb nbVar = this;
            if (atomicLongFieldUpdater.compareAndSet(nbVar, j, 2305843009213693952L | j)) {
                return true;
            }
            this = nbVar;
        }
    }

    public final nb c() {
        AtomicLongFieldUpdater atomicLongFieldUpdater;
        long j;
        nb nbVar;
        while (true) {
            atomicLongFieldUpdater = f;
            j = atomicLongFieldUpdater.get(this);
            if ((j & 1152921504606846976L) != 0) {
                nbVar = this;
                break;
            }
            long j2 = 1152921504606846976L | j;
            nbVar = this;
            if (atomicLongFieldUpdater.compareAndSet(nbVar, j, j2)) {
                j = j2;
                break;
            }
            this = nbVar;
        }
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = e;
            nb nbVar2 = (nb) atomicReferenceFieldUpdater.get(nbVar);
            if (nbVar2 != null) {
                return nbVar2;
            }
            nb nbVar3 = new nb(nbVar.a * 2, nbVar.b);
            int i = (int) (1073741823 & j);
            int i2 = (int) ((1152921503533105152L & j) >> 30);
            while (true) {
                int i3 = nbVar.c;
                int i4 = i & i3;
                if (i4 == (i3 & i2)) {
                    break;
                }
                Object obj = nbVar.d.get(i4);
                if (obj == null) {
                    obj = new mb(i);
                }
                nbVar3.d.set(nbVar3.c & i, obj);
                i++;
            }
            atomicLongFieldUpdater.set(nbVar3, (-1152921504606846977L) & j);
            while (!atomicReferenceFieldUpdater.compareAndSet(nbVar, null, nbVar3) && atomicReferenceFieldUpdater.get(nbVar) == null) {
            }
        }
    }

    public final Object d() {
        nb nbVar = this;
        while (true) {
            AtomicLongFieldUpdater atomicLongFieldUpdater = f;
            long j = atomicLongFieldUpdater.get(nbVar);
            if ((j & 1152921504606846976L) != 0) {
                return g;
            }
            int i = (int) (j & 1073741823);
            int i2 = nbVar.c;
            int i3 = i & i2;
            if ((((int) ((1152921503533105152L & j) >> 30)) & i2) == i3) {
                break;
            }
            AtomicReferenceArray atomicReferenceArray = nbVar.d;
            Object obj = atomicReferenceArray.get(i3);
            boolean z = nbVar.b;
            if (obj == null) {
                if (z) {
                    break;
                }
            } else {
                if (obj instanceof mb) {
                    break;
                }
                long j2 = (i + 1) & 1073741823;
                if (f.compareAndSet(nbVar, j, (j & (-1073741824)) | j2)) {
                    atomicReferenceArray.set(i3, null);
                    return obj;
                }
                nbVar = this;
                if (z) {
                    while (true) {
                        long j3 = atomicLongFieldUpdater.get(nbVar);
                        int i4 = (int) (j3 & 1073741823);
                        if ((j3 & 1152921504606846976L) != 0) {
                            nbVar = nbVar.c();
                        } else {
                            nb nbVar2 = nbVar;
                            if (f.compareAndSet(nbVar2, j3, (j3 & (-1073741824)) | j2)) {
                                nbVar2.d.set(i4 & nbVar2.c, null);
                                nbVar = null;
                            } else {
                                nbVar = nbVar2;
                            }
                        }
                        if (nbVar == null) {
                            return obj;
                        }
                    }
                }
            }
        }
        return null;
    }
}
