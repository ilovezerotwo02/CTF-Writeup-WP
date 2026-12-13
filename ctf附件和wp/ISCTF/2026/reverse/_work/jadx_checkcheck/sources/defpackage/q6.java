package defpackage;

import android.content.Context;
import android.content.pm.PackageManager;
import android.content.res.AssetManager;
import android.os.Trace;
import android.util.Log;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.embedding.engine.renderer.e;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q6 {
    public static long y = 1;
    public static final HashMap z = new HashMap();
    public final FlutterJNI a;
    public final e b;
    public final z3 c;
    public final s6 d;
    public final ib e;
    public final q0 f;
    public final ya g;
    public final b0 h;
    public final y0 i;
    public final y0 j;
    public final fe k;
    public final p0 l;
    public final b0 m;
    public final b0 n;
    public final ve o;
    public final nf p;
    public final ia q;
    public final p0 r;
    public final bd s;
    public final ad t;
    public final p0 u;
    public final long w;
    public final HashSet v = new HashSet();
    public final o6 x = new o6(this);

    public q6(Context context, FlutterJNI flutterJNI, bd bdVar, boolean z2, boolean z3) {
        AssetManager assets;
        long j = y;
        y = 1 + j;
        this.w = j;
        z.put(Long.valueOf(j), this);
        boolean z4 = false;
        try {
            assets = context.createPackageContext(context.getPackageName(), 0).getAssets();
        } catch (PackageManager.NameNotFoundException unused) {
            assets = context.getAssets();
        }
        p0 z5 = p0.z();
        if (flutterJNI == null) {
            Object obj = z5.e;
            flutterJNI = new FlutterJNI();
        }
        this.a = flutterJNI;
        z3 z3Var = new z3(flutterJNI, assets, this.w);
        this.c = z3Var;
        flutterJNI.setPlatformMessageHandler(z3Var.f);
        p0.z().getClass();
        this.f = new q0(z3Var, flutterJNI);
        new n0(z3Var);
        this.g = new ya(z3Var);
        p0 p0Var = new p0(z3Var, 7);
        this.h = new b0(z3Var, 10);
        this.i = new y0(z3Var, 1);
        this.j = new y0(z3Var, 0);
        this.l = new p0(z3Var, 12);
        p0 p0Var2 = new p0(z3Var, context.getPackageManager());
        this.k = new fe(z3Var, z3);
        this.m = new b0(z3Var, 26);
        this.n = new b0(z3Var, 28);
        ve veVar = new ve(z3Var);
        this.o = veVar;
        this.p = new nf(z3Var);
        this.q = new ia(z3Var);
        this.r = new p0(z3Var, 17);
        ib ibVar = new ib(context, p0Var);
        this.e = ibVar;
        k7 k7Var = (k7) z5.d;
        if (!flutterJNI.isAttached()) {
            k7Var.d(context.getApplicationContext());
            k7Var.a(context, null);
        }
        ad adVar = new ad();
        adVar.c = bdVar.c;
        adVar.f = flutterJNI;
        bdVar.f = flutterJNI;
        flutterJNI.addEngineLifecycleListener(this.x);
        flutterJNI.setPlatformViewsController(bdVar);
        flutterJNI.setPlatformViewsController2(adVar);
        flutterJNI.setLocalizationPlugin(ibVar);
        z5.getClass();
        flutterJNI.setDeferredComponentManager(null);
        flutterJNI.setSettingsChannel(veVar);
        if (!flutterJNI.isAttached()) {
            flutterJNI.attachToNative();
            if (!flutterJNI.isAttached()) {
                throw new RuntimeException("FlutterEngine failed to attach to its native Object reference.");
            }
        }
        this.b = new e(flutterJNI);
        this.s = bdVar;
        this.t = adVar;
        p0 p0Var3 = new p0(13, z4);
        p0Var3.d = bdVar;
        p0Var3.e = adVar;
        this.u = p0Var3;
        context.getApplicationContext();
        s6 s6Var = new s6(this, k7Var);
        this.d = s6Var;
        ibVar.b(context.getResources().getConfiguration());
        if (z2) {
            Objects.requireNonNull(k7Var.e);
            p9.t(this);
        }
        p9.c(context, this);
        fd fdVar = new fd(p0Var2);
        HashMap hashMap = s6Var.a;
        ch.b("FlutterEngineConnectionRegistry#add ".concat(fd.class.getSimpleName()));
        try {
            if (hashMap.containsKey(fd.class)) {
                Log.w("FlutterEngineCxnRegstry", "Attempted to register plugin (" + fdVar + ") but it was already registered with this FlutterEngine (" + s6Var.b + ").");
            } else {
                hashMap.put(fd.class, fdVar);
                s6Var.d.put(fd.class, fdVar);
                if (s6Var.e()) {
                    r6 r6Var = s6Var.f;
                    fdVar.b = r6Var;
                    r6Var.c.add(fdVar);
                }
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
}
