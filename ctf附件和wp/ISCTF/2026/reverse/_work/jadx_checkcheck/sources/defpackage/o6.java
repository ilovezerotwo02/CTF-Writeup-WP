package defpackage;

import android.util.SparseArray;
import java.util.Iterator;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class o6 implements p6 {
    public final /* synthetic */ q6 a;

    public o6(q6 q6Var) {
        this.a = q6Var;
    }

    @Override // defpackage.p6
    public final void a() {
        q6 q6Var = this.a;
        Iterator it = q6Var.v.iterator();
        while (it.hasNext()) {
            ((p6) it.next()).a();
        }
        bd bdVar = q6Var.s;
        SparseArray sparseArray = bdVar.m;
        while (sparseArray.size() > 0) {
            bdVar.w.n(sparseArray.keyAt(0));
        }
        ad adVar = q6Var.t;
        SparseArray sparseArray2 = adVar.i;
        while (sparseArray2.size() > 0) {
            adVar.p.n(sparseArray2.keyAt(0));
        }
        q6Var.k.b = null;
    }

    @Override // defpackage.p6
    public final void b() {
    }
}
