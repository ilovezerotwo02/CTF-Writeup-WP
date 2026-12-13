package defpackage;

import java.util.concurrent.atomic.AtomicLongFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceArray;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z1 extends ne {
    public final k1 e;
    public final AtomicReferenceArray f;

    public z1(long j, z1 z1Var, k1 k1Var, int i) {
        super(j, z1Var, i);
        this.e = k1Var;
        this.f = new AtomicReferenceArray(m1.b * 2);
    }

    @Override // defpackage.ne
    public final int f() {
        return m1.b;
    }

    /* JADX WARN: Code restructure failed: missing block: B:51:0x0047, code lost:
    
        m(r5, null);
     */
    /* JADX WARN: Code restructure failed: missing block: B:52:0x004a, code lost:
    
        if (r0 == false) goto L60;
     */
    /* JADX WARN: Code restructure failed: missing block: B:53:0x004c, code lost:
    
        r2.getClass();
     */
    /* JADX WARN: Code restructure failed: missing block: B:54:0x004f, code lost:
    
        return;
     */
    /* JADX WARN: Code restructure failed: missing block: B:55:?, code lost:
    
        return;
     */
    @Override // defpackage.ne
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void g(int r5, defpackage.m3 r6) {
        /*
            r4 = this;
            int r6 = defpackage.m1.b
            if (r5 < r6) goto L6
            r0 = 1
            goto L7
        L6:
            r0 = 0
        L7:
            if (r0 == 0) goto La
            int r5 = r5 - r6
        La:
            int r6 = r5 * 2
            java.util.concurrent.atomic.AtomicReferenceArray r1 = r4.f
            r1.get(r6)
        L11:
            java.lang.Object r6 = r4.k(r5)
            boolean r1 = r6 instanceof defpackage.th
            k1 r2 = r4.e
            r3 = 0
            if (r1 != 0) goto L50
            boolean r1 = r6 instanceof defpackage.uh
            if (r1 == 0) goto L21
            goto L50
        L21:
            b8 r1 = defpackage.m1.j
            if (r6 == r1) goto L47
            b8 r1 = defpackage.m1.k
            if (r6 != r1) goto L2a
            goto L47
        L2a:
            b8 r1 = defpackage.m1.g
            if (r6 == r1) goto L11
            b8 r1 = defpackage.m1.f
            if (r6 != r1) goto L33
            goto L11
        L33:
            b8 r4 = defpackage.m1.i
            if (r6 == r4) goto L6a
            b8 r4 = defpackage.m1.d
            if (r6 != r4) goto L3c
            goto L6a
        L3c:
            b8 r4 = defpackage.m1.l
            if (r6 != r4) goto L41
            goto L6a
        L41:
            java.lang.String r4 = "unexpected state: "
            defpackage.o.i(r4, r6)
            return
        L47:
            r4.m(r5, r3)
            if (r0 == 0) goto L6a
            r2.getClass()
            return
        L50:
            if (r0 == 0) goto L55
            b8 r1 = defpackage.m1.j
            goto L57
        L55:
            b8 r1 = defpackage.m1.k
        L57:
            boolean r6 = r4.j(r5, r6, r1)
            if (r6 == 0) goto L11
            r4.m(r5, r3)
            r6 = r0 ^ 1
            r4.l(r5, r6)
            if (r0 == 0) goto L6a
            r2.getClass()
        L6a:
            return
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.z1.g(int, m3):void");
    }

    public final boolean j(int i, Object obj, Object obj2) {
        AtomicReferenceArray atomicReferenceArray;
        int i2 = (i * 2) + 1;
        do {
            atomicReferenceArray = this.f;
            if (atomicReferenceArray.compareAndSet(i2, obj, obj2)) {
                return true;
            }
        } while (atomicReferenceArray.get(i2) == obj);
        return false;
    }

    public final Object k(int i) {
        return this.f.get((i * 2) + 1);
    }

    public final void l(int i, boolean z) {
        long j;
        AtomicLongFieldUpdater atomicLongFieldUpdater;
        long j2;
        if (z) {
            k1 k1Var = this.e;
            k1Var.getClass();
            long j3 = (this.c * m1.b) + i;
            AtomicLongFieldUpdater atomicLongFieldUpdater2 = k1.g;
            AtomicLongFieldUpdater atomicLongFieldUpdater3 = k1.f;
            if (!k1Var.r()) {
                while (atomicLongFieldUpdater3.get(k1Var) <= j3) {
                }
                int i2 = m1.c;
                int i3 = 0;
                while (true) {
                    if (i3 < i2) {
                        long j4 = atomicLongFieldUpdater3.get(k1Var);
                        if (j4 == (4611686018427387903L & atomicLongFieldUpdater2.get(k1Var)) && j4 == atomicLongFieldUpdater3.get(k1Var)) {
                            break;
                        } else {
                            i3++;
                        }
                    } else {
                        do {
                            j = atomicLongFieldUpdater2.get(k1Var);
                        } while (!atomicLongFieldUpdater2.compareAndSet(k1Var, j, (j & 4611686018427387903L) + 4611686018427387904L));
                        while (true) {
                            long j5 = atomicLongFieldUpdater3.get(k1Var);
                            atomicLongFieldUpdater = k1.g;
                            long j6 = atomicLongFieldUpdater.get(k1Var);
                            long j7 = j6 & 4611686018427387903L;
                            boolean z2 = (j6 & 4611686018427387904L) != 0;
                            if (j5 == j7 && j5 == atomicLongFieldUpdater3.get(k1Var)) {
                                break;
                            } else if (!z2) {
                                atomicLongFieldUpdater.compareAndSet(k1Var, j6, 4611686018427387904L + j7);
                            }
                        }
                        do {
                            j2 = atomicLongFieldUpdater.get(k1Var);
                        } while (!atomicLongFieldUpdater.compareAndSet(k1Var, j2, j2 & 4611686018427387903L));
                    }
                }
            }
        }
        h();
    }

    public final void m(int i, Object obj) {
        this.f.lazySet(i * 2, obj);
    }

    public final void n(int i, Object obj) {
        this.f.set((i * 2) + 1, obj);
    }
}
