package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class v9 extends aa {
    public final boolean e;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public v9() {
        super(true);
        boolean z = true;
        A(null);
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = aa.d;
        b2 b2Var = (b2) atomicReferenceFieldUpdater.get(this);
        c2 c2Var = b2Var instanceof c2 ? (c2) b2Var : null;
        if (c2Var != null) {
            aa n = c2Var.n();
            while (!n.v()) {
                b2 b2Var2 = (b2) atomicReferenceFieldUpdater.get(n);
                c2 c2Var2 = b2Var2 instanceof c2 ? (c2) b2Var2 : null;
                if (c2Var2 != null) {
                    n = c2Var2.n();
                }
            }
            this.e = z;
        }
        z = false;
        this.e = z;
    }

    @Override // defpackage.aa
    public final boolean v() {
        return this.e;
    }
}
