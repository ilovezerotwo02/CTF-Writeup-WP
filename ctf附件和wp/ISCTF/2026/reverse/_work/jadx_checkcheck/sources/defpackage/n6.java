package defpackage;

import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Bundle;
import android.os.Trace;
import android.util.Log;
import android.util.SparseArray;
import io.flutter.embedding.engine.FlutterJNI;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class n6 {
    public k6 a;
    public q6 b;
    public y7 c;
    public qc d;
    public pe e;
    public m6 f;
    public boolean g;
    public boolean h;
    public boolean j;
    public Integer k;
    public final l6 l = new l6(0, this);
    public boolean i = false;

    public n6(k6 k6Var) {
        this.a = k6Var;
    }

    public final void a(x6 x6Var) {
        String b = this.a.b();
        if (b == null || b.isEmpty()) {
            b = (String) ((k7) p0.z().d).e.b;
        }
        y3 y3Var = new y3(b, this.a.e());
        String f = this.a.f();
        if (f == null) {
            k6 k6Var = this.a;
            k6Var.getClass();
            f = d(k6Var.getIntent());
            if (f == null) {
                f = "/";
            }
        }
        x6Var.b = y3Var;
        x6Var.c = f;
        x6Var.d = (List) this.a.getIntent().getSerializableExtra("dart_entrypoint_args");
    }

    public final void b() {
        boolean i = this.a.i();
        k6 k6Var = this.a;
        if (i) {
            throw new AssertionError("The internal FlutterEngine created by " + k6Var + " has been attached to by another activity. To persist a FlutterEngine beyond the ownership of this activity, explicitly create a FlutterEngine");
        }
        k6Var.getClass();
        Log.w("FlutterActivity", "FlutterActivity " + k6Var + " connection to the engine " + k6Var.b.b + " evicted by another attaching activity");
        n6 n6Var = k6Var.b;
        if (n6Var != null) {
            n6Var.e();
            k6Var.b.f();
        }
    }

    public final void c() {
        if (this.a != null) {
            return;
        }
        o.b("Cannot execute method on a destroyed FlutterActivityAndFragmentDelegate.");
    }

    public final String d(Intent intent) {
        boolean z;
        Uri data;
        k6 k6Var = this.a;
        k6Var.getClass();
        try {
            Bundle g = k6Var.g();
            z = (g == null || !g.containsKey("flutter_deeplinking_enabled")) ? true : g.getBoolean("flutter_deeplinking_enabled");
        } catch (PackageManager.NameNotFoundException unused) {
            z = false;
        }
        if (!z || (data = intent.getData()) == null) {
            return null;
        }
        return data.toString();
    }

    public final void e() {
        c();
        if (this.f != null) {
            this.c.getViewTreeObserver().removeOnPreDrawListener(this.f);
            this.f = null;
        }
        y7 y7Var = this.c;
        if (y7Var != null) {
            y7Var.a();
            y7 y7Var2 = this.c;
            y7Var2.g.remove(this.l);
        }
    }

    public final void f() {
        if (this.j) {
            c();
            this.a.getClass();
            this.a.getClass();
            k6 k6Var = this.a;
            k6Var.getClass();
            boolean isChangingConfigurations = k6Var.isChangingConfigurations();
            q6 q6Var = this.b;
            if (isChangingConfigurations) {
                s6 s6Var = q6Var.d;
                if (s6Var.e()) {
                    ch.b("FlutterEngineConnectionRegistry#detachFromActivityForConfigChanges");
                    try {
                        s6Var.g = true;
                        for (fd fdVar : s6Var.d.values()) {
                            fdVar.b.c.remove(fdVar);
                            fdVar.b = null;
                        }
                        s6Var.c();
                        Trace.endSection();
                    } finally {
                    }
                } else {
                    Log.e("FlutterEngineCxnRegstry", "Attempted to detach plugins from an Activity when no Activity was attached.");
                }
            } else {
                q6Var.d.b();
            }
            qc qcVar = this.d;
            if (qcVar != null) {
                qcVar.b.e = null;
                this.d = null;
            }
            pe peVar = this.e;
            if (peVar != null) {
                peVar.c.d = null;
                peVar.a = null;
                this.e = null;
            }
            this.a.getClass();
            q6 q6Var2 = this.b;
            if (q6Var2 != null) {
                ya yaVar = q6Var2.g;
                yaVar.a(1, yaVar.c);
            }
            if (this.a.i()) {
                q6 q6Var3 = this.b;
                FlutterJNI flutterJNI = q6Var3.a;
                Iterator it = q6Var3.v.iterator();
                while (it.hasNext()) {
                    ((p6) it.next()).b();
                }
                s6 s6Var2 = q6Var3.d;
                s6Var2.d();
                HashMap hashMap = s6Var2.a;
                Iterator it2 = new HashSet(hashMap.keySet()).iterator();
                while (it2.hasNext()) {
                    Class cls = (Class) it2.next();
                    fd fdVar2 = (fd) hashMap.get(cls);
                    if (fdVar2 != null) {
                        ch.b("FlutterEngineConnectionRegistry#remove ".concat(cls.getSimpleName()));
                        try {
                            if (s6Var2.e()) {
                                fdVar2.b.c.remove(fdVar2);
                                fdVar2.b = null;
                            }
                            s6Var2.d.remove(cls);
                            hashMap.remove(cls);
                            Trace.endSection();
                        } finally {
                        }
                    }
                }
                hashMap.clear();
                bd bdVar = q6Var3.s;
                SparseArray sparseArray = bdVar.m;
                while (sparseArray.size() > 0) {
                    bdVar.w.n(sparseArray.keyAt(0));
                }
                ad adVar = q6Var3.t;
                SparseArray sparseArray2 = adVar.i;
                while (sparseArray2.size() > 0) {
                    adVar.p.n(sparseArray2.keyAt(0));
                }
                q6Var3.c.c.setPlatformMessageHandler(null);
                flutterJNI.removeEngineLifecycleListener(q6Var3.x);
                flutterJNI.setDeferredComponentManager(null);
                flutterJNI.detachFromNativeAndReleaseResources();
                p0.z().getClass();
                q6.z.remove(Long.valueOf(q6Var3.w));
                if (this.a.d() != null) {
                    if (z6.c == null) {
                        z6.c = new z6(1);
                    }
                    z6 z6Var = z6.c;
                    z6Var.a.remove(this.a.d());
                }
                this.b = null;
            }
            this.j = false;
        }
    }
}
