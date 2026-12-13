package defpackage;

import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;
import java.util.concurrent.atomic.AtomicLongFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class s3 extends Thread {
    public static final AtomicIntegerFieldUpdater k = AtomicIntegerFieldUpdater.newUpdater(s3.class, "workerCtl");
    public final xi c;
    public final vd d;
    public int e;
    public long f;
    public long g;
    public int h;
    public boolean i;
    private volatile int indexInArray;
    public final /* synthetic */ t3 j;
    private volatile Object nextParkedWorker;
    private volatile int workerCtl;

    public s3(t3 t3Var, int i) {
        this.j = t3Var;
        setDaemon(true);
        this.c = new xi();
        this.d = new vd();
        this.e = 4;
        this.nextParkedWorker = t3.m;
        d dVar = td.c;
        this.h = td.c.a().nextInt();
        f(i);
    }

    public final lg a(boolean z) {
        lg e;
        lg e2;
        long j;
        int i = this.e;
        t3 t3Var = this.j;
        lg lgVar = null;
        xi xiVar = this.c;
        if (i != 1) {
            AtomicLongFieldUpdater atomicLongFieldUpdater = t3.k;
            do {
                j = atomicLongFieldUpdater.get(t3Var);
                if (((int) ((9223367638808264704L & j) >> 42)) == 0) {
                    xiVar.getClass();
                    loop1: while (true) {
                        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = xi.b;
                        lg lgVar2 = (lg) atomicReferenceFieldUpdater.get(xiVar);
                        if (lgVar2 != null && lgVar2.d.a == 1) {
                            while (!atomicReferenceFieldUpdater.compareAndSet(xiVar, lgVar2, null)) {
                                if (atomicReferenceFieldUpdater.get(xiVar) != lgVar2) {
                                    break;
                                }
                            }
                            lgVar = lgVar2;
                            break loop1;
                        }
                    }
                    int i2 = xi.d.get(xiVar);
                    int i3 = xi.c.get(xiVar);
                    while (true) {
                        if (i2 == i3 || xi.e.get(xiVar) == 0) {
                            break;
                        }
                        i3--;
                        lg b = xiVar.b(i3, true);
                        if (b != null) {
                            lgVar = b;
                            break;
                        }
                    }
                    if (lgVar != null) {
                        return lgVar;
                    }
                    lg lgVar3 = (lg) t3Var.h.d();
                    return lgVar3 == null ? i(1) : lgVar3;
                }
            } while (!t3.k.compareAndSet(t3Var, j, j - 4398046511104L));
            this.e = 1;
        }
        if (z) {
            boolean z2 = d(t3Var.c * 2) == 0;
            if (z2 && (e2 = e()) != null) {
                return e2;
            }
            xiVar.getClass();
            lg lgVar4 = (lg) xi.b.getAndSet(xiVar, null);
            if (lgVar4 == null) {
                lgVar4 = xiVar.a();
            }
            if (lgVar4 != null) {
                return lgVar4;
            }
            if (!z2 && (e = e()) != null) {
                return e;
            }
        } else {
            lg e3 = e();
            if (e3 != null) {
                return e3;
            }
        }
        return i(3);
    }

    public final int b() {
        return this.indexInArray;
    }

    public final Object c() {
        return this.nextParkedWorker;
    }

    public final int d(int i) {
        int i2 = this.h;
        int i3 = i2 ^ (i2 << 13);
        int i4 = i3 ^ (i3 >> 17);
        int i5 = i4 ^ (i4 << 5);
        this.h = i5;
        int i6 = i - 1;
        return (i6 & i) == 0 ? i6 & i5 : (Integer.MAX_VALUE & i5) % i;
    }

    public final lg e() {
        int d = d(2);
        t3 t3Var = this.j;
        b9 b9Var = t3Var.h;
        b9 b9Var2 = t3Var.g;
        if (d == 0) {
            lg lgVar = (lg) b9Var2.d();
            return lgVar != null ? lgVar : (lg) b9Var.d();
        }
        lg lgVar2 = (lg) b9Var.d();
        return lgVar2 != null ? lgVar2 : (lg) b9Var2.d();
    }

    public final void f(int i) {
        StringBuilder sb = new StringBuilder();
        sb.append(this.j.f);
        sb.append("-worker-");
        sb.append(i == 0 ? "TERMINATED" : String.valueOf(i));
        setName(sb.toString());
        this.indexInArray = i;
    }

    public final void g(Object obj) {
        this.nextParkedWorker = obj;
    }

    public final boolean h(int i) {
        int i2 = this.e;
        boolean z = i2 == 1;
        if (z) {
            t3.k.addAndGet(this.j, 4398046511104L);
        }
        if (i2 != i) {
            this.e = i;
        }
        return z;
    }

    public final lg i(int i) {
        long j;
        lg lgVar;
        long j2;
        long j3;
        lg lgVar2;
        AtomicLongFieldUpdater atomicLongFieldUpdater = t3.k;
        t3 t3Var = this.j;
        int i2 = (int) (atomicLongFieldUpdater.get(t3Var) & 2097151);
        lg lgVar3 = null;
        if (i2 < 2) {
            return null;
        }
        int d = d(i2);
        int i3 = 0;
        long j4 = Long.MAX_VALUE;
        while (i3 < i2) {
            d++;
            if (d > i2) {
                d = 1;
            }
            s3 s3Var = (s3) t3Var.i.b(d);
            if (s3Var != null && s3Var != this) {
                xi xiVar = s3Var.c;
                if (i == 3) {
                    lgVar = xiVar.a();
                    j = 0;
                } else {
                    xiVar.getClass();
                    int i4 = xi.d.get(xiVar);
                    int i5 = xi.c.get(xiVar);
                    boolean z = i == 1;
                    while (true) {
                        if (i4 == i5) {
                            j = 0;
                            break;
                        }
                        j = 0;
                        if (!z || xi.e.get(xiVar) != 0) {
                            int i6 = i4 + 1;
                            lgVar = xiVar.b(i4, z);
                            if (lgVar != null) {
                                break;
                            }
                            i4 = i6;
                        } else {
                            break;
                        }
                    }
                    lgVar = lgVar3;
                }
                vd vdVar = this.d;
                if (lgVar != null) {
                    vdVar.c = lgVar;
                    lgVar2 = lgVar3;
                    j3 = -1;
                    j2 = -1;
                } else {
                    while (true) {
                        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = xi.b;
                        lg lgVar4 = (lg) atomicReferenceFieldUpdater.get(xiVar);
                        if (lgVar4 == null) {
                            j2 = -1;
                            break;
                        }
                        j2 = -1;
                        if (((lgVar4.d.a == 1 ? 1 : 2) & i) == 0) {
                            break;
                        }
                        ng.f.getClass();
                        xi xiVar2 = xiVar;
                        long nanoTime = System.nanoTime() - lgVar4.c;
                        long j5 = ng.b;
                        if (nanoTime < j5) {
                            j3 = j5 - nanoTime;
                            lgVar2 = null;
                            break;
                        }
                        do {
                            lgVar2 = null;
                            if (atomicReferenceFieldUpdater.compareAndSet(xiVar2, lgVar4, null)) {
                                vdVar.c = lgVar4;
                                j3 = -1;
                                break;
                            }
                        } while (atomicReferenceFieldUpdater.get(xiVar2) == lgVar4);
                        xiVar = xiVar2;
                        lgVar3 = null;
                    }
                    j3 = -2;
                    lgVar2 = lgVar3;
                }
                if (j3 == j2) {
                    lg lgVar5 = (lg) vdVar.c;
                    vdVar.c = lgVar2;
                    return lgVar5;
                }
                if (j3 > j) {
                    j4 = Math.min(j4, j3);
                }
            }
            i3++;
            lgVar3 = null;
        }
        if (j4 == Long.MAX_VALUE) {
            j4 = 0;
        }
        this.g = j4;
        return null;
    }

    /* JADX WARN: Code restructure failed: missing block: B:82:0x0004, code lost:
    
        continue;
     */
    @Override // java.lang.Thread, java.lang.Runnable
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void run() {
        /*
            Method dump skipped, instructions count: 392
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.s3.run():void");
    }
}
