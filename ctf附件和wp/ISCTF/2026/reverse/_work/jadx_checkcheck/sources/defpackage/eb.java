package defpackage;

import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class eb extends q3 implements n4 {
    public static final AtomicIntegerFieldUpdater i = AtomicIntegerFieldUpdater.newUpdater(eb.class, "runningWorkers");
    public final q3 e;
    public final int f;
    public final lb g;
    public final Object h;
    private volatile int runningWorkers;

    /* JADX WARN: Multi-variable type inference failed */
    public eb(q3 q3Var, int i2) {
        this.e = q3Var;
        this.f = i2;
        if ((q3Var instanceof n4 ? (n4) q3Var : null) == null) {
            int i3 = i4.a;
        }
        this.g = new lb();
        this.h = new Object();
    }

    @Override // defpackage.q3
    public final void b(m3 m3Var, Runnable runnable) {
        this.g.a(runnable);
        AtomicIntegerFieldUpdater atomicIntegerFieldUpdater = i;
        if (atomicIntegerFieldUpdater.get(this) < this.f) {
            synchronized (this.h) {
                if (atomicIntegerFieldUpdater.get(this) >= this.f) {
                    return;
                }
                atomicIntegerFieldUpdater.incrementAndGet(this);
                Runnable d = d();
                if (d == null) {
                    return;
                }
                this.e.b(this, new db(this, d));
            }
        }
    }

    public final Runnable d() {
        while (true) {
            Runnable runnable = (Runnable) this.g.d();
            if (runnable != null) {
                return runnable;
            }
            synchronized (this.h) {
                AtomicIntegerFieldUpdater atomicIntegerFieldUpdater = i;
                atomicIntegerFieldUpdater.decrementAndGet(this);
                if (this.g.c() == 0) {
                    return null;
                }
                atomicIntegerFieldUpdater.incrementAndGet(this);
            }
        }
    }
}
