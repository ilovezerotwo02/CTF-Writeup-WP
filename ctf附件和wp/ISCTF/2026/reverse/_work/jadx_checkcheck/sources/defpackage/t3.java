package defpackage;

import java.io.Closeable;
import java.util.ArrayList;
import java.util.concurrent.Executor;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.atomic.AtomicIntegerFieldUpdater;
import java.util.concurrent.atomic.AtomicLongFieldUpdater;
import java.util.concurrent.atomic.AtomicReferenceArray;
import java.util.concurrent.locks.LockSupport;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class t3 implements Executor, Closeable {
    public static final AtomicLongFieldUpdater j = AtomicLongFieldUpdater.newUpdater(t3.class, "parkedWorkersStack");
    public static final AtomicLongFieldUpdater k = AtomicLongFieldUpdater.newUpdater(t3.class, "controlState");
    public static final AtomicIntegerFieldUpdater l = AtomicIntegerFieldUpdater.newUpdater(t3.class, "_isTerminated");
    public static final b8 m = new b8("NOT_IN_STACK", 3);
    private volatile int _isTerminated;
    public final int c;
    private volatile long controlState;
    public final int d;
    public final long e;
    public final String f;
    public final b9 g;
    public final b9 h;
    public final de i;
    private volatile long parkedWorkersStack;

    public t3(int i, int i2, long j2, String str) {
        this.c = i;
        this.d = i2;
        this.e = j2;
        this.f = str;
        if (i < 1) {
            o.d("Core pool size ", i, " should be at least 1");
            throw null;
        }
        if (i2 < i) {
            o.h("Max pool size ", i2, " should be greater than or equals to core pool size ", i);
            throw null;
        }
        if (i2 > 2097150) {
            o.d("Max pool size ", i2, " should not exceed maximal supported number of threads 2097150");
            throw null;
        }
        if (j2 <= 0) {
            throw new IllegalArgumentException(("Idle worker keep alive time " + j2 + " must be positive").toString());
        }
        this.g = new b9();
        this.h = new b9();
        this.i = new de((i + 1) * 2);
        this.controlState = i << 42;
        this._isTerminated = 0;
    }

    public final int a() {
        synchronized (this.i) {
            try {
                if (l.get(this) != 0) {
                    return -1;
                }
                AtomicLongFieldUpdater atomicLongFieldUpdater = k;
                long j2 = atomicLongFieldUpdater.get(this);
                int i = (int) (j2 & 2097151);
                int i2 = i - ((int) ((j2 & 4398044413952L) >> 21));
                if (i2 < 0) {
                    i2 = 0;
                }
                if (i2 >= this.c) {
                    return 0;
                }
                if (i >= this.d) {
                    return 0;
                }
                int i3 = ((int) (atomicLongFieldUpdater.get(this) & 2097151)) + 1;
                if (i3 <= 0 || this.i.b(i3) != null) {
                    throw new IllegalArgumentException("Failed requirement.");
                }
                s3 s3Var = new s3(this, i3);
                this.i.c(i3, s3Var);
                if (i3 != ((int) (2097151 & atomicLongFieldUpdater.incrementAndGet(this)))) {
                    throw new IllegalArgumentException("Failed requirement.");
                }
                int i4 = i2 + 1;
                s3Var.start();
                return i4;
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    public final void b(Runnable runnable, ja jaVar) {
        lg mgVar;
        int i;
        ng.f.getClass();
        long nanoTime = System.nanoTime();
        if (runnable instanceof lg) {
            mgVar = (lg) runnable;
            mgVar.c = nanoTime;
            mgVar.d = jaVar;
        } else {
            mgVar = new mg(runnable, nanoTime, jaVar);
        }
        boolean z = mgVar.d.a == 1;
        AtomicLongFieldUpdater atomicLongFieldUpdater = k;
        long addAndGet = z ? atomicLongFieldUpdater.addAndGet(this, 2097152L) : 0L;
        Thread currentThread = Thread.currentThread();
        s3 s3Var = currentThread instanceof s3 ? (s3) currentThread : null;
        if (s3Var == null || s3Var.j != this) {
            s3Var = null;
        }
        if (s3Var != null && (i = s3Var.e) != 5 && (mgVar.d.a != 0 || i != 2)) {
            s3Var.i = true;
            xi xiVar = s3Var.c;
            xiVar.getClass();
            mgVar = (lg) xi.b.getAndSet(xiVar, mgVar);
            if (mgVar != null) {
                AtomicReferenceArray atomicReferenceArray = xiVar.a;
                AtomicIntegerFieldUpdater atomicIntegerFieldUpdater = xi.c;
                if (atomicIntegerFieldUpdater.get(xiVar) - xi.d.get(xiVar) != 127) {
                    if (mgVar.d.a == 1) {
                        xi.e.incrementAndGet(xiVar);
                    }
                    int i2 = atomicIntegerFieldUpdater.get(xiVar) & 127;
                    while (atomicReferenceArray.get(i2) != null) {
                        Thread.yield();
                    }
                    atomicReferenceArray.lazySet(i2, mgVar);
                    atomicIntegerFieldUpdater.incrementAndGet(xiVar);
                }
            }
            mgVar = null;
        }
        if (mgVar != null) {
            if (!(mgVar.d.a == 1 ? this.h.a(mgVar) : this.g.a(mgVar))) {
                throw new RejectedExecutionException(this.f + " was terminated");
            }
        }
        if (z) {
            if (e() || d(addAndGet)) {
                return;
            }
            e();
            return;
        }
        if (e() || d(atomicLongFieldUpdater.get(this))) {
            return;
        }
        e();
    }

    public final void c(s3 s3Var, int i, int i2) {
        while (true) {
            long j2 = j.get(this);
            int i3 = (int) (2097151 & j2);
            long j3 = (2097152 + j2) & (-2097152);
            if (i3 == i) {
                if (i2 == 0) {
                    Object c = s3Var.c();
                    while (true) {
                        if (c == m) {
                            i3 = -1;
                            break;
                        }
                        if (c == null) {
                            i3 = 0;
                            break;
                        }
                        s3 s3Var2 = (s3) c;
                        int b = s3Var2.b();
                        if (b != 0) {
                            i3 = b;
                            break;
                        }
                        c = s3Var2.c();
                    }
                } else {
                    i3 = i2;
                }
            }
            if (i3 >= 0) {
                t3 t3Var = this;
                if (j.compareAndSet(t3Var, j2, i3 | j3)) {
                    return;
                } else {
                    this = t3Var;
                }
            }
        }
    }

    /* JADX WARN: Code restructure failed: missing block: B:39:0x0081, code lost:
    
        if (r1 == null) goto L38;
     */
    @Override // java.io.Closeable, java.lang.AutoCloseable
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void close() {
        /*
            r8 = this;
            java.util.concurrent.atomic.AtomicIntegerFieldUpdater r0 = defpackage.t3.l
            r1 = 0
            r2 = 1
            boolean r0 = r0.compareAndSet(r8, r1, r2)
            if (r0 != 0) goto Lb
            return
        Lb:
            java.lang.Thread r0 = java.lang.Thread.currentThread()
            boolean r1 = r0 instanceof defpackage.s3
            r3 = 0
            if (r1 == 0) goto L17
            s3 r0 = (defpackage.s3) r0
            goto L18
        L17:
            r0 = r3
        L18:
            if (r0 == 0) goto L1e
            t3 r1 = r0.j
            if (r1 == r8) goto L1f
        L1e:
            r0 = r3
        L1f:
            de r1 = r8.i
            monitor-enter(r1)
            java.util.concurrent.atomic.AtomicLongFieldUpdater r4 = defpackage.t3.k     // Catch: java.lang.Throwable -> Lbb
            long r4 = r4.get(r8)     // Catch: java.lang.Throwable -> Lbb
            r6 = 2097151(0x1fffff, double:1.0361303E-317)
            long r4 = r4 & r6
            int r4 = (int) r4
            monitor-exit(r1)
            if (r2 > r4) goto L71
            r1 = r2
        L31:
            de r5 = r8.i
            java.lang.Object r5 = r5.b(r1)
            r5.getClass()
            s3 r5 = (defpackage.s3) r5
            if (r5 == r0) goto L6c
        L3e:
            boolean r6 = r5.isAlive()
            if (r6 == 0) goto L4d
            java.util.concurrent.locks.LockSupport.unpark(r5)
            r6 = 10000(0x2710, double:4.9407E-320)
            r5.join(r6)
            goto L3e
        L4d:
            xi r5 = r5.c
            b9 r6 = r8.h
            r5.getClass()
            java.util.concurrent.atomic.AtomicReferenceFieldUpdater r7 = defpackage.xi.b
            java.lang.Object r7 = r7.getAndSet(r5, r3)
            lg r7 = (defpackage.lg) r7
            if (r7 == 0) goto L61
            r6.a(r7)
        L61:
            lg r7 = r5.a()
            if (r7 != 0) goto L68
            goto L6c
        L68:
            r6.a(r7)
            goto L61
        L6c:
            if (r1 == r4) goto L71
            int r1 = r1 + 1
            goto L31
        L71:
            b9 r1 = r8.h
            r1.b()
            b9 r1 = r8.g
            r1.b()
        L7b:
            if (r0 == 0) goto L83
            lg r1 = r0.a(r2)
            if (r1 != 0) goto Laa
        L83:
            b9 r1 = r8.g
            java.lang.Object r1 = r1.d()
            lg r1 = (defpackage.lg) r1
            if (r1 != 0) goto Laa
            b9 r1 = r8.h
            java.lang.Object r1 = r1.d()
            lg r1 = (defpackage.lg) r1
            if (r1 != 0) goto Laa
            if (r0 == 0) goto L9d
            r1 = 5
            r0.h(r1)
        L9d:
            java.util.concurrent.atomic.AtomicLongFieldUpdater r0 = defpackage.t3.j
            r1 = 0
            r0.set(r8, r1)
            java.util.concurrent.atomic.AtomicLongFieldUpdater r0 = defpackage.t3.k
            r0.set(r8, r1)
            return
        Laa:
            r1.run()     // Catch: java.lang.Throwable -> Lae
            goto L7b
        Lae:
            r1 = move-exception
            java.lang.Thread r3 = java.lang.Thread.currentThread()
            java.lang.Thread$UncaughtExceptionHandler r4 = r3.getUncaughtExceptionHandler()
            r4.uncaughtException(r3, r1)
            goto L7b
        Lbb:
            r8 = move-exception
            monitor-exit(r1)
            throw r8
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.t3.close():void");
    }

    public final boolean d(long j2) {
        int i = ((int) (2097151 & j2)) - ((int) ((j2 & 4398044413952L) >> 21));
        if (i < 0) {
            i = 0;
        }
        int i2 = this.c;
        if (i < i2) {
            int a = a();
            if (a == 1 && i2 > 1) {
                a();
            }
            if (a > 0) {
                return true;
            }
        }
        return false;
    }

    public final boolean e() {
        t3 t3Var;
        b8 b8Var;
        int i;
        while (true) {
            long j2 = j.get(this);
            s3 s3Var = (s3) this.i.b((int) (2097151 & j2));
            if (s3Var == null) {
                s3Var = null;
                t3Var = this;
            } else {
                long j3 = (2097152 + j2) & (-2097152);
                Object c = s3Var.c();
                while (true) {
                    b8Var = m;
                    if (c == b8Var) {
                        i = -1;
                        break;
                    }
                    if (c == null) {
                        i = 0;
                        break;
                    }
                    s3 s3Var2 = (s3) c;
                    i = s3Var2.b();
                    if (i != 0) {
                        break;
                    }
                    c = s3Var2.c();
                    j2 = j2;
                }
                if (i >= 0) {
                    t3 t3Var2 = this;
                    boolean compareAndSet = j.compareAndSet(t3Var2, j2, i | j3);
                    t3Var = t3Var2;
                    if (compareAndSet) {
                        s3Var.g(b8Var);
                    }
                    this = t3Var;
                } else {
                    continue;
                }
            }
            if (s3Var == null) {
                return false;
            }
            if (s3.k.compareAndSet(s3Var, -1, 0)) {
                LockSupport.unpark(s3Var);
                return true;
            }
            this = t3Var;
        }
    }

    @Override // java.util.concurrent.Executor
    public final void execute(Runnable runnable) {
        b(runnable, ng.g);
    }

    public final String toString() {
        ArrayList arrayList = new ArrayList();
        de deVar = this.i;
        int a = deVar.a();
        int i = 0;
        int i2 = 0;
        int i3 = 0;
        int i4 = 0;
        int i5 = 0;
        for (int i6 = 1; i6 < a; i6++) {
            s3 s3Var = (s3) deVar.b(i6);
            if (s3Var != null) {
                xi xiVar = s3Var.c;
                xiVar.getClass();
                int i7 = xi.b.get(xiVar) != null ? (xi.c.get(xiVar) - xi.d.get(xiVar)) + 1 : xi.c.get(xiVar) - xi.d.get(xiVar);
                int f = d6.f(s3Var.e);
                if (f == 0) {
                    i++;
                    StringBuilder sb = new StringBuilder();
                    sb.append(i7);
                    sb.append('c');
                    arrayList.add(sb.toString());
                } else if (f == 1) {
                    i2++;
                    StringBuilder sb2 = new StringBuilder();
                    sb2.append(i7);
                    sb2.append('b');
                    arrayList.add(sb2.toString());
                } else if (f == 2) {
                    i3++;
                } else if (f == 3) {
                    i4++;
                    if (i7 > 0) {
                        StringBuilder sb3 = new StringBuilder();
                        sb3.append(i7);
                        sb3.append('d');
                        arrayList.add(sb3.toString());
                    }
                } else if (f == 4) {
                    i5++;
                }
            }
        }
        long j2 = k.get(this);
        StringBuilder sb4 = new StringBuilder();
        sb4.append(this.f);
        sb4.append('@');
        sb4.append(g4.d(this));
        sb4.append("[Pool Size {core = ");
        int i8 = this.c;
        sb4.append(i8);
        sb4.append(", max = ");
        sb4.append(this.d);
        sb4.append("}, Worker States {CPU = ");
        sb4.append(i);
        sb4.append(", blocking = ");
        sb4.append(i2);
        sb4.append(", parked = ");
        sb4.append(i3);
        sb4.append(", dormant = ");
        sb4.append(i4);
        sb4.append(", terminated = ");
        sb4.append(i5);
        sb4.append("}, running workers queues = ");
        sb4.append(arrayList);
        sb4.append(", global CPU queue size = ");
        sb4.append(this.g.c());
        sb4.append(", global blocking queue size = ");
        sb4.append(this.h.c());
        sb4.append(", Control State {created workers= ");
        sb4.append((int) (2097151 & j2));
        sb4.append(", blocking tasks = ");
        sb4.append((int) ((4398044413952L & j2) >> 21));
        sb4.append(", CPUs acquired = ");
        sb4.append(i8 - ((int) ((j2 & 9223367638808264704L) >> 42)));
        sb4.append("}]");
        return sb4.toString();
    }
}
