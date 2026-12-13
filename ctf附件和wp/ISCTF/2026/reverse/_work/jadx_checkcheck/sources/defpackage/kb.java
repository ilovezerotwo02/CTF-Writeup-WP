package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class kb {
    public static final AtomicReferenceFieldUpdater c = AtomicReferenceFieldUpdater.newUpdater(kb.class, Object.class, "_next");
    public static final AtomicReferenceFieldUpdater d = AtomicReferenceFieldUpdater.newUpdater(kb.class, Object.class, "_prev");
    public static final AtomicReferenceFieldUpdater e = AtomicReferenceFieldUpdater.newUpdater(kb.class, Object.class, "_removedRef");
    private volatile Object _next = this;
    private volatile Object _prev = this;
    private volatile Object _removedRef;

    /* JADX WARN: Code restructure failed: missing block: B:21:0x003e, code lost:
    
        r6 = ((defpackage.yd) r6).a;
     */
    /* JADX WARN: Code restructure failed: missing block: B:23:0x0046, code lost:
    
        if (r5.compareAndSet(r4, r3, r6) == false) goto L29;
     */
    /* JADX WARN: Code restructure failed: missing block: B:25:0x004e, code lost:
    
        if (r5.get(r4) == r3) goto L51;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final defpackage.kb i() {
        /*
            r9 = this;
        L0:
            java.util.concurrent.atomic.AtomicReferenceFieldUpdater r0 = defpackage.kb.d
            java.lang.Object r1 = r0.get(r9)
            kb r1 = (defpackage.kb) r1
            r2 = 0
            r3 = r1
        La:
            r4 = r2
        Lb:
            java.util.concurrent.atomic.AtomicReferenceFieldUpdater r5 = defpackage.kb.c
            java.lang.Object r6 = r5.get(r3)
            if (r6 != r9) goto L24
            if (r1 != r3) goto L16
            goto L2d
        L16:
            boolean r2 = r0.compareAndSet(r9, r1, r3)
            if (r2 == 0) goto L1d
            goto L2d
        L1d:
            java.lang.Object r2 = r0.get(r9)
            if (r2 == r1) goto L16
            goto L0
        L24:
            boolean r7 = r9.m()
            if (r7 == 0) goto L2b
            return r2
        L2b:
            if (r6 != 0) goto L2e
        L2d:
            return r3
        L2e:
            boolean r7 = r6 instanceof defpackage.x0
            if (r7 == 0) goto L38
            x0 r6 = (defpackage.x0) r6
            r6.b(r3)
            goto L0
        L38:
            boolean r7 = r6 instanceof defpackage.yd
            if (r7 == 0) goto L58
            if (r4 == 0) goto L51
            yd r6 = (defpackage.yd) r6
            kb r6 = r6.a
        L42:
            boolean r7 = r5.compareAndSet(r4, r3, r6)
            if (r7 == 0) goto L4a
            r3 = r4
            goto La
        L4a:
            java.lang.Object r7 = r5.get(r4)
            if (r7 == r3) goto L42
            goto L0
        L51:
            java.lang.Object r3 = r0.get(r3)
            kb r3 = (defpackage.kb) r3
            goto Lb
        L58:
            r6.getClass()
            r4 = r6
            kb r4 = (defpackage.kb) r4
            r8 = r4
            r4 = r3
            r3 = r8
            goto Lb
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.kb.i():kb");
    }

    public final void j(kb kbVar) {
        while (true) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = d;
            kb kbVar2 = (kb) atomicReferenceFieldUpdater.get(kbVar);
            if (k() != kbVar) {
                return;
            }
            while (!atomicReferenceFieldUpdater.compareAndSet(kbVar, kbVar2, this)) {
                if (atomicReferenceFieldUpdater.get(kbVar) != kbVar2) {
                    break;
                }
            }
            if (m()) {
                kbVar.i();
                return;
            }
            return;
        }
    }

    public final Object k() {
        while (true) {
            Object obj = c.get(this);
            if (!(obj instanceof x0)) {
                return obj;
            }
            ((x0) obj).b(this);
        }
    }

    public final kb l() {
        Object k = k();
        yd ydVar = k instanceof yd ? (yd) k : null;
        if (ydVar != null) {
            return ydVar.a;
        }
        k.getClass();
        return (kb) k;
    }

    public boolean m() {
        return k() instanceof yd;
    }

    public String toString() {
        return new jb(this) + '@' + g4.d(this);
    }
}
