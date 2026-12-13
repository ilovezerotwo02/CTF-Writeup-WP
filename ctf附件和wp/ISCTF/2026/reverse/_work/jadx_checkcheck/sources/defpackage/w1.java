package defpackage;

import android.app.Activity;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class w1 extends ig implements r8 {
    public final /* synthetic */ int g;
    public int h;
    public /* synthetic */ Object i;
    public final /* synthetic */ Object j;
    public final /* synthetic */ Object k;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public /* synthetic */ w1(Object obj, Object obj2, h3 h3Var, int i) {
        super(h3Var);
        this.g = i;
        this.j = obj;
        this.k = obj2;
    }

    @Override // defpackage.i3
    public final h3 e(h3 h3Var, Object obj) {
        int i = this.g;
        Object obj2 = this.k;
        Object obj3 = this.j;
        switch (i) {
            case 0:
                w1 w1Var = new w1((f6) obj3, (q1) obj2, h3Var, 0);
                w1Var.i = obj;
                return w1Var;
            default:
                w1 w1Var2 = new w1((nf) obj3, (Activity) obj2, h3Var, 1);
                w1Var2.i = obj;
                return w1Var2;
        }
    }

    @Override // defpackage.r8
    public final Object g(Object obj, Object obj2) {
        int i = this.g;
        gh ghVar = gh.a;
        switch (i) {
            case 0:
                return ((w1) e((h3) obj2, (u3) obj)).i(ghVar);
            default:
                return ((w1) e((h3) obj2, (id) obj)).i(ghVar);
        }
    }

    @Override // defpackage.i3
    public final Object i(Object obj) {
        k1 y2Var;
        int i = this.g;
        gh ghVar = gh.a;
        Object obj2 = this.k;
        v3 v3Var = v3.c;
        Object obj3 = this.j;
        switch (i) {
            case 0:
                int i2 = this.h;
                if (i2 != 0) {
                    if (i2 == 1) {
                        zi.r(obj);
                        return ghVar;
                    }
                    o.b("call to 'resume' before 'invoke' with coroutine");
                    return null;
                }
                zi.r(obj);
                u3 u3Var = (u3) this.i;
                f6 f6Var = (f6) obj3;
                q1 q1Var = (q1) obj2;
                m3 m3Var = q1Var.c;
                int i3 = q1Var.d;
                if (i3 == -3) {
                    i3 = -2;
                }
                int i4 = q1Var.e;
                r8 r1Var = new r1(q1Var, null);
                if (i3 != -2) {
                    if (i3 != -1) {
                        y2Var = i3 != 0 ? i3 != Integer.MAX_VALUE ? i4 == 1 ? new k1(i3) : new y2(i3, i4) : new k1(Integer.MAX_VALUE) : i4 == 1 ? new k1(0) : new y2(1, i4);
                    } else {
                        if (i4 != 1) {
                            throw new IllegalArgumentException("CONFLATED capacity cannot be used with non-default onBufferOverflow");
                        }
                        y2Var = new y2(1, 2);
                    }
                } else if (i4 == 1) {
                    v1.a.getClass();
                    y2Var = new k1(u1.b);
                } else {
                    y2Var = new y2(1, i4);
                }
                id idVar = new id(p9.j(u3Var, m3Var), y2Var);
                idVar.M(3, idVar, r1Var);
                this.h = 1;
                Object b = g4.b(f6Var, idVar, true, this);
                if (b != v3Var) {
                    b = ghVar;
                }
                return b == v3Var ? v3Var : ghVar;
            default:
                nf nfVar = (nf) obj3;
                int i5 = this.h;
                if (i5 != 0) {
                    if (i5 == 1) {
                        zi.r(obj);
                        return ghVar;
                    }
                    o.b("call to 'resume' before 'invoke' with coroutine");
                    return null;
                }
                zi.r(obj);
                id idVar2 = (id) this.i;
                u7 u7Var = new u7(1, idVar2);
                ((vh) nfVar.d).b((Activity) obj2, new jd(), u7Var);
                ai aiVar = new ai(nfVar, u7Var);
                this.h = 1;
                return p9.b(idVar2, aiVar, this) == v3Var ? v3Var : ghVar;
        }
    }
}
