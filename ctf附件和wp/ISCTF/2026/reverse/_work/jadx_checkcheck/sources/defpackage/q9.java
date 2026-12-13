package defpackage;

import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q9 extends u9 {
    public static final AtomicIntegerFieldUpdater h = AtomicIntegerFieldUpdater.newUpdater(q9.class, "_invoked");
    private volatile int _invoked;
    public final n8 g;

    public q9(n8 n8Var) {
        this.g = n8Var;
    }

    @Override // defpackage.n8
    public final /* bridge */ /* synthetic */ Object h(Object obj) {
        o((Throwable) obj);
        return gh.a;
    }

    @Override // defpackage.w9
    public final void o(Throwable th) {
        if (h.compareAndSet(this, 0, 1)) {
            this.g.h(th);
        }
    }
}
