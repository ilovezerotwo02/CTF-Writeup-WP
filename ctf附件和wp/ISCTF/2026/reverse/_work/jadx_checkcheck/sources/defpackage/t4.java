package defpackage;

import java.util.concurrent.CancellationException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class t4 extends lg {
    public int e;

    public t4(int i) {
        super(0L, ng.g);
        this.e = i;
    }

    public abstract void c(Object obj, CancellationException cancellationException);

    public abstract h3 e();

    public Throwable g(Object obj) {
        t2 t2Var = obj instanceof t2 ? (t2) obj : null;
        if (t2Var != null) {
            return t2Var.a;
        }
        return null;
    }

    public final void i(Throwable th, Throwable th2) {
        if (th == null && th2 == null) {
            return;
        }
        if (th != null && th2 != null) {
            dh.a(th, th2);
        }
        if (th == null) {
            th = th2;
        }
        th.getClass();
        zi.h(e().d(), new x3("Fatal exception in coroutines machinery for " + this + ". Please read KDoc to 'handleFatalException' method and report this incident to maintainers", th));
    }

    public abstract Object j();

    /* JADX WARN: Code restructure failed: missing block: B:16:0x0041, code lost:
    
        r5 = (defpackage.aa) r5.a(defpackage.n0.j);
     */
    @Override // java.lang.Runnable
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void run() {
        /*
            r12 = this;
            gh r0 = defpackage.gh.a
            ja r1 = r12.d
            h3 r2 = r12.e()     // Catch: java.lang.Throwable -> L22
            r2.getClass()     // Catch: java.lang.Throwable -> L22
            s4 r2 = (defpackage.s4) r2     // Catch: java.lang.Throwable -> L22
            i3 r3 = r2.g     // Catch: java.lang.Throwable -> L22
            java.lang.Object r2 = r2.i     // Catch: java.lang.Throwable -> L22
            m3 r4 = r3.d     // Catch: java.lang.Throwable -> L22
            r4.getClass()     // Catch: java.lang.Throwable -> L22
            java.lang.Object r2 = defpackage.p9.A(r4, r2)     // Catch: java.lang.Throwable -> L22
            b8 r5 = defpackage.p9.g     // Catch: java.lang.Throwable -> L22
            if (r2 == r5) goto L25
            defpackage.p9.B(r3, r4)     // Catch: java.lang.Throwable -> L22
            goto L25
        L22:
            r2 = move-exception
            goto L91
        L25:
            m3 r5 = r3.d     // Catch: java.lang.Throwable -> L4a
            r5.getClass()     // Catch: java.lang.Throwable -> L4a
            java.lang.Object r6 = r12.j()     // Catch: java.lang.Throwable -> L4a
            java.lang.Throwable r7 = r12.g(r6)     // Catch: java.lang.Throwable -> L4a
            r8 = 0
            if (r7 != 0) goto L4c
            int r9 = r12.e     // Catch: java.lang.Throwable -> L4a
            r10 = 1
            if (r9 == r10) goto L3f
            r11 = 2
            if (r9 != r11) goto L3e
            goto L3f
        L3e:
            r10 = 0
        L3f:
            if (r10 == 0) goto L4c
            n0 r9 = defpackage.n0.j     // Catch: java.lang.Throwable -> L4a
            k3 r5 = r5.a(r9)     // Catch: java.lang.Throwable -> L4a
            aa r5 = (defpackage.aa) r5     // Catch: java.lang.Throwable -> L4a
            goto L4d
        L4a:
            r3 = move-exception
            goto L8d
        L4c:
            r5 = r8
        L4d:
            if (r5 == 0) goto L65
            boolean r9 = r5.B()     // Catch: java.lang.Throwable -> L4a
            if (r9 != 0) goto L65
            java.util.concurrent.CancellationException r5 = r5.u()     // Catch: java.lang.Throwable -> L4a
            r12.c(r6, r5)     // Catch: java.lang.Throwable -> L4a
            ge r6 = new ge     // Catch: java.lang.Throwable -> L4a
            r6.<init>(r5)     // Catch: java.lang.Throwable -> L4a
            r3.f(r6)     // Catch: java.lang.Throwable -> L4a
            goto L77
        L65:
            if (r7 == 0) goto L70
            ge r5 = new ge     // Catch: java.lang.Throwable -> L4a
            r5.<init>(r7)     // Catch: java.lang.Throwable -> L4a
            r3.f(r5)     // Catch: java.lang.Throwable -> L4a
            goto L77
        L70:
            java.lang.Object r5 = r12.h(r6)     // Catch: java.lang.Throwable -> L4a
            r3.f(r5)     // Catch: java.lang.Throwable -> L4a
        L77:
            defpackage.p9.u(r4, r2)     // Catch: java.lang.Throwable -> L22
            r1.getClass()     // Catch: java.lang.Throwable -> L7e
            goto L85
        L7e:
            r0 = move-exception
            ge r1 = new ge
            r1.<init>(r0)
            r0 = r1
        L85:
            java.lang.Throwable r0 = defpackage.he.a(r0)
            r12.i(r8, r0)
            goto La3
        L8d:
            defpackage.p9.u(r4, r2)     // Catch: java.lang.Throwable -> L22
            throw r3     // Catch: java.lang.Throwable -> L22
        L91:
            r1.getClass()     // Catch: java.lang.Throwable -> L95
            goto L9c
        L95:
            r0 = move-exception
            ge r1 = new ge
            r1.<init>(r0)
            r0 = r1
        L9c:
            java.lang.Throwable r0 = defpackage.he.a(r0)
            r12.i(r2, r0)
        La3:
            return
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.t4.run():void");
    }

    public Object h(Object obj) {
        return obj;
    }
}
