package defpackage;

import android.os.Build;
import android.os.Handler;
import android.os.Trace;
import android.util.Log;
import io.flutter.embedding.engine.FlutterJNI;
import java.nio.ByteBuffer;
import java.util.HashMap;
import java.util.List;
import java.util.WeakHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class e4 implements f1, mc {
    public final FlutterJNI c;
    public final HashMap d;
    public final HashMap e;
    public final Object f;
    public final AtomicBoolean g;
    public final HashMap h;
    public int i;
    public final b0 j;

    public e4(FlutterJNI flutterJNI) {
        p0.z().getClass();
        this.d = new HashMap();
        this.e = new HashMap();
        this.f = new Object();
        this.g = new AtomicBoolean(false);
        this.h = new HashMap();
        this.i = 1;
        this.j = new b0();
        new WeakHashMap();
        this.c = flutterJNI;
    }

    public final void a(final String str, final c4 c4Var, final ByteBuffer byteBuffer, final int i, final long j) {
        b0 b0Var = c4Var != null ? c4Var.b : null;
        String a = ch.a("PlatformChannel ScheduleHandler on " + str);
        if (Build.VERSION.SDK_INT >= 29) {
            bh.a(zi.u(a), i);
        } else {
            String u = zi.u(a);
            try {
                if (zi.m == null) {
                    zi.m = Trace.class.getMethod("asyncTraceBegin", Long.TYPE, String.class, Integer.TYPE);
                }
                zi.m.invoke(null, Long.valueOf(zi.k), u, Integer.valueOf(i));
            } catch (Exception e) {
                zi.i("asyncTraceBegin", e);
            }
        }
        Runnable runnable = new Runnable() { // from class: a4
            @Override // java.lang.Runnable
            public final void run() {
                long j2 = j;
                FlutterJNI flutterJNI = e4.this.c;
                StringBuilder sb = new StringBuilder("PlatformChannel ScheduleHandler on ");
                String str2 = str;
                sb.append(str2);
                String a2 = ch.a(sb.toString());
                int i2 = Build.VERSION.SDK_INT;
                int i3 = i;
                if (i2 >= 29) {
                    bh.b(zi.u(a2), i3);
                } else {
                    String u2 = zi.u(a2);
                    try {
                        if (zi.n == null) {
                            zi.n = Trace.class.getMethod("asyncTraceEnd", Long.TYPE, String.class, Integer.TYPE);
                        }
                        zi.n.invoke(null, Long.valueOf(zi.k), u2, Integer.valueOf(i3));
                    } catch (Exception e2) {
                        zi.i("asyncTraceEnd", e2);
                    }
                }
                try {
                    ch.b("DartMessenger#handleMessageFromDart on " + str2);
                    c4 c4Var2 = c4Var;
                    ByteBuffer byteBuffer2 = byteBuffer;
                    try {
                        if (c4Var2 != null) {
                            try {
                                try {
                                    c4Var2.a.h(byteBuffer2, new d4(flutterJNI, i3));
                                } catch (Exception e3) {
                                    Log.e("DartMessenger", "Uncaught exception in binary message listener", e3);
                                    flutterJNI.invokePlatformMessageEmptyResponseCallback(i3);
                                }
                            } catch (Error e4) {
                                Thread currentThread = Thread.currentThread();
                                if (currentThread.getUncaughtExceptionHandler() == null) {
                                    throw e4;
                                }
                                currentThread.getUncaughtExceptionHandler().uncaughtException(currentThread, e4);
                            }
                        } else {
                            flutterJNI.invokePlatformMessageEmptyResponseCallback(i3);
                        }
                        if (byteBuffer2 != null && byteBuffer2.isDirect()) {
                            byteBuffer2.limit(0);
                        }
                        Trace.endSection();
                    } finally {
                    }
                } finally {
                    flutterJNI.cleanupMessageData(j2);
                }
            }
        };
        if (b0Var == null) {
            b0Var = this.j;
        }
        ((Handler) b0Var.d).post(runnable);
    }

    @Override // defpackage.f1
    public final void b(String str, ByteBuffer byteBuffer, e1 e1Var) {
        ch.b("DartMessenger#send on ".concat(str));
        try {
            int i = this.i;
            this.i = i + 1;
            if (e1Var != null) {
                this.h.put(Integer.valueOf(i), e1Var);
            }
            FlutterJNI flutterJNI = this.c;
            if (byteBuffer == null) {
                flutterJNI.dispatchEmptyPlatformMessage(str, i);
            } else {
                flutterJNI.dispatchPlatformMessage(str, byteBuffer, byteBuffer.position(), i);
            }
            Trace.endSection();
        } catch (Throwable th) {
            try {
                Trace.endSection();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    public final void c(String str, d1 d1Var) {
        Object obj = this.f;
        if (d1Var == null) {
            synchronized (obj) {
                this.d.remove(str);
            }
            return;
        }
        synchronized (obj) {
            try {
                this.d.put(str, new c4(d1Var, null));
                List<b4> list = (List) this.e.remove(str);
                if (list == null) {
                    return;
                }
                for (b4 b4Var : list) {
                    a(str, (c4) this.d.get(str), b4Var.a, b4Var.b, b4Var.c);
                }
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    @Override // defpackage.f1
    public final void h(String str, d1 d1Var) {
        c(str, d1Var);
    }
}
