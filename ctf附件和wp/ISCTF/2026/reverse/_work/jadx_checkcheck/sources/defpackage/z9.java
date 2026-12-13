package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z9 extends x0 {
    public final w9 b;
    public bc c;
    public final /* synthetic */ aa d;
    public final /* synthetic */ k9 e;

    public z9(w9 w9Var, aa aaVar, k9 k9Var) {
        this.d = aaVar;
        this.e = k9Var;
        this.b = w9Var;
    }

    @Override // defpackage.x0
    public final void a(Object obj, Object obj2) {
        kb kbVar = (kb) obj;
        boolean z = obj2 == null;
        kb kbVar2 = this.b;
        kb kbVar3 = z ? kbVar2 : this.c;
        if (kbVar3 != null) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = kb.c;
            while (!atomicReferenceFieldUpdater.compareAndSet(kbVar, this, kbVar3)) {
                if (atomicReferenceFieldUpdater.get(kbVar) != this) {
                    return;
                }
            }
            if (z) {
                kb kbVar4 = this.c;
                kbVar4.getClass();
                kbVar2.j(kbVar4);
            }
        }
    }

    @Override // defpackage.x0
    public final b8 c(Object obj) {
        if (this.d.x() == this.e) {
            return null;
        }
        return p9.d;
    }
}
