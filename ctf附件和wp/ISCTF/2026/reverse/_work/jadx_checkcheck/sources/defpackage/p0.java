package defpackage;

import android.content.pm.PackageManager;
import android.os.Build;
import android.util.Log;
import android.util.LongSparseArray;
import android.view.KeyEvent;
import android.view.View;
import android.view.inputmethod.InputMethodManager;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.view.b;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.PriorityQueue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.locks.ReentrantLock;
import org.json.JSONArray;
import org.json.JSONObject;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class p0 implements c1, d1, ma, wb, wc, yc, zh {
    public static p0 f;
    public static p0 g;
    public static t6 h;
    public final /* synthetic */ int c;
    public Object d;
    public Object e;

    public p0(z3 z3Var, int i) {
        this.c = i;
        switch (i) {
            case 12:
                b0 b0Var = new b0(12, this);
                q0 q0Var = new q0(z3Var, "flutter/platform", n0.i);
                this.d = q0Var;
                q0Var.k(b0Var);
                break;
            case 17:
                nf nfVar = new nf(2, this);
                q0 q0Var2 = new q0(z3Var, "flutter/textinput", n0.i);
                this.d = q0Var2;
                q0Var2.k(nfVar);
                break;
            default:
                b0 b0Var2 = new b0(7, this);
                q0 q0Var3 = new q0(z3Var, "flutter/localization", n0.i);
                this.d = q0Var3;
                q0Var3.k(b0Var2);
                break;
        }
    }

    /* JADX WARN: Removed duplicated region for block: B:52:0x0077 A[RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:54:0x0076 A[RETURN] */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static int t(defpackage.p0 r13, org.json.JSONArray r14) {
        /*
            r13 = 0
            r0 = r13
            r1 = r0
            r2 = r1
        L4:
            int r3 = r14.length()
            r4 = 4
            r5 = 2
            r6 = 1
            if (r0 >= r3) goto L5e
            java.lang.String r3 = r14.getString(r0)
            int[] r7 = defpackage.d6.g(r4)
            int r8 = r7.length
            r9 = r13
        L17:
            if (r9 >= r8) goto L58
            r10 = r7[r9]
            r11 = 3
            if (r10 == r6) goto L2f
            if (r10 == r5) goto L2c
            if (r10 == r11) goto L29
            if (r10 != r4) goto L27
            java.lang.String r12 = "DeviceOrientation.landscapeRight"
            goto L31
        L27:
            r13 = 0
            throw r13
        L29:
            java.lang.String r12 = "DeviceOrientation.landscapeLeft"
            goto L31
        L2c:
            java.lang.String r12 = "DeviceOrientation.portraitDown"
            goto L31
        L2f:
            java.lang.String r12 = "DeviceOrientation.portraitUp"
        L31:
            boolean r12 = r12.equals(r3)
            if (r12 == 0) goto L55
            int r3 = defpackage.d6.f(r10)
            if (r3 == 0) goto L4d
            if (r3 == r6) goto L4a
            if (r3 == r5) goto L47
            if (r3 == r11) goto L44
            goto L4f
        L44:
            r1 = r1 | 8
            goto L4f
        L47:
            r1 = r1 | 2
            goto L4f
        L4a:
            r1 = r1 | 4
            goto L4f
        L4d:
            r1 = r1 | 1
        L4f:
            if (r2 != 0) goto L52
            r2 = r1
        L52:
            int r0 = r0 + 1
            goto L4
        L55:
            int r9 = r9 + 1
            goto L17
        L58:
            java.lang.String r14 = "No such DeviceOrientation: "
            defpackage.o.j(r14, r3)
            return r13
        L5e:
            if (r1 == 0) goto L7b
            r14 = 8
            switch(r1) {
                case 2: goto L7a;
                case 3: goto L70;
                case 4: goto L78;
                case 5: goto L6d;
                case 6: goto L70;
                case 7: goto L70;
                case 8: goto L77;
                case 9: goto L70;
                case 10: goto L6a;
                case 11: goto L69;
                case 12: goto L70;
                case 13: goto L70;
                case 14: goto L70;
                case 15: goto L66;
                default: goto L65;
            }
        L65:
            goto L76
        L66:
            r13 = 13
            return r13
        L69:
            return r5
        L6a:
            r13 = 11
            return r13
        L6d:
            r13 = 12
            return r13
        L70:
            if (r2 == r5) goto L7a
            if (r2 == r4) goto L78
            if (r2 == r14) goto L77
        L76:
            return r6
        L77:
            return r14
        L78:
            r13 = 9
        L7a:
            return r13
        L7b:
            r13 = -1
            return r13
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.p0.t(p0, org.json.JSONArray):int");
    }

    public static ArrayList u(p0 p0Var, JSONArray jSONArray) {
        ArrayList arrayList = new ArrayList();
        for (int i = 0; i < jSONArray.length(); i++) {
            String string = jSONArray.getString(i);
            for (kc kcVar : kc.values()) {
                if (kcVar.c.equals(string)) {
                    int ordinal = kcVar.ordinal();
                    if (ordinal == 0) {
                        arrayList.add(kc.d);
                    } else if (ordinal == 1) {
                        arrayList.add(kc.e);
                    }
                }
            }
            o.j("No such SystemUiOverlay: ", string);
            return null;
        }
        return arrayList;
    }

    public static int v(p0 p0Var, String str) {
        String str2;
        for (int i : d6.g(4)) {
            if (i == 1) {
                str2 = "SystemUiMode.leanBack";
            } else if (i == 2) {
                str2 = "SystemUiMode.immersive";
            } else if (i == 3) {
                str2 = "SystemUiMode.immersiveSticky";
            } else {
                if (i != 4) {
                    throw null;
                }
                str2 = "SystemUiMode.edgeToEdge";
            }
            if (str2.equals(str)) {
                int f2 = d6.f(i);
                if (f2 == 0) {
                    return 1;
                }
                if (f2 != 1) {
                    return f2 != 2 ? 4 : 3;
                }
                return 2;
            }
        }
        o.j("No such SystemUiMode: ", str);
        return 0;
    }

    public static jc w(p0 p0Var, JSONObject jSONObject) {
        return new jc(!jSONObject.isNull("statusBarColor") ? Integer.valueOf(jSONObject.getInt("statusBarColor")) : null, !jSONObject.isNull("statusBarIconBrightness") ? d6.a(jSONObject.getString("statusBarIconBrightness")) : 0, !jSONObject.isNull("systemStatusBarContrastEnforced") ? Boolean.valueOf(jSONObject.getBoolean("systemStatusBarContrastEnforced")) : null, !jSONObject.isNull("systemNavigationBarColor") ? Integer.valueOf(jSONObject.getInt("systemNavigationBarColor")) : null, jSONObject.isNull("systemNavigationBarIconBrightness") ? 0 : d6.a(jSONObject.getString("systemNavigationBarIconBrightness")), !jSONObject.isNull("systemNavigationBarDividerColor") ? Integer.valueOf(jSONObject.getInt("systemNavigationBarDividerColor")) : null, jSONObject.isNull("systemNavigationBarContrastEnforced") ? null : Boolean.valueOf(jSONObject.getBoolean("systemNavigationBarContrastEnforced")));
    }

    public static HashMap y(String str, int i, int i2, int i3, int i4) {
        HashMap hashMap = new HashMap();
        hashMap.put("text", str);
        hashMap.put("selectionBase", Integer.valueOf(i));
        hashMap.put("selectionExtent", Integer.valueOf(i2));
        hashMap.put("composingBase", Integer.valueOf(i3));
        hashMap.put("composingExtent", Integer.valueOf(i4));
        return hashMap;
    }

    public static p0 z() {
        if (f == null) {
            n0 n0Var = new n0(16);
            d7 d7Var = new d7();
            d7Var.a = 0;
            ExecutorService newCachedThreadPool = Executors.newCachedThreadPool(d7Var);
            FlutterJNI flutterJNI = new FlutterJNI();
            k7 k7Var = new k7();
            k7Var.a = false;
            k7Var.b = false;
            k7Var.f = flutterJNI;
            k7Var.g = newCachedThreadPool;
            p0 p0Var = new p0(4, false);
            p0Var.d = k7Var;
            p0Var.e = n0Var;
            f = p0Var;
        }
        return f;
    }

    @Override // defpackage.yc
    public void a(int i) {
        ((ad) this.e).q(i);
        ((bd) this.d).w.a(i);
    }

    @Override // defpackage.ma
    public void b(KeyEvent keyEvent, ka kaVar) {
        int action = keyEvent.getAction();
        if (action != 0 && action != 1) {
            kaVar.a(false);
            return;
        }
        Character a = ((ja) this.e).a(keyEvent.getUnicodeChar());
        boolean z = action != 0;
        ia iaVar = (ia) this.d;
        da daVar = new da(kaVar);
        q0 q0Var = iaVar.a;
        HashMap hashMap = new HashMap();
        hashMap.put("type", z ? "keyup" : "keydown");
        hashMap.put("keymap", "android");
        hashMap.put("flags", Integer.valueOf(keyEvent.getFlags()));
        hashMap.put("plainCodePoint", Integer.valueOf(keyEvent.getUnicodeChar(0)));
        hashMap.put("codePoint", Integer.valueOf(keyEvent.getUnicodeChar()));
        hashMap.put("keyCode", Integer.valueOf(keyEvent.getKeyCode()));
        hashMap.put("scanCode", Integer.valueOf(keyEvent.getScanCode()));
        hashMap.put("metaState", Integer.valueOf(keyEvent.getMetaState()));
        hashMap.put("character", a.toString());
        hashMap.put("source", Integer.valueOf(keyEvent.getSource()));
        hashMap.put("deviceId", Integer.valueOf(keyEvent.getDeviceId()));
        hashMap.put("repeatCount", Integer.valueOf(keyEvent.getRepeatCount()));
        q0Var.j(hashMap, new da(daVar));
    }

    @Override // defpackage.wc
    public void c() {
        ((bd) this.d).c();
        ((ad) this.e).c();
    }

    @Override // defpackage.yc
    public void d(tc tcVar) {
        ((bd) this.d).w.d(tcVar);
        throw null;
    }

    @Override // defpackage.yc
    public void e(uc ucVar) {
        ((ad) this.e).q(ucVar.a);
        ((bd) this.d).w.e(ucVar);
    }

    @Override // defpackage.yc
    public void f(boolean z) {
        ((bd) ((bd) this.d).w.d).s = z;
    }

    @Override // defpackage.wc
    public void g(b bVar) {
        ((bd) this.d).j.a = bVar;
        ((ad) this.e).h.a = bVar;
    }

    @Override // defpackage.d1
    public void h(ByteBuffer byteBuffer, d4 d4Var) {
        switch (this.c) {
            case 2:
                q0 q0Var = (q0) this.e;
                try {
                    ((b0) this.d).x(((tb) q0Var.c).a(byteBuffer), new p0(1, this, d4Var));
                    break;
                } catch (RuntimeException e) {
                    Log.e("BasicMessageChannel#".concat((String) q0Var.b), "Failed to handle message", e);
                    d4Var.a(null);
                    return;
                }
            default:
                q0 q0Var2 = (q0) this.e;
                xb xbVar = (xb) q0Var2.c;
                try {
                    ((wb) this.d).s(xbVar.f(byteBuffer), new vb(0, this, d4Var));
                    break;
                } catch (RuntimeException e2) {
                    Log.e("MethodChannel#".concat((String) q0Var2.b), "Failed to handle method call", e2);
                    d4Var.a(xbVar.i(e2.getMessage(), Log.getStackTraceString(e2)));
                }
        }
    }

    @Override // defpackage.yc
    public void i(int i, double d, double d2) {
        ((ad) this.e).q(i);
        ((bd) this.d).w.i(i, d, d2);
    }

    @Override // defpackage.yc
    public void j(int i, int i2) {
        ((ad) this.e).q(i);
        ((bd) this.d).w.j(i, i2);
    }

    @Override // defpackage.wc
    public boolean k(int i) {
        ((ad) this.e).q(i);
        return ((bd) this.d).k(i);
    }

    @Override // defpackage.yc
    public void l(tc tcVar) {
        z6 z6Var = ((ad) ((ad) this.e).p.d).c;
        String str = tcVar.b;
        if (z6Var.a.get(str) != null) {
            throw new ClassCastException();
        }
        throw new IllegalStateException("Trying to create a platform view of unregistered type: " + str);
    }

    @Override // defpackage.yc
    public long m(tc tcVar) {
        ((bd) this.d).w.m(tcVar);
        throw null;
    }

    @Override // defpackage.yc
    public void n(int i) {
        ((ad) this.e).q(i);
        ((bd) this.d).w.n(i);
    }

    @Override // defpackage.c1
    public void o(Object obj) {
        switch (this.c) {
            case 1:
                ((d4) this.d).a(((tb) ((q0) ((p0) this.e).e).c).b(obj));
                break;
            default:
                q0 q0Var = (q0) this.e;
                ConcurrentLinkedQueue concurrentLinkedQueue = (ConcurrentLinkedQueue) q0Var.a;
                ue ueVar = (ue) this.d;
                concurrentLinkedQueue.remove(ueVar);
                if (!((ConcurrentLinkedQueue) q0Var.a).isEmpty()) {
                    Log.e("SettingsChannel", "The queue becomes empty after removing config generation " + ueVar.a);
                    break;
                }
                break;
        }
    }

    @Override // defpackage.yc
    public void p(xc xcVar, o oVar) {
        ((ad) this.e).q(xcVar.a);
        ((bd) this.d).w.p(xcVar, oVar);
    }

    @Override // defpackage.wc
    public void q(int i) {
        ((ad) this.e).q(i);
        ((bd) this.d).q(i);
    }

    @Override // defpackage.yc
    public boolean r() {
        FlutterJNI flutterJNI = ((ad) this.e).f;
        if (flutterJNI == null) {
            return false;
        }
        return flutterJNI.IsSurfaceControlEnabled();
    }

    @Override // defpackage.wb
    public void s(p0 p0Var, vb vbVar) {
        q0 q0Var = (q0) ((b0) this.e).d;
        if (q0Var == null) {
            vbVar.d((Map) this.d);
            return;
        }
        if (!((String) p0Var.d).equals("getKeyboardState")) {
            vbVar.b();
            return;
        }
        try {
            this.d = Collections.unmodifiableMap(((ha) ((ma[]) q0Var.a)[0]).d);
        } catch (IllegalStateException e) {
            vbVar.a("error", e.getMessage(), null);
        }
        vbVar.d((Map) this.d);
    }

    public Object x(String str) {
        Object obj = this.e;
        if (obj == null) {
            return null;
        }
        if (obj instanceof Map) {
            return ((Map) obj).get(str);
        }
        if (obj instanceof JSONObject) {
            return ((JSONObject) obj).opt(str);
        }
        o.a();
        return null;
    }

    public /* synthetic */ p0(int i, boolean z) {
        this.c = i;
    }

    public p0(zb zbVar, b0 b0Var) {
        this.c = 11;
        this.d = zbVar;
        this.e = b0Var;
        b0Var.d = new b0(11, this);
    }

    public p0(ia iaVar) {
        this.c = 5;
        this.e = new ja();
        this.d = iaVar;
    }

    public p0(b0 b0Var) {
        this.c = 6;
        this.e = b0Var;
        this.d = new HashMap();
    }

    public p0(int i) {
        this.c = i;
        switch (i) {
            case 10:
                this.d = new LongSparseArray();
                this.e = new PriorityQueue();
                break;
            default:
                this.d = new ReentrantLock();
                this.e = new LinkedHashMap();
                break;
        }
    }

    public p0(View view, InputMethodManager inputMethodManager, b0 b0Var) {
        this.c = 15;
        if (Build.VERSION.SDK_INT >= 33) {
            view.setAutoHandwritingEnabled(false);
        }
        this.e = view;
        this.d = inputMethodManager;
        b0Var.d = this;
    }

    public p0(String str, Object obj) {
        this.c = 8;
        this.d = str;
        this.e = obj;
    }

    public p0(nf nfVar) {
        this.c = 18;
        p0 p0Var = new p0(3);
        this.d = nfVar;
        this.e = p0Var;
    }

    public /* synthetic */ p0(int i, Object obj, Object obj2) {
        this.c = i;
        this.e = obj;
        this.d = obj2;
    }

    public p0(z3 z3Var, PackageManager packageManager) {
        this.c = 14;
        b0 b0Var = new b0(22, this);
        this.d = packageManager;
        new q0(z3Var, "flutter/processtext", tf.c).k(b0Var);
    }
}
