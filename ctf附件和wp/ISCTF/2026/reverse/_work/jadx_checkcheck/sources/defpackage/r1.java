package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r1 extends ig implements r8 {
    public final /* synthetic */ int g = 0;
    public int h;
    public /* synthetic */ Object i;
    public final /* synthetic */ Object j;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public r1(e6 e6Var, a3 a3Var, h3 h3Var) {
        super(h3Var);
        this.i = e6Var;
        this.j = a3Var;
    }

    @Override // defpackage.i3
    public final h3 e(h3 h3Var, Object obj) {
        int i = this.g;
        Object obj2 = this.j;
        switch (i) {
            case 0:
                return new r1((e6) this.i, (a3) obj2, h3Var);
            default:
                r1 r1Var = new r1((q1) obj2, h3Var);
                r1Var.i = obj;
                return r1Var;
        }
    }

    @Override // defpackage.r8
    public final Object g(Object obj, Object obj2) {
        int i = this.g;
        gh ghVar = gh.a;
        switch (i) {
            case 0:
                return ((r1) e((h3) obj2, (u3) obj)).i(ghVar);
            default:
                return ((r1) e((h3) obj2, (id) obj)).i(ghVar);
        }
    }

    @Override // defpackage.i3
    public final Object i(Object obj) {
        int i = this.g;
        gh ghVar = gh.a;
        Object obj2 = this.j;
        v3 v3Var = v3.c;
        switch (i) {
            case 0:
                int i2 = this.h;
                if (i2 == 0) {
                    zi.r(obj);
                    e6 e6Var = (e6) this.i;
                    b0 b0Var = new b0(1, (a3) obj2);
                    this.h = 1;
                    if (e6Var.a(b0Var, this) == v3Var) {
                        break;
                    }
                } else if (i2 != 1) {
                    o.b("call to 'resume' before 'invoke' with coroutine");
                    break;
                } else {
                    zi.r(obj);
                    break;
                }
                break;
            default:
                int i3 = this.h;
                if (i3 == 0) {
                    zi.r(obj);
                    id idVar = (id) this.i;
                    this.h = 1;
                    if (((q1) obj2).b(idVar, this) == v3Var) {
                        break;
                    }
                } else if (i3 != 1) {
                    o.b("call to 'resume' before 'invoke' with coroutine");
                    break;
                } else {
                    zi.r(obj);
                    break;
                }
                break;
        }
        return v3Var;
    }

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public r1(q1 q1Var, h3 h3Var) {
        super(h3Var);
        this.j = q1Var;
    }
}
