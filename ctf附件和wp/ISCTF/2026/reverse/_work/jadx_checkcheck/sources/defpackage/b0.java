package defpackage;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.graphics.ColorSpace;
import android.graphics.ImageDecoder;
import android.net.Uri;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.util.LongSparseArray;
import android.util.Size;
import android.view.MotionEvent;
import android.view.PointerIcon;
import android.view.View;
import android.view.accessibility.AccessibilityEvent;
import androidx.profileinstaller.ProfileInstallReceiver;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.plugin.editing.b;
import io.flutter.view.a;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.PriorityQueue;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class b0 implements f6, f1, wb, yc, kd {
    public final /* synthetic */ int c;
    public Object d;

    public b0(z3 z3Var, int i) {
        this.c = i;
        switch (i) {
            case 17:
                new q0(z3Var, "flutter/platform_views_2", tf.c).k(new b0(16, this));
                break;
            case 18:
                new q0(z3Var, "flutter/platform_views", tf.c).k(new b0(15, this));
                break;
            case 26:
                new q0(z3Var, "flutter/scribe", n0.i).k(new b0(25, this));
                break;
            case 28:
                new q0(z3Var, "flutter/sensitivecontent", tf.c).k(new b0(27, this));
                break;
            default:
                new q0(z3Var, "flutter/mousecursor", tf.c).k(new b0(9, this));
                break;
        }
    }

    public static int o(b0 b0Var, int i) {
        if (i == 0) {
            return 0;
        }
        if (i == 1) {
            return 1;
        }
        if (i == 2) {
            return 2;
        }
        throw new IllegalArgumentException("contentSensitivityIndex " + i + " not known to the SensitiveContentChannel.");
    }

    public static boolean w(int i) {
        return (48 <= i && i <= 57) || i == 35 || i == 42;
    }

    private final void y(p0 p0Var, vb vbVar) {
        Object obj;
        boolean z;
        String str;
        b0 b0Var = (b0) this.d;
        yc ycVar = (yc) b0Var.d;
        if (ycVar == null) {
            return;
        }
        String str2 = (String) p0Var.d;
        obj = p0Var.e;
        z = false;
        switch (str2) {
            case "create":
                Map map = (Map) obj;
                boolean z2 = map.containsKey("hybrid") && ((Boolean) map.get("hybrid")).booleanValue();
                ByteBuffer wrap = map.containsKey("params") ? ByteBuffer.wrap((byte[]) map.get("params")) : null;
                try {
                    if (((yc) b0Var.d).r()) {
                        ((yc) b0Var.d).l(new tc(((Integer) map.get("id")).intValue(), (String) map.get("viewType"), 0.0d, 0.0d, 0.0d, 0.0d, ((Integer) map.get("direction")).intValue(), 0, wrap));
                        throw null;
                    }
                    if (z2) {
                        ((yc) b0Var.d).d(new tc(((Integer) map.get("id")).intValue(), (String) map.get("viewType"), 0.0d, 0.0d, 0.0d, 0.0d, ((Integer) map.get("direction")).intValue(), 3, wrap));
                        throw null;
                    }
                    if (map.containsKey("hybridFallback") && ((Boolean) map.get("hybridFallback")).booleanValue()) {
                        z = true;
                    }
                    ((yc) b0Var.d).m(new tc(((Integer) map.get("id")).intValue(), (String) map.get("viewType"), map.containsKey("top") ? ((Double) map.get("top")).doubleValue() : 0.0d, map.containsKey("left") ? ((Double) map.get("left")).doubleValue() : 0.0d, ((Double) map.get("width")).doubleValue(), ((Double) map.get("height")).doubleValue(), ((Integer) map.get("direction")).intValue(), z ? 2 : 1, wrap));
                    throw null;
                } catch (IllegalStateException e) {
                    vbVar.a("error", Log.getStackTraceString(e), null);
                    return;
                }
            case "offset":
                Map map2 = (Map) obj;
                try {
                    str = "error";
                } catch (IllegalStateException e2) {
                    e = e2;
                    str = "error";
                }
                try {
                    ycVar.i(((Integer) map2.get("id")).intValue(), ((Double) map2.get("top")).doubleValue(), ((Double) map2.get("left")).doubleValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e3) {
                    e = e3;
                    vbVar.a(str, Log.getStackTraceString(e), null);
                    return;
                }
            case "resize":
                Map map3 = (Map) obj;
                try {
                    ((yc) b0Var.d).p(new xc(((Integer) map3.get("id")).intValue(), ((Double) map3.get("width")).doubleValue(), ((Double) map3.get("height")).doubleValue()), new o());
                    return;
                } catch (IllegalStateException e4) {
                    vbVar.a("error", Log.getStackTraceString(e4), null);
                    return;
                }
            case "clearFocus":
                try {
                    ((yc) b0Var.d).a(((Integer) obj).intValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e5) {
                    vbVar.a("error", Log.getStackTraceString(e5), null);
                    return;
                }
            case "synchronizeToNativeViewHierarchy":
                try {
                    ((yc) b0Var.d).f(((Boolean) obj).booleanValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e6) {
                    vbVar.a("error", Log.getStackTraceString(e6), null);
                    return;
                }
            case "touch":
                List list = (List) obj;
                try {
                    ((yc) b0Var.d).e(new uc(((Integer) list.get(0)).intValue(), (Number) list.get(1), (Number) list.get(2), ((Integer) list.get(3)).intValue(), ((Integer) list.get(4)).intValue(), list.get(5), list.get(6), ((Integer) list.get(7)).intValue(), ((Integer) list.get(8)).intValue(), (float) ((Double) list.get(9)).doubleValue(), (float) ((Double) list.get(10)).doubleValue(), ((Integer) list.get(11)).intValue(), ((Integer) list.get(12)).intValue(), ((Integer) list.get(13)).intValue(), ((Integer) list.get(14)).intValue(), ((Number) list.get(15)).longValue()));
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e7) {
                    vbVar.a("error", Log.getStackTraceString(e7), null);
                    return;
                }
            case "setDirection":
                Map map4 = (Map) obj;
                try {
                    ((yc) b0Var.d).j(((Integer) map4.get("id")).intValue(), ((Integer) map4.get("direction")).intValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e8) {
                    vbVar.a("error", Log.getStackTraceString(e8), null);
                    return;
                }
            case "dispose":
                try {
                    ((yc) b0Var.d).n(((Integer) ((Map) obj).get("id")).intValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e9) {
                    vbVar.a("error", Log.getStackTraceString(e9), null);
                    return;
                }
            default:
                vbVar.b();
                return;
        }
    }

    private final void z(p0 p0Var, vb vbVar) {
        Object obj;
        b0 b0Var = (b0) this.d;
        b0 b0Var2 = (b0) b0Var.d;
        if (b0Var2 == null) {
            return;
        }
        String str = (String) p0Var.d;
        obj = p0Var.e;
        switch (str) {
            case "create":
                Map map = (Map) obj;
                if (map.containsKey("params")) {
                    ByteBuffer.wrap((byte[]) map.get("params"));
                }
                try {
                    ((Integer) map.get("id")).intValue();
                    String str2 = (String) map.get("viewType");
                    ((Integer) map.get("direction")).intValue();
                    if (((ad) ((b0) b0Var.d).d).c.a.get(str2) != null) {
                        throw new ClassCastException();
                    }
                    throw new IllegalStateException("Trying to create a platform view of unregistered type: " + str2);
                } catch (IllegalStateException e) {
                    vbVar.a("error", Log.getStackTraceString(e), null);
                    return;
                }
            case "clearFocus":
                int intValue = ((Integer) obj).intValue();
                try {
                    if (((ad) ((b0) b0Var.d).d).i.get(intValue) != null) {
                        throw new ClassCastException();
                    }
                    Log.e("PlatformViewsController2", "Clearing focus on an unknown view with id: " + intValue);
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e2) {
                    vbVar.a("error", Log.getStackTraceString(e2), null);
                    return;
                }
            case "touch":
                List list = (List) obj;
                int intValue2 = ((Integer) list.get(0)).intValue();
                ((Integer) list.get(3)).getClass();
                ((Integer) list.get(4)).getClass();
                list.get(5);
                list.get(6);
                ((Integer) list.get(7)).getClass();
                ((Integer) list.get(8)).getClass();
                ((Double) list.get(9)).getClass();
                ((Double) list.get(10)).getClass();
                ((Integer) list.get(11)).getClass();
                ((Integer) list.get(12)).getClass();
                ((Integer) list.get(13)).getClass();
                ((Integer) list.get(14)).getClass();
                ((Number) list.get(15)).longValue();
                try {
                    b0 b0Var3 = (b0) b0Var.d;
                    b0Var3.getClass();
                    ad adVar = (ad) b0Var3.d;
                    float f = adVar.d.getResources().getDisplayMetrics().density;
                    if (adVar.i.get(intValue2) != null) {
                        throw new ClassCastException();
                    }
                    Log.e("PlatformViewsController2", "Sending touch to an unknown view with id: " + intValue2);
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e3) {
                    vbVar.a("error", Log.getStackTraceString(e3), null);
                    return;
                }
            case "setDirection":
                Map map2 = (Map) obj;
                int intValue3 = ((Integer) map2.get("id")).intValue();
                ((Integer) map2.get("direction")).getClass();
                try {
                    if (((ad) ((b0) b0Var.d).d).i.get(intValue3) != null) {
                        throw new ClassCastException();
                    }
                    Log.e("PlatformViewsController2", "Setting direction to an unknown view with id: " + intValue3);
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e4) {
                    vbVar.a("error", Log.getStackTraceString(e4), null);
                    return;
                }
            case "isSurfaceControlEnabled":
                FlutterJNI flutterJNI = ((ad) b0Var2.d).f;
                vbVar.d(Boolean.valueOf(flutterJNI != null ? flutterJNI.IsSurfaceControlEnabled() : false));
                return;
            case "dispose":
                try {
                    ((b0) b0Var.d).n(((Integer) ((Map) obj).get("id")).intValue());
                    vbVar.d(null);
                    return;
                } catch (IllegalStateException e5) {
                    vbVar.a("error", Log.getStackTraceString(e5), null);
                    return;
                }
            default:
                vbVar.b();
                return;
        }
    }

    public void A(ArrayList arrayList) {
        qc qcVar = (qc) this.d;
        if (qcVar.f) {
            qcVar.f = false;
            dh.l(qcVar.a.getWindow(), true);
        }
        int i = arrayList.isEmpty() ? 5894 : 1798;
        for (int i2 = 0; i2 < arrayList.size(); i2++) {
            int ordinal = ((kc) arrayList.get(i2)).ordinal();
            if (ordinal == 0) {
                i &= -5;
            } else if (ordinal == 1) {
                i &= -515;
            }
        }
        qcVar.e = i;
        qcVar.b();
    }

    public void B(int i) {
        int i2;
        qc qcVar = (qc) this.d;
        Activity activity = qcVar.a;
        if (i != 4 && qcVar.f) {
            qcVar.f = false;
            dh.l(activity.getWindow(), true);
        }
        if (i == 1) {
            i2 = 1798;
        } else if (i == 2) {
            i2 = 3846;
        } else {
            if (i != 3) {
                if (i != 4 || Build.VERSION.SDK_INT < 29) {
                    return;
                }
                qcVar.f = true;
                activity.getWindow().getDecorView().setSystemUiVisibility(0);
                dh.l(activity.getWindow(), false);
                jc jcVar = qcVar.d;
                if (jcVar != null) {
                    qcVar.a(jcVar);
                    return;
                }
                return;
            }
            i2 = 5894;
        }
        qcVar.e = i2;
        qcVar.b();
    }

    public void C(int i) {
        View decorView = ((qc) this.d).a.getWindow().getDecorView();
        switch (d6.f(i)) {
            case 0:
                decorView.performHapticFeedback(0);
                break;
            case 1:
                decorView.performHapticFeedback(1);
                break;
            case 2:
                decorView.performHapticFeedback(3);
                break;
            case 3:
                decorView.performHapticFeedback(6);
                break;
            case 4:
                decorView.performHapticFeedback(4);
                break;
            case 5:
                if (Build.VERSION.SDK_INT >= 30) {
                    decorView.performHapticFeedback(16);
                    break;
                }
                break;
            case 6:
                if (Build.VERSION.SDK_INT >= 30) {
                    decorView.performHapticFeedback(3);
                    break;
                }
                break;
            case 7:
                if (Build.VERSION.SDK_INT >= 30) {
                    decorView.performHapticFeedback(17);
                    break;
                }
                break;
        }
    }

    @Override // defpackage.yc
    public void a(int i) {
        bd bdVar = (bd) this.d;
        if (bdVar.k(i)) {
            ((ph) bdVar.k.get(Integer.valueOf(i))).getClass();
            Log.e("PlatformViewsController", "Clearing focus on a null view with id: " + i);
            return;
        }
        if (bdVar.m.get(i) != null) {
            o.a();
            return;
        }
        Log.e("PlatformViewsController", "Clearing focus on an unknown view with id: " + i);
    }

    @Override // defpackage.f1
    public void b(String str, ByteBuffer byteBuffer, e1 e1Var) {
        ((e4) this.d).b(str, byteBuffer, e1Var);
    }

    @Override // defpackage.kd
    public void c() {
        Log.d("ProfileInstaller", "DIAGNOSTIC_PROFILE_IS_COMPRESSED");
    }

    @Override // defpackage.yc
    public void d(tc tcVar) {
        bd bdVar = (bd) this.d;
        bd.a(bdVar, tcVar);
        if (bdVar.f.IsSurfaceControlEnabled()) {
            throw new IllegalStateException("Trying to create a Hybrid Composition view with HC++ enabled.");
        }
        z6 z6Var = bdVar.c;
        String str = tcVar.b;
        if (z6Var.a.get(str) != null) {
            throw new ClassCastException();
        }
        throw new IllegalStateException("Trying to create a platform view of unregistered type: " + str);
    }

    @Override // defpackage.yc
    public void e(uc ucVar) {
        int i = ucVar.a;
        bd bdVar = (bd) this.d;
        float f = bdVar.d.getResources().getDisplayMetrics().density;
        if (!bdVar.k(i)) {
            if (bdVar.m.get(i) != null) {
                o.a();
                return;
            }
            Log.e("PlatformViewsController", "Sending touch to an unknown view with id: " + i);
            return;
        }
        ph phVar = (ph) bdVar.k.get(Integer.valueOf(i));
        long j = ucVar.p;
        int i2 = ucVar.e;
        p0 p0Var = bdVar.v;
        LongSparseArray longSparseArray = (LongSparseArray) p0Var.d;
        PriorityQueue priorityQueue = (PriorityQueue) p0Var.e;
        while (!priorityQueue.isEmpty() && ((Long) priorityQueue.peek()).longValue() < j) {
            longSparseArray.remove(((Long) priorityQueue.poll()).longValue());
        }
        if (!priorityQueue.isEmpty() && ((Long) priorityQueue.peek()).longValue() == j) {
            priorityQueue.poll();
        }
        longSparseArray.remove(j);
        List<List> list = (List) ucVar.g;
        ArrayList arrayList = new ArrayList();
        for (List list2 : list) {
            MotionEvent.PointerCoords pointerCoords = new MotionEvent.PointerCoords();
            pointerCoords.orientation = (float) ((Double) list2.get(0)).doubleValue();
            pointerCoords.pressure = (float) ((Double) list2.get(1)).doubleValue();
            pointerCoords.size = (float) ((Double) list2.get(2)).doubleValue();
            double d = f;
            pointerCoords.toolMajor = (float) (((Double) list2.get(3)).doubleValue() * d);
            pointerCoords.toolMinor = (float) (((Double) list2.get(4)).doubleValue() * d);
            pointerCoords.touchMajor = (float) (((Double) list2.get(5)).doubleValue() * d);
            pointerCoords.touchMinor = (float) (((Double) list2.get(6)).doubleValue() * d);
            pointerCoords.x = (float) (((Double) list2.get(7)).doubleValue() * d);
            pointerCoords.y = (float) (((Double) list2.get(8)).doubleValue() * d);
            arrayList.add(pointerCoords);
        }
        MotionEvent.PointerCoords[] pointerCoordsArr = (MotionEvent.PointerCoords[]) arrayList.toArray(new MotionEvent.PointerCoords[i2]);
        List<List> list3 = (List) ucVar.f;
        ArrayList arrayList2 = new ArrayList();
        for (List list4 : list3) {
            MotionEvent.PointerProperties pointerProperties = new MotionEvent.PointerProperties();
            pointerProperties.id = ((Integer) list4.get(0)).intValue();
            pointerProperties.toolType = ((Integer) list4.get(1)).intValue();
            arrayList2.add(pointerProperties);
        }
        MotionEvent.obtain(ucVar.b.longValue(), ucVar.c.longValue(), ucVar.d, ucVar.e, (MotionEvent.PointerProperties[]) arrayList2.toArray(new MotionEvent.PointerProperties[i2]), pointerCoordsArr, ucVar.h, ucVar.i, ucVar.j, ucVar.k, ucVar.l, ucVar.m, ucVar.n, ucVar.o);
        phVar.getClass();
    }

    @Override // defpackage.yc
    public void f(boolean z) {
        ((bd) this.d).s = z;
    }

    @Override // defpackage.f6
    public Object g(Object obj, i3 i3Var) {
        ((a3) this.d).accept(obj);
        return gh.a;
    }

    @Override // defpackage.f1
    public void h(String str, d1 d1Var) {
        ((e4) this.d).c(str, d1Var);
    }

    @Override // defpackage.yc
    public void i(int i, double d, double d2) {
        bd bdVar = (bd) this.d;
        if (bdVar.k(i)) {
            return;
        }
        Log.e("PlatformViewsController", "Setting offset for unknown platform view with id: " + i);
    }

    @Override // defpackage.yc
    public void j(int i, int i2) {
        bd bdVar = (bd) this.d;
        if (i2 != 0 && i2 != 1) {
            throw new IllegalStateException("Trying to set unknown direction value: " + i2 + "(view id: " + i + ")");
        }
        if (bdVar.k(i)) {
            ((ph) bdVar.k.get(Integer.valueOf(i))).getClass();
            Log.e("PlatformViewsController", "Setting direction to a null view with id: " + i);
            return;
        }
        if (bdVar.m.get(i) != null) {
            o.a();
            return;
        }
        Log.e("PlatformViewsController", "Setting direction to an unknown view with id: " + i);
    }

    @Override // defpackage.kd
    public void k(int i, Object obj) {
        String str;
        switch (i) {
            case 1:
                str = "RESULT_INSTALL_SUCCESS";
                break;
            case 2:
                str = "RESULT_ALREADY_INSTALLED";
                break;
            case 3:
                str = "RESULT_UNSUPPORTED_ART_VERSION";
                break;
            case 4:
                str = "RESULT_NOT_WRITABLE";
                break;
            case 5:
                str = "RESULT_DESIRED_FORMAT_UNSUPPORTED";
                break;
            case 6:
                str = "RESULT_BASELINE_PROFILE_NOT_FOUND";
                break;
            case 7:
                str = "RESULT_IO_EXCEPTION";
                break;
            case 8:
                str = "RESULT_PARSE_EXCEPTION";
                break;
            case 9:
            default:
                str = "";
                break;
            case 10:
                str = "RESULT_INSTALL_SKIP_FILE_SUCCESS";
                break;
            case 11:
                str = "RESULT_DELETE_SKIP_FILE_SUCCESS";
                break;
        }
        if (i == 6 || i == 7 || i == 8) {
            Log.e("ProfileInstaller", str, (Throwable) obj);
        } else {
            Log.d("ProfileInstaller", str);
        }
        ((ProfileInstallReceiver) this.d).setResultCode(i);
    }

    @Override // defpackage.yc
    public void l(tc tcVar) {
        throw new IllegalStateException("Trying to create an HC++ platform view from within PlatformViewsController1. Request: " + tcVar);
    }

    @Override // defpackage.yc
    public long m(tc tcVar) {
        bd bdVar = (bd) this.d;
        bd.a(bdVar, tcVar);
        int i = tcVar.a;
        if (bdVar.p.get(i) != null) {
            throw new IllegalStateException("Trying to create an already created platform view, view id: " + i);
        }
        if (bdVar.g == null) {
            throw new IllegalStateException("Texture registry is null. This means that platform views controller was detached, view id: " + i);
        }
        if (bdVar.e == null) {
            throw new IllegalStateException("Flutter view is null. This means the platform views controller doesn't have an attached view, view id: " + i);
        }
        z6 z6Var = bdVar.c;
        String str = tcVar.b;
        if (z6Var.a.get(str) != null) {
            throw new ClassCastException();
        }
        throw new IllegalStateException("Trying to create a platform view of unregistered type: " + str);
    }

    @Override // defpackage.yc
    public void n(int i) {
        switch (this.c) {
            case 19:
                if (((bd) this.d).m.get(i) != null) {
                    o.a();
                    break;
                } else {
                    Log.e("PlatformViewsController", "Disposing unknown platform view with id: " + i);
                    break;
                }
            default:
                ad adVar = (ad) this.d;
                adVar.o.remove(Integer.valueOf(i));
                if (adVar.i.get(i) != null) {
                    o.a();
                    break;
                } else {
                    Log.e("PlatformViewsController2", "Disposing unknown platform view with id: " + i);
                    break;
                }
        }
    }

    @Override // defpackage.yc
    public void p(xc xcVar, o oVar) {
        bd bdVar = (bd) this.d;
        int f = bdVar.f(xcVar.b);
        int f2 = bdVar.f(xcVar.c);
        int i = xcVar.a;
        if (!bdVar.k(i)) {
            if (bdVar.m.get(i) != null) {
                o.a();
                return;
            }
            Log.e("PlatformViewsController", "Resizing unknown platform view with id: " + i);
            return;
        }
        float f3 = bdVar.d.getResources().getDisplayMetrics().density;
        ph phVar = (ph) bdVar.k.get(Integer.valueOf(i));
        b bVar = bdVar.h;
        if (bVar != null) {
            if (bVar.e.a == 3) {
                bVar.p = true;
            }
            phVar.getClass();
        }
        phVar.getClass();
        if (f == 0 && f2 == 0) {
            throw null;
        }
        if (Build.VERSION.SDK_INT < 31) {
            throw null;
        }
        throw null;
    }

    public void q(String str) {
        zb zbVar = (zb) ((p0) this.d).d;
        if (p0.h == null) {
            t6 t6Var = new t6();
            t6Var.put("alias", 1010);
            t6Var.put("allScroll", 1013);
            t6Var.put("basic", 1000);
            t6Var.put("cell", 1006);
            t6Var.put("click", 1002);
            t6Var.put("contextMenu", 1001);
            t6Var.put("copy", 1011);
            t6Var.put("forbidden", 1012);
            t6Var.put("grab", 1020);
            t6Var.put("grabbing", 1021);
            t6Var.put("help", 1003);
            t6Var.put("move", 1013);
            t6Var.put("none", 0);
            t6Var.put("noDrop", 1012);
            t6Var.put("precise", 1007);
            t6Var.put("text", 1008);
            t6Var.put("resizeColumn", 1014);
            t6Var.put("resizeDown", 1015);
            t6Var.put("resizeUpLeft", 1016);
            t6Var.put("resizeDownRight", 1017);
            t6Var.put("resizeLeft", 1014);
            t6Var.put("resizeLeftRight", 1014);
            t6Var.put("resizeRight", 1014);
            t6Var.put("resizeRow", 1015);
            t6Var.put("resizeUp", 1015);
            t6Var.put("resizeUpDown", 1015);
            t6Var.put("resizeUpLeft", 1017);
            t6Var.put("resizeUpRight", 1016);
            t6Var.put("resizeUpLeftDownRight", 1017);
            t6Var.put("resizeUpRightDownLeft", 1016);
            t6Var.put("verticalText", 1009);
            t6Var.put("wait", 1004);
            t6Var.put("zoomIn", 1018);
            t6Var.put("zoomOut", 1019);
            p0.h = t6Var;
        }
        zbVar.setPointerIcon(PointerIcon.getSystemIcon(((y7) zbVar).getContext(), ((Integer) p0.h.getOrDefault(str, 1000)).intValue()));
    }

    @Override // defpackage.yc
    public boolean r() {
        return false;
    }

    /* JADX WARN: Can't fix incorrect switch cases order, some code will duplicate */
    /* JADX WARN: Failed to restore switch over string. Please report as a decompilation issue
    java.lang.NullPointerException: Cannot invoke "java.util.List.iterator()" because the return value of "jadx.core.dex.visitors.regions.SwitchOverStringVisitor$SwitchData.getNewCases()" is null
    	at jadx.core.dex.visitors.regions.SwitchOverStringVisitor.restoreSwitchOverString(SwitchOverStringVisitor.java:109)
    	at jadx.core.dex.visitors.regions.SwitchOverStringVisitor.visitRegion(SwitchOverStringVisitor.java:66)
    	at jadx.core.dex.visitors.regions.DepthRegionTraversal.traverseIterativeStepInternal(DepthRegionTraversal.java:77)
    	at jadx.core.dex.visitors.regions.DepthRegionTraversal.traverseIterativeStepInternal(DepthRegionTraversal.java:82)
     */
    /* JADX WARN: Removed duplicated region for block: B:176:0x0289 A[Catch: JSONException -> 0x023d, TryCatch #6 {JSONException -> 0x023d, blocks: (B:148:0x0204, B:151:0x0211, B:158:0x0234, B:160:0x0240, B:167:0x025d, B:169:0x0266, B:171:0x026e, B:181:0x0272, B:174:0x027f, B:176:0x0289, B:178:0x0296, B:183:0x0277, B:184:0x029b, B:191:0x02bc, B:193:0x02c5, B:200:0x02e2, B:202:0x02eb, B:204:0x02f3, B:207:0x0317, B:209:0x030a, B:212:0x0311, B:213:0x0326, B:215:0x032e, B:217:0x033e, B:220:0x0346, B:222:0x0356, B:223:0x0363, B:227:0x0369, B:229:0x0372, B:232:0x037a, B:236:0x038d, B:238:0x0396, B:252:0x03d9, B:254:0x03e2, B:256:0x03ea, B:258:0x0409, B:260:0x0411, B:262:0x0435, B:264:0x043d, B:266:0x044e, B:268:0x0456, B:270:0x0481, B:272:0x0489, B:274:0x049b, B:275:0x049e, B:277:0x04a2, B:241:0x039e, B:243:0x03a8, B:244:0x03ab, B:246:0x03c1, B:247:0x03d3, B:250:0x03ca), top: B:147:0x0204, inners: #2, #12, #15, #24 }] */
    /* JADX WARN: Removed duplicated region for block: B:178:0x0296 A[Catch: JSONException -> 0x023d, TryCatch #6 {JSONException -> 0x023d, blocks: (B:148:0x0204, B:151:0x0211, B:158:0x0234, B:160:0x0240, B:167:0x025d, B:169:0x0266, B:171:0x026e, B:181:0x0272, B:174:0x027f, B:176:0x0289, B:178:0x0296, B:183:0x0277, B:184:0x029b, B:191:0x02bc, B:193:0x02c5, B:200:0x02e2, B:202:0x02eb, B:204:0x02f3, B:207:0x0317, B:209:0x030a, B:212:0x0311, B:213:0x0326, B:215:0x032e, B:217:0x033e, B:220:0x0346, B:222:0x0356, B:223:0x0363, B:227:0x0369, B:229:0x0372, B:232:0x037a, B:236:0x038d, B:238:0x0396, B:252:0x03d9, B:254:0x03e2, B:256:0x03ea, B:258:0x0409, B:260:0x0411, B:262:0x0435, B:264:0x043d, B:266:0x044e, B:268:0x0456, B:270:0x0481, B:272:0x0489, B:274:0x049b, B:275:0x049e, B:277:0x04a2, B:241:0x039e, B:243:0x03a8, B:244:0x03ab, B:246:0x03c1, B:247:0x03d3, B:250:0x03ca), top: B:147:0x0204, inners: #2, #12, #15, #24 }] */
    @Override // defpackage.wb
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public void s(defpackage.p0 r10, defpackage.vb r11) {
        /*
            Method dump skipped, instructions count: 1534
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.b0.s(p0, vb):void");
    }

    /* JADX WARN: Type inference failed for: r2v2, types: [g9] */
    public Bitmap t(ByteBuffer byteBuffer, ub ubVar) {
        ImageDecoder.Source createSource;
        Bitmap decodeBitmap;
        createSource = ImageDecoder.createSource(byteBuffer);
        try {
            decodeBitmap = ImageDecoder.decodeBitmap(createSource, new ImageDecoder.OnHeaderDecodedListener() { // from class: g9
                @Override // android.graphics.ImageDecoder.OnHeaderDecodedListener
                public final void onHeaderDecoded(ImageDecoder imageDecoder, ImageDecoder.ImageInfo imageInfo, ImageDecoder.Source source) {
                    ColorSpace colorSpace;
                    Size size;
                    ColorSpace.Named unused;
                    b0 b0Var = b0.this;
                    unused = ColorSpace.Named.SRGB;
                    colorSpace = ColorSpace.get(ColorSpace.Named.SRGB);
                    imageDecoder.setTargetColorSpace(colorSpace);
                    imageDecoder.setAllocator(1);
                    e7 e7Var = (e7) b0Var.d;
                    if (e7Var != null) {
                        size = imageInfo.getSize();
                        FlutterJNI.nativeImageHeaderCallback(e7Var.a, size.getWidth(), size.getHeight());
                    }
                }
            });
            return decodeBitmap;
        } catch (IOException e) {
            Log.e("FlutterImageDecoderImplDefault", "Failed to decode image", e);
            return null;
        }
    }

    public CharSequence u(ic icVar) {
        Activity activity = ((qc) this.d).a;
        ClipboardManager clipboardManager = (ClipboardManager) activity.getSystemService("clipboard");
        CharSequence charSequence = null;
        if (clipboardManager.hasPrimaryClip()) {
            try {
                try {
                    ClipData primaryClip = clipboardManager.getPrimaryClip();
                    if (primaryClip != null) {
                        if (icVar != null) {
                            if (icVar == ic.c) {
                            }
                        }
                        ClipData.Item itemAt = primaryClip.getItemAt(0);
                        CharSequence text = itemAt.getText();
                        if (text != null) {
                            return text;
                        }
                        try {
                            Uri uri = itemAt.getUri();
                            if (uri == null) {
                                Log.w("PlatformPlugin", "Clipboard item contained no textual content nor a URI to retrieve it from.");
                                return null;
                            }
                            String scheme = uri.getScheme();
                            if (!scheme.equals("content")) {
                                Log.w("PlatformPlugin", "Clipboard item contains a Uri with scheme '" + scheme + "'that is unhandled.");
                                return null;
                            }
                            AssetFileDescriptor openTypedAssetFileDescriptor = activity.getContentResolver().openTypedAssetFileDescriptor(uri, "text/*", null);
                            CharSequence coerceToText = itemAt.coerceToText(activity);
                            if (openTypedAssetFileDescriptor == null) {
                                return coerceToText;
                            }
                            try {
                                openTypedAssetFileDescriptor.close();
                                return coerceToText;
                            } catch (IOException e) {
                                charSequence = coerceToText;
                                e = e;
                                Log.w("PlatformPlugin", "Failed to close AssetFileDescriptor while trying to read text from URI.", e);
                                return charSequence;
                            }
                        } catch (IOException e2) {
                            e = e2;
                            charSequence = text;
                        }
                    }
                } catch (IOException e3) {
                    e = e3;
                }
            } catch (FileNotFoundException unused) {
                Log.w("PlatformPlugin", "Clipboard text was unable to be received from content URI.");
                return charSequence;
            } catch (SecurityException e4) {
                Log.w("PlatformPlugin", "Attempted to get clipboard data that requires additional permission(s).\nSee the exception details for which permission(s) are required, and consider adding them to your Android Manifest as described in:\nhttps://developer.android.com/guide/topics/permissions/overview", e4);
                return charSequence;
            }
        }
        return null;
    }

    public String v(String str, String str2) {
        Context context;
        Context context2 = ((ib) this.d).b;
        if (str2 != null) {
            Locale a = ib.a(str2);
            Configuration configuration = new Configuration(context2.getResources().getConfiguration());
            configuration.setLocale(a);
            context = context2.createConfigurationContext(configuration);
        } else {
            context = context2;
        }
        int identifier = context.getResources().getIdentifier(str, "string", context2.getPackageName());
        if (identifier != 0) {
            return context.getResources().getString(identifier);
        }
        return null;
    }

    public void x(Object obj, p0 p0Var) {
        HashMap hashMap;
        HashMap hashMap2;
        q0 q0Var = (q0) this.d;
        if (((a) q0Var.c) == null) {
            p0Var.o(null);
            return;
        }
        hashMap = (HashMap) obj;
        String str = (String) hashMap.get("type");
        hashMap2 = (HashMap) hashMap.get("data");
        str.getClass();
        switch (str) {
            case "tooltip":
                String str2 = (String) hashMap2.get("message");
                if (str2 != null) {
                    io.flutter.view.b bVar = ((a) q0Var.c).a;
                    if (Build.VERSION.SDK_INT < 28) {
                        AccessibilityEvent d = bVar.d(0, 32);
                        d.getText().add(str2);
                        bVar.h(d);
                        break;
                    }
                }
                break;
            case "announce":
                String str3 = (String) hashMap2.get("message");
                if (str3 != null) {
                    a aVar = (a) q0Var.c;
                    if (Build.VERSION.SDK_INT >= 36) {
                        aVar.getClass();
                        Log.w("AccessibilityBridge", "Using AnnounceSemanticsEvent for accessibility is deprecated on Android. Migrate to using semantic properties for a more robust and accessible user experience.\nFlutter: If you are unsure why you are seeing this bug, it might be because you are using a widget that calls this method. See https://github.com/flutter/flutter/issues/165510 for more details.\nAndroid documentation: https://developer.android.com/reference/android/view/View#announceForAccessibility(java.lang.CharSequence)");
                    }
                    aVar.a.a.announceForAccessibility(str3);
                    break;
                }
                break;
            case "tap":
                Integer num = (Integer) hashMap.get("nodeId");
                if (num != null) {
                    a aVar2 = (a) q0Var.c;
                    aVar2.a.g(num.intValue(), 1);
                    break;
                }
                break;
            case "focus":
                Integer num2 = (Integer) hashMap.get("nodeId");
                if (num2 != null) {
                    a aVar3 = (a) q0Var.c;
                    aVar3.a.g(num2.intValue(), 8);
                    break;
                }
                break;
            case "longPress":
                Integer num3 = (Integer) hashMap.get("nodeId");
                if (num3 != null) {
                    a aVar4 = (a) q0Var.c;
                    aVar4.a.g(num3.intValue(), 2);
                    break;
                }
                break;
        }
        p0Var.o(null);
    }

    public b0() {
        Handler handler;
        this.c = 14;
        Looper mainLooper = Looper.getMainLooper();
        if (Build.VERSION.SDK_INT >= 28) {
            handler = Handler.createAsync(mainLooper);
        } else {
            handler = new Handler(mainLooper);
        }
        this.d = handler;
    }

    public /* synthetic */ b0(int i, Object obj) {
        this.c = i;
        this.d = obj;
    }

    public b0(f1 f1Var) {
        this.c = 6;
        new q0(f1Var, "flutter/keyboard", tf.c).k(new p0(this));
    }
}
