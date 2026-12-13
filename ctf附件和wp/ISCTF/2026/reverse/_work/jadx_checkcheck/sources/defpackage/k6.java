package defpackage;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Trace;
import android.util.Log;
import android.view.View;
import android.window.OnBackInvokedCallback;
import android.window.OnBackInvokedDispatcher;
import io.flutter.embedding.engine.FlutterJNI;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class k6 extends Activity implements bb {
    public static final int e = View.generateViewId();
    public boolean a = false;
    public n6 b;
    public final cb c;
    public final OnBackInvokedCallback d;

    public k6() {
        int i = Build.VERSION.SDK_INT;
        this.d = i < 33 ? null : i >= 34 ? new j6(this) : new OnBackInvokedCallback() { // from class: i6
            public final void onBackInvoked() {
                k6.this.onBackPressed();
            }
        };
        this.c = new cb(this);
    }

    @Override // defpackage.bb
    public final cb a() {
        return this.c;
    }

    public final String b() {
        String dataString;
        if ((getApplicationInfo().flags & 2) == 0 || !"android.intent.action.RUN".equals(getIntent().getAction()) || (dataString = getIntent().getDataString()) == null) {
            return null;
        }
        return dataString;
    }

    public final int c() {
        if (!getIntent().hasExtra("background_mode")) {
            return 1;
        }
        String stringExtra = getIntent().getStringExtra("background_mode");
        if (stringExtra == null) {
            throw new NullPointerException("Name is null");
        }
        if (stringExtra.equals("opaque")) {
            return 1;
        }
        if (stringExtra.equals("transparent")) {
            return 2;
        }
        throw new IllegalArgumentException("No enum constant io.flutter.embedding.android.FlutterActivityLaunchConfigs.BackgroundMode.".concat(stringExtra));
    }

    public final String d() {
        return getIntent().getStringExtra("cached_engine_id");
    }

    public final String e() {
        if (getIntent().hasExtra("dart_entrypoint")) {
            return getIntent().getStringExtra("dart_entrypoint");
        }
        try {
            Bundle g = g();
            String string = g != null ? g.getString("io.flutter.Entrypoint") : null;
            return string != null ? string : "main";
        } catch (PackageManager.NameNotFoundException unused) {
            return "main";
        }
    }

    public final String f() {
        if (getIntent().hasExtra("route")) {
            return getIntent().getStringExtra("route");
        }
        try {
            Bundle g = g();
            if (g != null) {
                return g.getString("io.flutter.InitialRoute");
            }
            return null;
        } catch (PackageManager.NameNotFoundException unused) {
            return null;
        }
    }

    public final Bundle g() {
        return getPackageManager().getActivityInfo(getComponentName(), 128).metaData;
    }

    public final void h(boolean z) {
        OnBackInvokedDispatcher onBackInvokedDispatcher;
        OnBackInvokedDispatcher onBackInvokedDispatcher2;
        if (z && !this.a) {
            if (Build.VERSION.SDK_INT >= 33) {
                onBackInvokedDispatcher2 = getOnBackInvokedDispatcher();
                onBackInvokedDispatcher2.registerOnBackInvokedCallback(0, this.d);
                this.a = true;
                return;
            }
            return;
        }
        if (z || !this.a || Build.VERSION.SDK_INT < 33) {
            return;
        }
        onBackInvokedDispatcher = getOnBackInvokedDispatcher();
        onBackInvokedDispatcher.unregisterOnBackInvokedCallback(this.d);
        this.a = false;
    }

    public final boolean i() {
        return (d() != null || this.b.g) ? getIntent().getBooleanExtra("destroy_engine_with_activity", false) : getIntent().getBooleanExtra("destroy_engine_with_activity", true);
    }

    public final boolean j() {
        return getIntent().hasExtra("enable_state_restoration") ? getIntent().getBooleanExtra("enable_state_restoration", false) : d() == null;
    }

    public final boolean k(String str) {
        n6 n6Var = this.b;
        if (n6Var == null) {
            Log.w("FlutterActivity", "FlutterActivity " + hashCode() + " " + str + " called after release.");
            return false;
        }
        if (n6Var.j) {
            return true;
        }
        Log.w("FlutterActivity", "FlutterActivity " + hashCode() + " " + str + " called after detach.");
        return false;
    }

    @Override // android.app.Activity
    public final void onActivityResult(int i, int i2, Intent intent) {
        if (k("onActivityResult")) {
            n6 n6Var = this.b;
            n6Var.c();
            if (n6Var.b == null) {
                Log.w("FlutterActivityAndFragmentDelegate", "onActivityResult() invoked before FlutterFragment was attached to an Activity.");
                return;
            }
            Objects.toString(intent);
            s6 s6Var = n6Var.b.d;
            if (!s6Var.e()) {
                Log.e("FlutterEngineCxnRegstry", "Attempted to notify ActivityAware plugins of onActivityResult, but no Activity was attached.");
                return;
            }
            ch.b("FlutterEngineConnectionRegistry#onActivityResult");
            try {
                s6Var.f.a(i, i2, intent);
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

    @Override // android.app.Activity
    public final void onBackPressed() {
        if (k("onBackPressed")) {
            n6 n6Var = this.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                q6Var.i.a.g("popRoute", null, null);
            } else {
                Log.w("FlutterActivityAndFragmentDelegate", "Invoked onBackPressed() before FlutterFragment was attached to an Activity.");
            }
        }
    }

    /* JADX WARN: Can't wrap try/catch for region: R(47:0|1|2|3|(1:7)|9|(1:11)|12|(2:14|(4:16|(1:18)|19|(2:21|22))(2:24|(4:26|(3:28|96|35)|41|(1:43)(2:44|45))(53:46|(3:48|(5:51|(1:53)|(2:55|56)(1:60)|(1:58)(1:59)|49)|61)(0)|62|(1:64)|65|(1:67)|68|(1:70)|71|(1:73)|74|(1:76)|77|(1:79)|80|(1:82)|83|(1:85)|86|(1:88)|89|(1:91)|92|(1:94)|95|(1:97)|98|(1:100)|101|(1:103)|104|(1:106)|107|(2:109|(1:111)(1:112))|113|(1:115)|116|(1:118)|119|(2:121|(1:123)(1:124))|125|(1:127)|128|(1:130)|131|(1:133)|134|(1:136)|137|(1:139)|140|(1:142)|143)))|144|145|146|(1:148)|149|150|(1:152)|153|(1:155)(1:285)|156|(2:158|(1:160)(2:161|(1:163)(1:164)))|165|(4:167|168|169|(1:171)(2:269|(2:271|272)(2:273|274)))(1:284)|172|(1:174)|175|(1:177)|(1:179)(1:268)|180|(3:182|(1:184)(1:262)|185)(3:263|(1:265)(1:267)|266)|186|(8:188|(1:190)|191|(2:193|(3:195|(1:197)|198)(2:199|200))|201|(1:203)|204|205)|206|(1:208)|209|210|211|212|(2:(1:258)(1:216)|217)(1:259)|218|(2:221|219)|222|223|(3:226|(1:228)(3:229|230|231)|224)|232|233|(5:235|(3:238|(1:240)(3:241|242|243)|236)|244|245|(2:247|(8:249|(1:251)|191|(0)|201|(0)|204|205)(2:252|253))(2:254|255))(2:256|257)|(1:(0))) */
    /* JADX WARN: Code restructure failed: missing block: B:261:0x0515, code lost:
    
        android.util.Log.e("FlutterView", "TextServicesManager not supported by device, spell check disabled.");
     */
    /* JADX WARN: Removed duplicated region for block: B:193:0x0650  */
    /* JADX WARN: Removed duplicated region for block: B:203:0x0694  */
    @Override // android.app.Activity
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void onCreate(android.os.Bundle r18) {
        /*
            Method dump skipped, instructions count: 1745
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k6.onCreate(android.os.Bundle):void");
    }

    @Override // android.app.Activity
    public final void onDestroy() {
        OnBackInvokedDispatcher onBackInvokedDispatcher;
        super.onDestroy();
        if (k("onDestroy")) {
            this.b.e();
            this.b.f();
        }
        if (Build.VERSION.SDK_INT >= 33) {
            onBackInvokedDispatcher = getOnBackInvokedDispatcher();
            onBackInvokedDispatcher.unregisterOnBackInvokedCallback(this.d);
            this.a = false;
        }
        n6 n6Var = this.b;
        if (n6Var != null) {
            n6Var.a = null;
            n6Var.b = null;
            n6Var.c = null;
            n6Var.d = null;
            n6Var.e = null;
            this.b = null;
        }
        this.c.a(va.ON_DESTROY);
    }

    @Override // android.app.Activity
    public final void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        if (k("onNewIntent")) {
            n6 n6Var = this.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var == null) {
                Log.w("FlutterActivityAndFragmentDelegate", "onNewIntent() invoked before FlutterFragment was attached to an Activity.");
                return;
            }
            s6 s6Var = q6Var.d;
            if (s6Var.e()) {
                ch.b("FlutterEngineConnectionRegistry#onNewIntent");
                try {
                    Iterator it = s6Var.f.d.iterator();
                    if (it.hasNext()) {
                        if (it.next() != null) {
                            throw new ClassCastException();
                        }
                        throw null;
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
            } else {
                Log.e("FlutterEngineCxnRegstry", "Attempted to notify ActivityAware plugins of onNewIntent, but no Activity was attached.");
            }
            String d = n6Var.d(intent);
            if (d == null || d.isEmpty()) {
                return;
            }
            y0 y0Var = n6Var.b.i;
            y0Var.getClass();
            HashMap hashMap = new HashMap();
            hashMap.put("location", d);
            y0Var.a.g("pushRouteInformation", hashMap, null);
        }
    }

    @Override // android.app.Activity
    public final void onPause() {
        super.onPause();
        if (k("onPause")) {
            n6 n6Var = this.b;
            n6Var.c();
            n6Var.a.getClass();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                ya yaVar = q6Var.g;
                yaVar.a(3, yaVar.c);
            }
        }
        this.c.a(va.ON_PAUSE);
    }

    @Override // android.app.Activity
    public final void onPostResume() {
        super.onPostResume();
        if (k("onPostResume")) {
            n6 n6Var = this.b;
            n6Var.c();
            if (n6Var.b == null) {
                Log.w("FlutterActivityAndFragmentDelegate", "onPostResume() invoked before FlutterFragment was attached to an Activity.");
                return;
            }
            qc qcVar = n6Var.d;
            if (qcVar != null) {
                qcVar.b();
            }
            Iterator it = n6Var.b.s.k.values().iterator();
            if (it.hasNext()) {
                ((ph) it.next()).getClass();
                throw null;
            }
        }
    }

    @Override // android.app.Activity
    public final void onRequestPermissionsResult(int i, String[] strArr, int[] iArr) {
        if (k("onRequestPermissionsResult")) {
            n6 n6Var = this.b;
            n6Var.c();
            if (n6Var.b == null) {
                Log.w("FlutterActivityAndFragmentDelegate", "onRequestPermissionResult() invoked before FlutterFragment was attached to an Activity.");
                return;
            }
            Arrays.toString(strArr);
            Arrays.toString(iArr);
            s6 s6Var = n6Var.b.d;
            if (!s6Var.e()) {
                Log.e("FlutterEngineCxnRegstry", "Attempted to notify ActivityAware plugins of onRequestPermissionsResult, but no Activity was attached.");
                return;
            }
            ch.b("FlutterEngineConnectionRegistry#onRequestPermissionsResult");
            try {
                Iterator it = s6Var.f.b.iterator();
                if (!it.hasNext()) {
                    Trace.endSection();
                } else {
                    if (it.next() != null) {
                        throw new ClassCastException();
                    }
                    throw null;
                }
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

    @Override // android.app.Activity
    public final void onResume() {
        super.onResume();
        this.c.a(va.ON_RESUME);
        if (k("onResume")) {
            n6 n6Var = this.b;
            n6Var.c();
            n6Var.b.b.d();
            n6Var.a.getClass();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                ya yaVar = q6Var.g;
                yaVar.a(2, yaVar.c);
            }
        }
    }

    @Override // android.app.Activity
    public final void onSaveInstanceState(Bundle bundle) {
        super.onSaveInstanceState(bundle);
        if (k("onSaveInstanceState")) {
            n6 n6Var = this.b;
            n6Var.c();
            if (n6Var.a.j()) {
                bundle.putByteArray("framework", n6Var.b.k.b);
            }
            n6Var.a.getClass();
            Bundle bundle2 = new Bundle();
            s6 s6Var = n6Var.b.d;
            if (s6Var.e()) {
                ch.b("FlutterEngineConnectionRegistry#onSaveInstanceState");
                try {
                    Iterator it = s6Var.f.f.iterator();
                    if (it.hasNext()) {
                        if (it.next() != null) {
                            throw new ClassCastException();
                        }
                        throw null;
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
            } else {
                Log.e("FlutterEngineCxnRegstry", "Attempted to notify ActivityAware plugins of onSaveInstanceState, but no Activity was attached.");
            }
            bundle.putBundle("plugins", bundle2);
            if (n6Var.a.d() == null || n6Var.a.i()) {
                return;
            }
            bundle.putBoolean("enableOnBackInvokedCallbackState", n6Var.a.a);
        }
    }

    /* JADX WARN: Removed duplicated region for block: B:23:0x0088  */
    /* JADX WARN: Removed duplicated region for block: B:25:0x0092  */
    @Override // android.app.Activity
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void onStart() {
        /*
            r5 = this;
            super.onStart()
            cb r0 = r5.c
            va r1 = defpackage.va.ON_START
            r0.a(r1)
            java.lang.String r0 = "onStart"
            boolean r0 = r5.k(r0)
            if (r0 == 0) goto Lbe
            n6 r5 = r5.b
            r5.c()
            k6 r0 = r5.a
            java.lang.String r0 = r0.d()
            if (r0 == 0) goto L21
            goto Lb1
        L21:
            q6 r0 = r5.b
            z3 r0 = r0.c
            boolean r0 = r0.h
            if (r0 == 0) goto L2b
            goto Lb1
        L2b:
            k6 r0 = r5.a
            java.lang.String r0 = r0.f()
            if (r0 != 0) goto L44
            k6 r0 = r5.a
            r0.getClass()
            android.content.Intent r0 = r0.getIntent()
            java.lang.String r0 = r5.d(r0)
            if (r0 != 0) goto L44
            java.lang.String r0 = "/"
        L44:
            k6 r1 = r5.a
            r1.getClass()
            r2 = 0
            android.os.Bundle r1 = r1.g()     // Catch: android.content.pm.PackageManager.NameNotFoundException -> L57
            if (r1 == 0) goto L57
            java.lang.String r3 = "io.flutter.EntrypointUri"
            java.lang.String r1 = r1.getString(r3)     // Catch: android.content.pm.PackageManager.NameNotFoundException -> L57
            goto L58
        L57:
            r1 = r2
        L58:
            k6 r3 = r5.a
            r3.e()
            q6 r3 = r5.b
            y0 r3 = r3.i
            q0 r3 = r3.a
            java.lang.String r4 = "setInitialRoute"
            r3.g(r4, r0, r2)
            k6 r0 = r5.a
            java.lang.String r0 = r0.b()
            if (r0 == 0) goto L76
            boolean r2 = r0.isEmpty()
            if (r2 == 0) goto L84
        L76:
            p0 r0 = defpackage.p0.z()
            java.lang.Object r0 = r0.d
            k7 r0 = (defpackage.k7) r0
            q0 r0 = r0.e
            java.lang.Object r0 = r0.b
            java.lang.String r0 = (java.lang.String) r0
        L84:
            k6 r2 = r5.a
            if (r1 != 0) goto L92
            y3 r1 = new y3
            java.lang.String r2 = r2.e()
            r1.<init>(r0, r2)
            goto L9c
        L92:
            y3 r3 = new y3
            java.lang.String r2 = r2.e()
            r3.<init>(r0, r1, r2)
            r1 = r3
        L9c:
            q6 r0 = r5.b
            z3 r0 = r0.c
            k6 r2 = r5.a
            android.content.Intent r2 = r2.getIntent()
            java.lang.String r3 = "dart_entrypoint_args"
            java.io.Serializable r2 = r2.getSerializableExtra(r3)
            java.util.List r2 = (java.util.List) r2
            r0.a(r1, r2)
        Lb1:
            java.lang.Integer r0 = r5.k
            if (r0 == 0) goto Lbe
            y7 r5 = r5.c
            int r0 = r0.intValue()
            r5.setVisibility(r0)
        Lbe:
            return
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.k6.onStart():void");
    }

    @Override // android.app.Activity
    public final void onStop() {
        super.onStop();
        if (k("onStop")) {
            n6 n6Var = this.b;
            n6Var.c();
            n6Var.a.getClass();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                ya yaVar = q6Var.g;
                yaVar.a(5, yaVar.c);
            }
            n6Var.k = Integer.valueOf(n6Var.c.getVisibility());
            n6Var.c.setVisibility(8);
            q6 q6Var2 = n6Var.b;
            if (q6Var2 != null) {
                q6Var2.b.b(40);
            }
        }
        this.c.a(va.ON_STOP);
    }

    @Override // android.app.Activity, android.content.ComponentCallbacks2
    public final void onTrimMemory(int i) {
        super.onTrimMemory(i);
        if (k("onTrimMemory")) {
            n6 n6Var = this.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                if (n6Var.i && i >= 10) {
                    FlutterJNI flutterJNI = q6Var.c.c;
                    if (flutterJNI.isAttached()) {
                        flutterJNI.notifyLowMemoryWarning();
                    }
                    ia iaVar = n6Var.b.q;
                    iaVar.getClass();
                    HashMap hashMap = new HashMap(1);
                    hashMap.put("type", "memoryPressure");
                    iaVar.a.j(hashMap, null);
                }
                n6Var.b.b.b(i);
                bd bdVar = n6Var.b.s;
                if (i < 40) {
                    bdVar.getClass();
                    return;
                }
                Iterator it = bdVar.k.values().iterator();
                if (it.hasNext()) {
                    ((ph) it.next()).getClass();
                    throw null;
                }
            }
        }
    }

    @Override // android.app.Activity
    public final void onUserLeaveHint() {
        if (k("onUserLeaveHint")) {
            n6 n6Var = this.b;
            n6Var.c();
            q6 q6Var = n6Var.b;
            if (q6Var == null) {
                Log.w("FlutterActivityAndFragmentDelegate", "onUserLeaveHint() invoked before FlutterFragment was attached to an Activity.");
                return;
            }
            s6 s6Var = q6Var.d;
            if (!s6Var.e()) {
                Log.e("FlutterEngineCxnRegstry", "Attempted to notify ActivityAware plugins of onUserLeaveHint, but no Activity was attached.");
                return;
            }
            ch.b("FlutterEngineConnectionRegistry#onUserLeaveHint");
            try {
                Iterator it = s6Var.f.e.iterator();
                if (!it.hasNext()) {
                    Trace.endSection();
                } else {
                    if (it.next() != null) {
                        throw new ClassCastException();
                    }
                    throw null;
                }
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

    @Override // android.app.Activity, android.view.Window.Callback
    public final void onWindowFocusChanged(boolean z) {
        super.onWindowFocusChanged(z);
        if (k("onWindowFocusChanged")) {
            n6 n6Var = this.b;
            n6Var.c();
            n6Var.a.getClass();
            q6 q6Var = n6Var.b;
            if (q6Var != null) {
                ya yaVar = q6Var.g;
                if (z) {
                    yaVar.a(yaVar.a, true);
                } else {
                    yaVar.a(yaVar.a, false);
                }
            }
        }
    }
}
