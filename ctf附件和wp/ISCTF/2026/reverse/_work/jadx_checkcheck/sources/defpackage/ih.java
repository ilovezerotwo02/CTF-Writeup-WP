package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ih extends zi {
    public final Object o;
    public final int p;
    public final n0 q;

    public ih(Object obj, int i, n0 n0Var) {
        obj.getClass();
        if (i == 0) {
            throw null;
        }
        this.o = obj;
        this.p = i;
        this.q = n0Var;
    }

    @Override // defpackage.zi
    public final Object d() {
        return this.o;
    }

    @Override // defpackage.zi
    public final zi n(String str, n8 n8Var) {
        Object obj = this.o;
        return ((Boolean) n8Var.h(obj)).booleanValue() ? this : new z5(obj, str, this.q, this.p);
    }
}
