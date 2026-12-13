package defpackage;

import java.util.ArrayList;
import kotlin.collections.a;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q1 implements e6 {
    public final m3 c;
    public final int d;
    public final int e;
    public final w1 f;
    public final w1 g;

    public q1(w1 w1Var, m3 m3Var, int i, int i2) {
        this.c = m3Var;
        this.d = i;
        this.e = i2;
        this.f = w1Var;
        this.g = w1Var;
    }

    /* JADX WARN: Multi-variable type inference failed */
    @Override // defpackage.e6
    public Object a(f6 f6Var, h3 h3Var) {
        Object t2Var;
        Object C;
        Object obj;
        w1 w1Var = new w1(f6Var, this, 0 == true ? 1 : 0, 0);
        m3 m3Var = ((i3) h3Var).d;
        m3Var.getClass();
        me meVar = new me(m3Var, (ig) h3Var);
        try {
            dh.c(2, w1Var);
            t2Var = w1Var.g(meVar, meVar);
        } catch (Throwable th) {
            t2Var = new t2(th, false);
        }
        Object obj2 = v3.c;
        if (t2Var == obj2 || (C = meVar.C(t2Var)) == g4.f) {
            C = obj2;
        } else {
            if (C instanceof t2) {
                throw ((t2) C).a;
            }
            l9 l9Var = C instanceof l9 ? (l9) C : null;
            if (l9Var != null && (obj = l9Var.a) != null) {
                C = obj;
            }
        }
        return C == obj2 ? C : gh.a;
    }

    /* JADX WARN: Removed duplicated region for block: B:12:0x0050 A[RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:14:0x0051  */
    /* JADX WARN: Removed duplicated region for block: B:18:0x0032  */
    /* JADX WARN: Removed duplicated region for block: B:8:0x0024  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final java.lang.Object b(defpackage.id r6, defpackage.h3 r7) {
        /*
            r5 = this;
            boolean r0 = r7 instanceof defpackage.p1
            if (r0 == 0) goto L13
            r0 = r7
            p1 r0 = (defpackage.p1) r0
            int r1 = r0.i
            r2 = -2147483648(0xffffffff80000000, float:-0.0)
            r3 = r1 & r2
            if (r3 == 0) goto L13
            int r1 = r1 - r2
            r0.i = r1
            goto L1a
        L13:
            p1 r0 = new p1
            i3 r7 = (defpackage.i3) r7
            r0.<init>(r5, r7)
        L1a:
            java.lang.Object r7 = r0.g
            int r1 = r0.i
            r2 = 0
            gh r3 = defpackage.gh.a
            r4 = 1
            if (r1 == 0) goto L32
            if (r1 != r4) goto L2c
            id r6 = r0.f
            defpackage.zi.r(r7)
            goto L48
        L2c:
            java.lang.String r5 = "call to 'resume' before 'invoke' with coroutine"
            defpackage.o.b(r5)
            return r2
        L32:
            defpackage.zi.r(r7)
            r0.f = r6
            r0.i = r4
            w1 r5 = r5.f
            java.lang.Object r5 = r5.g(r6, r0)
            v3 r7 = defpackage.v3.c
            if (r5 != r7) goto L44
            goto L45
        L44:
            r5 = r3
        L45:
            if (r5 != r7) goto L48
            return r7
        L48:
            k1 r5 = r6.f
            boolean r5 = r5.p()
            if (r5 == 0) goto L51
            return r3
        L51:
            java.lang.String r5 = "'awaitClose { yourCallbackOrListener.cancel() }' should be used in the end of callbackFlow block.\nOtherwise, a callback/listener may leak in case of external cancellation.\nSee callbackFlow API documentation for the details."
            defpackage.o.b(r5)
            return r2
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.q1.b(id, h3):java.lang.Object");
    }

    public final String c() {
        ArrayList arrayList = new ArrayList(4);
        b5 b5Var = b5.c;
        m3 m3Var = this.c;
        if (m3Var != b5Var) {
            arrayList.add("context=" + m3Var);
        }
        int i = this.d;
        if (i != -3) {
            arrayList.add("capacity=" + i);
        }
        int i2 = this.e;
        if (i2 != 1) {
            arrayList.add("onBufferOverflow=".concat(i2 != 1 ? i2 != 2 ? i2 != 3 ? "null" : "DROP_LATEST" : "DROP_OLDEST" : "SUSPEND"));
        }
        return getClass().getSimpleName() + '[' + a.I(arrayList, null, null, null, 62) + ']';
    }

    public final String toString() {
        return "block[" + this.f + "] -> " + c();
    }
}
