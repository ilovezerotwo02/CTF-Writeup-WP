package defpackage;

import android.content.Intent;
import android.os.Trace;
import android.util.Log;
import android.view.Surface;
import io.flutter.embedding.engine.renderer.e;
import java.util.HashMap;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class s6 {
    public final q6 b;
    public final k7 c;
    public n6 e;
    public r6 f;
    public final HashMap a = new HashMap();
    public final HashMap d = new HashMap();
    public boolean g = false;

    public s6(q6 q6Var, k7 k7Var) {
        new HashMap();
        new HashMap();
        new HashMap();
        this.b = q6Var;
        this.c = k7Var;
        z6 z6Var = q6Var.s.c;
    }

    public final void a(k6 k6Var, xa xaVar) {
        this.f = new r6(k6Var, xaVar);
        Intent intent = k6Var.getIntent();
        if (intent != null ? intent.getBooleanExtra("enable-software-rendering", false) : false) {
            String str = v6.h.b;
        } else {
            boolean z = this.c.a;
        }
        q6 q6Var = this.b;
        q6Var.s.getClass();
        p0 p0Var = q6Var.u;
        e eVar = q6Var.b;
        z3 z3Var = q6Var.c;
        bd bdVar = (bd) p0Var.d;
        if (bdVar.d != null) {
            throw new AssertionError("A PlatformViewsController can only be attached to a single output target.\nattach was called while the PlatformViewsController was already attached.");
        }
        bdVar.d = k6Var;
        bdVar.g = eVar;
        bdVar.i = new b0(z3Var, 18);
        ad adVar = (ad) p0Var.e;
        if (adVar.d != null) {
            throw new AssertionError("A PlatformViewsController can only be attached to a single output target.\nattach was called while the PlatformViewsController was already attached.");
        }
        adVar.d = k6Var;
        b0 b0Var = new b0(z3Var, 17);
        adVar.g = b0Var;
        b0Var.d = adVar.p;
        bdVar.i.d = p0Var;
        for (fd fdVar : this.d.values()) {
            boolean z2 = this.g;
            r6 r6Var = this.f;
            if (z2) {
                fdVar.b = r6Var;
                r6Var.c.add(fdVar);
            } else {
                fdVar.b = r6Var;
                r6Var.c.add(fdVar);
            }
        }
        this.g = false;
    }

    public final void b() {
        if (!e()) {
            Log.e("FlutterEngineCxnRegstry", "Attempted to detach plugins from an Activity when no Activity was attached.");
            return;
        }
        ch.b("FlutterEngineConnectionRegistry#detachFromActivity");
        try {
            for (fd fdVar : this.d.values()) {
                fdVar.b.c.remove(fdVar);
                fdVar.b = null;
            }
            c();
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

    public final void c() {
        q6 q6Var = this.b;
        bd bdVar = q6Var.s;
        b0 b0Var = bdVar.i;
        if (b0Var != null) {
            b0Var.d = null;
        }
        bdVar.b();
        bdVar.i = null;
        bdVar.d = null;
        bdVar.g = null;
        ad adVar = q6Var.t;
        b0 b0Var2 = adVar.g;
        if (b0Var2 != null) {
            b0Var2.d = null;
        }
        Surface surface = adVar.m;
        if (surface != null) {
            surface.release();
            adVar.m = null;
            adVar.n = null;
        }
        adVar.g = null;
        adVar.d = null;
        this.e = null;
        this.f = null;
    }

    public final void d() {
        if (e()) {
            b();
        }
    }

    public final boolean e() {
        return this.e != null;
    }
}
