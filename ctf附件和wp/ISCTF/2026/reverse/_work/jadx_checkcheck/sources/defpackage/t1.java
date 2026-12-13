package defpackage;

import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class t1 extends t2 {
    public static final AtomicIntegerFieldUpdater c = AtomicIntegerFieldUpdater.newUpdater(t1.class, "_resumed");
    private volatile int _resumed;

    public t1(s1 s1Var, Throwable th, boolean z) {
        super(th, z);
        this._resumed = 0;
    }
}
