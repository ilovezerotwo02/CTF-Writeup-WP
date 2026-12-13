package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class x0 {
    public static final AtomicReferenceFieldUpdater a = AtomicReferenceFieldUpdater.newUpdater(x0.class, Object.class, "_consensus");
    private volatile Object _consensus = g4.c;

    public abstract void a(Object obj, Object obj2);

    public final Object b(Object obj) {
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = a;
        Object obj2 = atomicReferenceFieldUpdater.get(this);
        b8 b8Var = g4.c;
        if (obj2 == b8Var) {
            b8 c = c(obj);
            obj2 = atomicReferenceFieldUpdater.get(this);
            if (obj2 == b8Var) {
                while (true) {
                    if (atomicReferenceFieldUpdater.compareAndSet(this, b8Var, c)) {
                        obj2 = c;
                        break;
                    }
                    if (atomicReferenceFieldUpdater.get(this) != b8Var) {
                        obj2 = atomicReferenceFieldUpdater.get(this);
                        break;
                    }
                }
            }
        }
        a(obj, obj2);
        return obj2;
    }

    public abstract b8 c(Object obj);

    public final String toString() {
        return getClass().getSimpleName() + '@' + g4.d(this);
    }
}
