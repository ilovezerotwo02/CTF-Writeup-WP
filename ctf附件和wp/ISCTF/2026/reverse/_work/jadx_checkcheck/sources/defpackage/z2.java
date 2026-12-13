package defpackage;

import java.util.Iterator;
import java.util.concurrent.atomic.AtomicReference;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z2 implements qe {
    public final AtomicReference a;

    public z2(te teVar) {
        this.a = new AtomicReference(teVar);
    }

    @Override // defpackage.qe
    public final Iterator iterator() {
        qe qeVar = (qe) this.a.getAndSet(null);
        if (qeVar != null) {
            return qeVar.iterator();
        }
        o.b("This sequence can be consumed only once.");
        return null;
    }
}
