package defpackage;

import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.LockSupport;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class h4 extends h5 implements Runnable {
    private static volatile Thread _thread;
    private static volatile int debugStatus;
    public static final h4 k;
    public static final long l;

    static {
        Long l2;
        h4 h4Var = new h4();
        k = h4Var;
        h4Var.g(false);
        try {
            l2 = Long.getLong("kotlinx.coroutines.DefaultExecutor.keepAlive", 1000L);
        } catch (SecurityException unused) {
            l2 = 1000L;
        }
        l = TimeUnit.MILLISECONDS.toNanos(l2.longValue());
    }

    @Override // defpackage.h5
    public final void e(Runnable runnable) {
        if (debugStatus == 4) {
            throw new RejectedExecutionException("DefaultExecutor was shut down. This error indicates that Dispatchers.shutdown() was invoked prior to completion of exiting coroutines, leaving coroutines in incomplete state. Please refer to Dispatchers.shutdown documentation for more details");
        }
        super.e(runnable);
    }

    @Override // defpackage.h5
    public final Thread f() {
        Thread thread;
        Thread thread2 = _thread;
        if (thread2 != null) {
            return thread2;
        }
        synchronized (this) {
            thread = _thread;
            if (thread == null) {
                thread = new Thread(this, "kotlinx.coroutines.DefaultExecutor");
                _thread = thread;
                thread.setDaemon(true);
                thread.start();
            }
        }
        return thread;
    }

    public final synchronized void n() {
        int i = debugStatus;
        if (i == 2 || i == 3) {
            debugStatus = 3;
            h5.h.set(this, null);
            h5.i.set(this, null);
            notifyAll();
        }
    }

    @Override // java.lang.Runnable
    public final void run() {
        boolean k2;
        yg.a.set(this);
        try {
            synchronized (this) {
                int i = debugStatus;
                if (i == 2 || i == 3) {
                    if (k2) {
                        return;
                    } else {
                        return;
                    }
                }
                debugStatus = 1;
                notifyAll();
                long j = Long.MAX_VALUE;
                while (true) {
                    Thread.interrupted();
                    long l2 = l();
                    if (l2 == Long.MAX_VALUE) {
                        long nanoTime = System.nanoTime();
                        if (j == Long.MAX_VALUE) {
                            j = l + nanoTime;
                        }
                        long j2 = j - nanoTime;
                        if (j2 <= 0) {
                            _thread = null;
                            n();
                            if (k()) {
                                return;
                            }
                            f();
                            return;
                        }
                        if (l2 > j2) {
                            l2 = j2;
                        }
                    } else {
                        j = Long.MAX_VALUE;
                    }
                    if (l2 > 0) {
                        int i2 = debugStatus;
                        if (i2 == 2 || i2 == 3) {
                            _thread = null;
                            n();
                            if (k()) {
                                return;
                            }
                            f();
                            return;
                        }
                        LockSupport.parkNanos(this, l2);
                    }
                }
            }
        } finally {
            _thread = null;
            n();
            if (!k()) {
                f();
            }
        }
    }

    @Override // defpackage.h5
    public final void shutdown() {
        debugStatus = 4;
        super.shutdown();
    }
}
