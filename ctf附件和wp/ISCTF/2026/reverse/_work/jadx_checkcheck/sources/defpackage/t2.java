package defpackage;

import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class t2 {
    public static final AtomicIntegerFieldUpdater b = AtomicIntegerFieldUpdater.newUpdater(t2.class, "_handled");
    private volatile int _handled;
    public final Throwable a;

    public t2(Throwable th, boolean z) {
        this.a = th;
        this._handled = z ? 1 : 0;
    }

    public final String toString() {
        return getClass().getSimpleName() + '[' + this.a + ']';
    }
}
