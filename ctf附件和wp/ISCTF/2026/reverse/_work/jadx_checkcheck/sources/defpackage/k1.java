package defpackage;

import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicLongFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class k1 implements v1 {
    public static final AtomicLongFieldUpdater d = AtomicLongFieldUpdater.newUpdater(k1.class, "sendersAndCloseStatus");
    public static final AtomicLongFieldUpdater e = AtomicLongFieldUpdater.newUpdater(k1.class, "receivers");
    public static final AtomicLongFieldUpdater f = AtomicLongFieldUpdater.newUpdater(k1.class, "bufferEnd");
    public static final AtomicLongFieldUpdater g = AtomicLongFieldUpdater.newUpdater(k1.class, "completedExpandBuffersAndPauseFlag");
    public static final AtomicReferenceFieldUpdater h = AtomicReferenceFieldUpdater.newUpdater(k1.class, Object.class, "sendSegment");
    public static final AtomicReferenceFieldUpdater i = AtomicReferenceFieldUpdater.newUpdater(k1.class, Object.class, "receiveSegment");
    public static final AtomicReferenceFieldUpdater j = AtomicReferenceFieldUpdater.newUpdater(k1.class, Object.class, "bufferEndSegment");
    public static final AtomicReferenceFieldUpdater k = AtomicReferenceFieldUpdater.newUpdater(k1.class, Object.class, "_closeCause");
    public static final AtomicReferenceFieldUpdater l = AtomicReferenceFieldUpdater.newUpdater(k1.class, Object.class, "closeHandler");
    private volatile Object _closeCause;
    private volatile long bufferEnd;
    private volatile Object bufferEndSegment;
    public final int c;
    private volatile Object closeHandler;
    private volatile long completedExpandBuffersAndPauseFlag;
    private volatile Object receiveSegment;
    private volatile long receivers;
    private volatile Object sendSegment;
    private volatile long sendersAndCloseStatus;

    public k1(int i2) {
        this.c = i2;
        if (i2 < 0) {
            o.d("Invalid channel capacity: ", i2, ", should be >=0");
            throw null;
        }
        z1 z1Var = m1.a;
        this.bufferEnd = i2 != 0 ? i2 != Integer.MAX_VALUE ? i2 : Long.MAX_VALUE : 0L;
        this.completedExpandBuffersAndPauseFlag = f.get(this);
        z1 z1Var2 = new z1(0L, null, this, 3);
        this.sendSegment = z1Var2;
        this.receiveSegment = z1Var2;
        if (r()) {
            z1Var2 = m1.a;
            z1Var2.getClass();
        }
        this.bufferEndSegment = z1Var2;
        this._closeCause = m1.s;
    }

    public static final z1 a(k1 k1Var, long j2, z1 z1Var) {
        Object c;
        k1 k1Var2;
        z1 z1Var2 = m1.a;
        l1 l1Var = l1.j;
        loop0: while (true) {
            c = g4.c(j2, z1Var);
            if (!p9.i(c)) {
                ne h2 = p9.h(c);
                while (true) {
                    AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = h;
                    ne neVar = (ne) atomicReferenceFieldUpdater.get(k1Var);
                    if (neVar.c >= h2.c) {
                        break loop0;
                    }
                    if (!h2.i()) {
                        break;
                    }
                    while (!atomicReferenceFieldUpdater.compareAndSet(k1Var, neVar, h2)) {
                        if (atomicReferenceFieldUpdater.get(k1Var) != neVar) {
                            if (h2.e()) {
                                h2.d();
                            }
                        }
                    }
                    if (neVar.e()) {
                        neVar.d();
                    }
                }
            } else {
                break;
            }
        }
        boolean i2 = p9.i(c);
        AtomicLongFieldUpdater atomicLongFieldUpdater = e;
        if (i2) {
            k1Var.p();
            if (z1Var.c * m1.b < atomicLongFieldUpdater.get(k1Var)) {
                z1Var.a();
                return null;
            }
        } else {
            z1 z1Var3 = (z1) p9.h(c);
            long j3 = z1Var3.c;
            if (j3 <= j2) {
                return z1Var3;
            }
            long j4 = m1.b * j3;
            while (true) {
                long j5 = d.get(k1Var);
                long j6 = 1152921504606846975L & j5;
                if (j6 >= j4) {
                    k1Var2 = k1Var;
                    break;
                }
                k1Var2 = k1Var;
                if (d.compareAndSet(k1Var2, j5, (((int) (j5 >> 60)) << 60) + j6)) {
                    break;
                }
                k1Var = k1Var2;
            }
            if (j3 * m1.b < atomicLongFieldUpdater.get(k1Var2)) {
                z1Var3.a();
            }
        }
        return null;
    }

    public static final int b(k1 k1Var, z1 z1Var, int i2, Object obj, long j2, Object obj2, boolean z) {
        z1Var.m(i2, obj);
        if (z) {
            return k1Var.x(z1Var, i2, obj, j2, obj2, z);
        }
        Object k2 = z1Var.k(i2);
        if (k2 == null) {
            if (k1Var.d(j2)) {
                if (z1Var.j(i2, null, m1.d)) {
                    return 1;
                }
            } else {
                if (obj2 == null) {
                    return 3;
                }
                if (z1Var.j(i2, null, obj2)) {
                    return 2;
                }
            }
        } else if (k2 instanceof th) {
            z1Var.m(i2, null);
            if (k1Var.u(k2, obj)) {
                z1Var.n(i2, m1.i);
                return 0;
            }
            b8 b8Var = m1.k;
            if (z1Var.f.getAndSet((i2 * 2) + 1, b8Var) == b8Var) {
                return 5;
            }
            z1Var.l(i2, true);
            return 5;
        }
        return k1Var.x(z1Var, i2, obj, j2, obj2, z);
    }

    public static void n(k1 k1Var) {
        AtomicLongFieldUpdater atomicLongFieldUpdater = g;
        if ((atomicLongFieldUpdater.addAndGet(k1Var, 1L) & 4611686018427387904L) != 0) {
            while ((atomicLongFieldUpdater.get(k1Var) & 4611686018427387904L) != 0) {
            }
        }
    }

    public static boolean v(Object obj) {
        if (obj instanceof s1) {
            return m1.a((s1) obj, gh.a, null);
        }
        o.i("Unexpected waiter: ", obj);
        return false;
    }

    @Override // defpackage.oe
    public Object c(Object obj) {
        y1 y1Var = dh.a;
        AtomicLongFieldUpdater atomicLongFieldUpdater = d;
        boolean z = false;
        long j2 = 1152921504606846975L;
        if (o(atomicLongFieldUpdater.get(this), false) ? false : !d(r1 & 1152921504606846975L)) {
            return y1Var;
        }
        Object obj2 = m1.j;
        z1 z1Var = (z1) h.get(this);
        while (true) {
            long andIncrement = atomicLongFieldUpdater.getAndIncrement(this);
            long j3 = andIncrement & j2;
            boolean o = o(andIncrement, z);
            int i2 = m1.b;
            long j4 = i2;
            long j5 = j3 / j4;
            int i3 = (int) (j3 % j4);
            if (z1Var.c != j5) {
                z1 a = a(this, j5, z1Var);
                if (a != null) {
                    z1Var = a;
                } else {
                    if (o) {
                        return new x1(l());
                    }
                    z = false;
                    j2 = 1152921504606846975L;
                }
            }
            int b = b(this, z1Var, i3, obj, j3, obj2, o);
            gh ghVar = gh.a;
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
                    thVar.a(z1Var, i3 + i2);
                }
                z1Var.h();
                return y1Var;
            }
            if (b == 3) {
                o.b("unexpected");
                return null;
            }
            if (b == 4) {
                if (j3 < e.get(this)) {
                    z1Var.a();
                }
                return new x1(l());
            }
            if (b == 5) {
                z1Var.a();
            }
            z = false;
            j2 = 1152921504606846975L;
        }
    }

    public final boolean d(long j2) {
        return j2 < f.get(this) || j2 < e.get(this) + ((long) this.c);
    }

    public final boolean e(Throwable th, boolean z) {
        k1 k1Var;
        boolean z2;
        long j2;
        long j3;
        Object obj;
        long j4;
        AtomicLongFieldUpdater atomicLongFieldUpdater = d;
        if (z) {
            while (true) {
                long j5 = atomicLongFieldUpdater.get(this);
                if (((int) (j5 >> 60)) != 0) {
                    break;
                }
                z1 z1Var = m1.a;
                k1Var = this;
                if (atomicLongFieldUpdater.compareAndSet(k1Var, j5, (j5 & 1152921504606846975L) + 1152921504606846976L)) {
                    break;
                }
                this = k1Var;
            }
        }
        k1Var = this;
        b8 b8Var = m1.s;
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = k;
            if (atomicReferenceFieldUpdater.compareAndSet(k1Var, b8Var, th)) {
                z2 = true;
                break;
            }
            if (atomicReferenceFieldUpdater.get(k1Var) != b8Var) {
                z2 = false;
                break;
            }
        }
        if (z) {
            do {
                j4 = atomicLongFieldUpdater.get(k1Var);
            } while (!atomicLongFieldUpdater.compareAndSet(k1Var, j4, 3458764513820540928L + (j4 & 1152921504606846975L)));
        } else {
            do {
                j2 = atomicLongFieldUpdater.get(k1Var);
                int i2 = (int) (j2 >> 60);
                if (i2 == 0) {
                    j3 = (j2 & 1152921504606846975L) + 2305843009213693952L;
                } else {
                    if (i2 != 1) {
                        break;
                    }
                    j3 = (j2 & 1152921504606846975L) + 3458764513820540928L;
                }
            } while (!atomicLongFieldUpdater.compareAndSet(k1Var, j2, j3));
        }
        k1Var.p();
        if (z2) {
            loop3: while (true) {
                AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = l;
                obj = atomicReferenceFieldUpdater2.get(k1Var);
                b8 b8Var2 = obj == null ? m1.q : m1.r;
                while (!atomicReferenceFieldUpdater2.compareAndSet(k1Var, obj, b8Var2)) {
                    if (atomicReferenceFieldUpdater2.get(k1Var) != obj) {
                        break;
                    }
                }
            }
            if (obj != null) {
                dh.c(1, obj);
                ((n8) obj).h(k1Var.k());
                return z2;
            }
        }
        return z2;
    }

    /* JADX WARN: Code restructure failed: missing block: B:54:0x008d, code lost:
    
        r1 = (defpackage.z1) ((defpackage.x2) defpackage.x2.b.get(r1));
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final defpackage.z1 f(long r13) {
        /*
            Method dump skipped, instructions count: 306
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k1.f(long):z1");
    }

    @Override // defpackage.v1
    public final void g(CancellationException cancellationException) {
        if (cancellationException == null) {
            cancellationException = new CancellationException("Channel was cancelled");
        }
        e(cancellationException, true);
    }

    public final void h(long j2) {
        z1 z1Var = (z1) i.get(this);
        while (true) {
            AtomicLongFieldUpdater atomicLongFieldUpdater = e;
            long j3 = atomicLongFieldUpdater.get(this);
            if (j2 < Math.max(this.c + j3, f.get(this))) {
                return;
            }
            k1 k1Var = this;
            if (atomicLongFieldUpdater.compareAndSet(k1Var, j3, 1 + j3)) {
                long j4 = m1.b;
                long j5 = j3 / j4;
                int i2 = (int) (j3 % j4);
                if (z1Var.c != j5) {
                    z1 j6 = k1Var.j(j5, z1Var);
                    if (j6 != null) {
                        z1Var = j6;
                    }
                }
                z1 z1Var2 = z1Var;
                if (k1Var.w(z1Var2, i2, j3, null) != m1.o) {
                    z1Var2.a();
                } else if (j3 < k1Var.m()) {
                    z1Var2.a();
                }
                this = k1Var;
                z1Var = z1Var2;
            }
            this = k1Var;
        }
    }

    public final void i() {
        Object c;
        if (r()) {
            return;
        }
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = j;
        z1 z1Var = (z1) atomicReferenceFieldUpdater.get(this);
        loop0: while (true) {
            long andIncrement = f.getAndIncrement(this);
            long j2 = andIncrement / m1.b;
            if (m() <= andIncrement) {
                if (z1Var.c < j2 && z1Var.b() != null) {
                    s(j2, z1Var);
                }
                n(this);
                return;
            }
            if (z1Var.c != j2) {
                l1 l1Var = l1.j;
                while (true) {
                    c = g4.c(j2, z1Var);
                    if (!p9.i(c)) {
                        ne h2 = p9.h(c);
                        while (true) {
                            ne neVar = (ne) atomicReferenceFieldUpdater.get(this);
                            if (neVar.c >= h2.c) {
                                break;
                            }
                            if (!h2.i()) {
                                break;
                            }
                            while (!atomicReferenceFieldUpdater.compareAndSet(this, neVar, h2)) {
                                if (atomicReferenceFieldUpdater.get(this) != neVar) {
                                    if (h2.e()) {
                                        h2.d();
                                    }
                                }
                            }
                            if (neVar.e()) {
                                neVar.d();
                            }
                        }
                    } else {
                        break;
                    }
                }
                z1 z1Var2 = null;
                if (p9.i(c)) {
                    p();
                    s(j2, z1Var);
                    n(this);
                } else {
                    z1 z1Var3 = (z1) p9.h(c);
                    long j3 = z1Var3.c;
                    if (j3 > j2) {
                        long j4 = j3 * m1.b;
                        if (f.compareAndSet(this, 1 + andIncrement, j4)) {
                            AtomicLongFieldUpdater atomicLongFieldUpdater = g;
                            if ((atomicLongFieldUpdater.addAndGet(this, j4 - andIncrement) & 4611686018427387904L) != 0) {
                                while ((atomicLongFieldUpdater.get(this) & 4611686018427387904L) != 0) {
                                }
                            }
                        } else {
                            n(this);
                        }
                    } else {
                        z1Var2 = z1Var3;
                    }
                }
                if (z1Var2 == null) {
                    continue;
                } else {
                    z1Var = z1Var2;
                }
            }
            int i2 = (int) (andIncrement % m1.b);
            Object k2 = z1Var.k(i2);
            boolean z = k2 instanceof th;
            AtomicLongFieldUpdater atomicLongFieldUpdater2 = e;
            if (!z || andIncrement < atomicLongFieldUpdater2.get(this) || !z1Var.j(i2, k2, m1.g)) {
                while (true) {
                    Object k3 = z1Var.k(i2);
                    if (!(k3 instanceof th)) {
                        if (k3 != m1.j) {
                            if (k3 != null) {
                                if (k3 == m1.d || k3 == m1.h || k3 == m1.i || k3 == m1.k || k3 == m1.l) {
                                    break loop0;
                                } else if (k3 != m1.f) {
                                    o.i("Unexpected cell state: ", k3);
                                    return;
                                }
                            } else if (z1Var.j(i2, k3, m1.e)) {
                                break loop0;
                            }
                        } else {
                            break;
                        }
                    } else if (andIncrement < atomicLongFieldUpdater2.get(this)) {
                        if (z1Var.j(i2, k3, new uh((th) k3))) {
                            break loop0;
                        }
                    } else if (z1Var.j(i2, k3, m1.g)) {
                        if (v(k3)) {
                            z1Var.n(i2, m1.d);
                            break;
                        } else {
                            z1Var.n(i2, m1.j);
                            z1Var.h();
                        }
                    }
                }
            } else if (v(k2)) {
                z1Var.n(i2, m1.d);
                break;
            } else {
                z1Var.n(i2, m1.j);
                z1Var.h();
                n(this);
            }
        }
        n(this);
    }

    public final z1 j(long j2, z1 z1Var) {
        Object c;
        k1 k1Var;
        z1 z1Var2 = m1.a;
        l1 l1Var = l1.j;
        loop0: while (true) {
            c = g4.c(j2, z1Var);
            if (!p9.i(c)) {
                ne h2 = p9.h(c);
                while (true) {
                    AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = i;
                    ne neVar = (ne) atomicReferenceFieldUpdater.get(this);
                    if (neVar.c >= h2.c) {
                        break loop0;
                    }
                    if (!h2.i()) {
                        break;
                    }
                    while (!atomicReferenceFieldUpdater.compareAndSet(this, neVar, h2)) {
                        if (atomicReferenceFieldUpdater.get(this) != neVar) {
                            if (h2.e()) {
                                h2.d();
                            }
                        }
                    }
                    if (neVar.e()) {
                        neVar.d();
                    }
                }
            } else {
                break;
            }
        }
        if (p9.i(c)) {
            p();
            if (z1Var.c * m1.b < m()) {
                z1Var.a();
                return null;
            }
        } else {
            z1 z1Var3 = (z1) p9.h(c);
            long j3 = z1Var3.c;
            if (!r() && j2 <= f.get(this) / m1.b) {
                while (true) {
                    AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = j;
                    ne neVar2 = (ne) atomicReferenceFieldUpdater2.get(this);
                    if (neVar2.c >= j3 || !z1Var3.i()) {
                        break;
                    }
                    while (!atomicReferenceFieldUpdater2.compareAndSet(this, neVar2, z1Var3)) {
                        if (atomicReferenceFieldUpdater2.get(this) != neVar2) {
                            if (z1Var3.e()) {
                                z1Var3.d();
                            }
                        }
                    }
                    if (neVar2.e()) {
                        neVar2.d();
                    }
                }
            }
            if (j3 <= j2) {
                return z1Var3;
            }
            long j4 = j3 * m1.b;
            while (true) {
                long j5 = e.get(this);
                if (j5 >= j4) {
                    k1Var = this;
                    break;
                }
                k1Var = this;
                if (e.compareAndSet(k1Var, j5, j4)) {
                    break;
                }
                this = k1Var;
            }
            if (j3 * m1.b < k1Var.m()) {
                z1Var3.a();
            }
        }
        return null;
    }

    public final Throwable k() {
        return (Throwable) k.get(this);
    }

    public final Throwable l() {
        Throwable k2 = k();
        return k2 == null ? new h2("Channel was closed") : k2;
    }

    public final long m() {
        return d.get(this) & 1152921504606846975L;
    }

    /* JADX WARN: Code restructure failed: missing block: B:84:0x00a2, code lost:
    
        r0 = (defpackage.z1) ((defpackage.x2) defpackage.x2.b.get(r0));
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final boolean o(long r14, boolean r16) {
        /*
            Method dump skipped, instructions count: 376
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k1.o(long, boolean):boolean");
    }

    public final boolean p() {
        return o(d.get(this), false);
    }

    public boolean q() {
        return false;
    }

    public final boolean r() {
        long j2 = f.get(this);
        return j2 == 0 || j2 == Long.MAX_VALUE;
    }

    /* JADX WARN: Code restructure failed: missing block: B:38:0x0011, code lost:
    
        continue;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void s(long r5, defpackage.z1 r7) {
        /*
            r4 = this;
        L0:
            long r0 = r7.c
            int r0 = (r0 > r5 ? 1 : (r0 == r5 ? 0 : -1))
            if (r0 >= 0) goto L11
            x2 r0 = r7.b()
            z1 r0 = (defpackage.z1) r0
            if (r0 != 0) goto Lf
            goto L11
        Lf:
            r7 = r0
            goto L0
        L11:
            boolean r5 = r7.c()
            if (r5 == 0) goto L22
            x2 r5 = r7.b()
            z1 r5 = (defpackage.z1) r5
            if (r5 != 0) goto L20
            goto L22
        L20:
            r7 = r5
            goto L11
        L22:
            java.util.concurrent.atomic.AtomicReferenceFieldUpdater r5 = defpackage.k1.j
            java.lang.Object r6 = r5.get(r4)
            ne r6 = (defpackage.ne) r6
            long r0 = r6.c
            long r2 = r7.c
            int r0 = (r0 > r2 ? 1 : (r0 == r2 ? 0 : -1))
            if (r0 < 0) goto L33
            goto L49
        L33:
            boolean r0 = r7.i()
            if (r0 != 0) goto L3a
            goto L11
        L3a:
            boolean r0 = r5.compareAndSet(r4, r6, r7)
            if (r0 == 0) goto L4a
            boolean r4 = r6.e()
            if (r4 == 0) goto L49
            r6.d()
        L49:
            return
        L4a:
            java.lang.Object r0 = r5.get(r4)
            if (r0 == r6) goto L3a
            boolean r5 = r7.e()
            if (r5 == 0) goto L22
            r7.d()
            goto L22
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k1.s(long, z1):void");
    }

    public final void t(th thVar, boolean z) {
        Throwable l2;
        if (thVar instanceof s1) {
            h3 h3Var = (h3) thVar;
            if (z) {
                l2 = k();
                if (l2 == null) {
                    l2 = new g2("Channel was closed");
                }
            } else {
                l2 = l();
            }
            h3Var.f(new ge(l2));
            return;
        }
        if (!(thVar instanceof i1)) {
            o.i("Unexpected waiter: ", thVar);
            return;
        }
        i1 i1Var = (i1) thVar;
        s1 s1Var = i1Var.d;
        s1Var.getClass();
        i1Var.d = null;
        i1Var.c = m1.l;
        Throwable k2 = i1Var.e.k();
        if (k2 == null) {
            s1Var.f(Boolean.FALSE);
        } else {
            s1Var.f(new ge(k2));
        }
    }

    /* JADX WARN: Code restructure failed: missing block: B:93:0x019d, code lost:
    
        r3 = (defpackage.z1) r3.b();
     */
    /* JADX WARN: Code restructure failed: missing block: B:94:0x01a4, code lost:
    
        if (r3 != null) goto L86;
     */
    /* JADX WARN: Multi-variable type inference failed */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final java.lang.String toString() {
        /*
            Method dump skipped, instructions count: 478
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k1.toString():java.lang.String");
    }

    public final boolean u(Object obj, Object obj2) {
        if (!(obj instanceof i1)) {
            if (obj instanceof s1) {
                return m1.a((s1) obj, obj2, null);
            }
            o.i("Unexpected receiver type: ", obj);
            return false;
        }
        i1 i1Var = (i1) obj;
        s1 s1Var = i1Var.d;
        s1Var.getClass();
        i1Var.d = null;
        i1Var.c = obj2;
        return m1.a(s1Var, Boolean.TRUE, null);
    }

    public final Object w(z1 z1Var, int i2, long j2, i1 i1Var) {
        AtomicReferenceArray atomicReferenceArray = z1Var.f;
        Object k2 = z1Var.k(i2);
        AtomicLongFieldUpdater atomicLongFieldUpdater = d;
        if (k2 == null) {
            if (j2 >= (atomicLongFieldUpdater.get(this) & 1152921504606846975L)) {
                if (i1Var == null) {
                    return m1.n;
                }
                if (z1Var.j(i2, k2, i1Var)) {
                    i();
                    return m1.m;
                }
            }
        } else if (k2 == m1.d && z1Var.j(i2, k2, m1.i)) {
            i();
            Object obj = atomicReferenceArray.get(i2 * 2);
            z1Var.m(i2, null);
            return obj;
        }
        while (true) {
            Object k3 = z1Var.k(i2);
            if (k3 == null || k3 == m1.e) {
                if (j2 < (atomicLongFieldUpdater.get(this) & 1152921504606846975L)) {
                    if (z1Var.j(i2, k3, m1.h)) {
                        i();
                        return m1.o;
                    }
                } else {
                    if (i1Var == null) {
                        return m1.n;
                    }
                    if (z1Var.j(i2, k3, i1Var)) {
                        i();
                        return m1.m;
                    }
                }
            } else if (k3 != m1.d) {
                b8 b8Var = m1.j;
                if (k3 == b8Var) {
                    return m1.o;
                }
                if (k3 == m1.h) {
                    return m1.o;
                }
                if (k3 == m1.l) {
                    i();
                    return m1.o;
                }
                if (k3 != m1.g && z1Var.j(i2, k3, m1.f)) {
                    boolean z = k3 instanceof uh;
                    if (z) {
                        k3 = ((uh) k3).a;
                    }
                    if (v(k3)) {
                        z1Var.n(i2, m1.i);
                        i();
                        Object obj2 = atomicReferenceArray.get(i2 * 2);
                        z1Var.m(i2, null);
                        return obj2;
                    }
                    z1Var.n(i2, b8Var);
                    z1Var.h();
                    if (z) {
                        i();
                    }
                    return m1.o;
                }
            } else if (z1Var.j(i2, k3, m1.i)) {
                i();
                Object obj3 = atomicReferenceArray.get(i2 * 2);
                z1Var.m(i2, null);
                return obj3;
            }
        }
    }

    public final int x(z1 z1Var, int i2, Object obj, long j2, Object obj2, boolean z) {
        while (true) {
            Object k2 = z1Var.k(i2);
            if (k2 == null) {
                if (!d(j2) || z) {
                    if (z) {
                        if (z1Var.j(i2, null, m1.j)) {
                            z1Var.h();
                            return 4;
                        }
                    } else {
                        if (obj2 == null) {
                            return 3;
                        }
                        if (z1Var.j(i2, null, obj2)) {
                            return 2;
                        }
                    }
                } else if (z1Var.j(i2, null, m1.d)) {
                    break;
                }
            } else {
                if (k2 != m1.e) {
                    b8 b8Var = m1.k;
                    if (k2 == b8Var) {
                        z1Var.m(i2, null);
                        return 5;
                    }
                    if (k2 == m1.h) {
                        z1Var.m(i2, null);
                        return 5;
                    }
                    if (k2 == m1.l) {
                        z1Var.m(i2, null);
                        p();
                        return 4;
                    }
                    z1Var.m(i2, null);
                    if (k2 instanceof uh) {
                        k2 = ((uh) k2).a;
                    }
                    if (u(k2, obj)) {
                        z1Var.n(i2, m1.i);
                        return 0;
                    }
                    if (z1Var.f.getAndSet((i2 * 2) + 1, b8Var) != b8Var) {
                        z1Var.l(i2, true);
                    }
                    return 5;
                }
                if (z1Var.j(i2, k2, m1.d)) {
                    break;
                }
            }
        }
        return 1;
    }
}
