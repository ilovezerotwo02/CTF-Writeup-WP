package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class y2 extends k1 {
    public final int m;

    public y2(int i, int i2) {
        super(i);
        this.m = i2;
        if (i2 != 1) {
            if (i >= 1) {
                return;
            }
            o.d("Buffered channel capacity must be at least 1, but ", i, " was specified");
            throw null;
        }
        throw new IllegalArgumentException(("This implementation does not support suspension for senders, use " + wd.a(k1.class).b() + " instead").toString());
    }

    @Override // defpackage.k1, defpackage.oe
    public final Object c(Object obj) {
        gh ghVar = gh.a;
        if (this.m == 3) {
            Object c = super.c(obj);
            return (!(c instanceof y1) || (c instanceof x1)) ? c : ghVar;
        }
        Object obj2 = m1.d;
        z1 z1Var = (z1) k1.h.get(this);
        while (true) {
            long andIncrement = k1.d.getAndIncrement(this);
            long j = 1152921504606846975L & andIncrement;
            boolean o = o(andIncrement, false);
            int i = m1.b;
            long j2 = i;
            long j3 = j / j2;
            int i2 = (int) (j % j2);
            if (z1Var.c != j3) {
                z1 a = k1.a(this, j3, z1Var);
                if (a != null) {
                    z1Var = a;
                } else if (o) {
                    return new x1(l());
                }
            }
            int b = k1.b(this, z1Var, i2, obj, j, obj2, o);
            if (b == 0) {
                z1Var.a();
                return ghVar;
            }
            if (b == 1) {
                return ghVar;
            }
            if (b == 2) {
                if (o) {
                    z1Var.h();
                    return new x1(l());
                }
                th thVar = obj2 instanceof th ? (th) obj2 : null;
                if (thVar != null) {
                    thVar.a(z1Var, i2 + i);
                }
                h((z1Var.c * j2) + i2);
                return ghVar;
            }
            if (b == 3) {
                o.b("unexpected");
                return null;
            }
            if (b == 4) {
                if (j < k1.e.get(this)) {
                    z1Var.a();
                }
                return new x1(l());
            }
            if (b == 5) {
                z1Var.a();
            }
        }
    }

    @Override // defpackage.k1
    public final boolean q() {
        return this.m == 2;
    }
}
