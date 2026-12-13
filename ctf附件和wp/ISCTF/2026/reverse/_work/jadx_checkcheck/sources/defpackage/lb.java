package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class lb {
    public static final AtomicReferenceFieldUpdater a = AtomicReferenceFieldUpdater.newUpdater(lb.class, Object.class, "_cur");
    private volatile Object _cur = new nb(8, false);

    public final boolean a(Runnable runnable) {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = a;
            nb nbVar = (nb) atomicReferenceFieldUpdater.get(this);
            int a2 = nbVar.a(runnable);
            if (a2 == 0) {
                return true;
            }
            if (a2 == 1) {
                nb c = nbVar.c();
                while (!atomicReferenceFieldUpdater.compareAndSet(this, nbVar, c) && atomicReferenceFieldUpdater.get(this) == nbVar) {
                }
            } else if (a2 == 2) {
                return false;
            }
        }
    }

    public final void b() {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = a;
            nb nbVar = (nb) atomicReferenceFieldUpdater.get(this);
            if (nbVar.b()) {
                return;
            }
            nb c = nbVar.c();
            while (!atomicReferenceFieldUpdater.compareAndSet(this, nbVar, c) && atomicReferenceFieldUpdater.get(this) == nbVar) {
            }
        }
    }

    public final int c() {
        nb nbVar = (nb) a.get(this);
        nbVar.getClass();
        long j = nb.f.get(nbVar);
        return 1073741823 & (((int) ((j & 1152921503533105152L) >> 30)) - ((int) (1073741823 & j)));
    }

    public final Object d() {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = a;
            nb nbVar = (nb) atomicReferenceFieldUpdater.get(this);
            Object d = nbVar.d();
            if (d != nb.g) {
                return d;
            }
            nb c = nbVar.c();
            while (!atomicReferenceFieldUpdater.compareAndSet(this, nbVar, c) && atomicReferenceFieldUpdater.get(this) == nbVar) {
            }
        }
    }
}
