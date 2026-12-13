package defpackage;

import android.app.Activity;
import android.app.UiModeManager;
import android.content.ContentResolver;
import android.content.Context;
import android.content.res.Configuration;
import android.graphics.Matrix;
import android.graphics.Rect;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.util.SparseArray;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.Surface;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.ViewStructure;
import android.view.accessibility.AccessibilityManager;
import android.view.accessibility.AccessibilityNodeProvider;
import android.view.autofill.AutofillId;
import android.view.autofill.AutofillValue;
import android.view.textservice.SpellCheckerSession;
import android.view.textservice.TextServicesManager;
import android.widget.FrameLayout;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.embedding.engine.renderer.e;
import io.flutter.plugin.editing.b;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.Executor;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class y7 extends FrameLayout implements zb, na {
    public int A;
    public a8 B;
    public boolean a;
    public final p7 b;
    public final r7 c;
    public c7 d;
    public zd e;
    public zd f;
    public final HashSet g;
    public boolean h;
    public q6 i;
    public final HashSet j;
    public p0 k;
    public b l;
    public of m;
    public ib n;
    public q0 o;
    public o0 p;
    public io.flutter.view.b q;
    public TextServicesManager r;
    public nf s;
    public final n7 t;
    public final b0 u;
    public final v7 v;
    public final w7 w;
    public final l6 x;
    public u7 y;
    public int z;

    public y7(Context context, p7 p7Var) {
        super(context, null);
        this.a = false;
        this.g = new HashSet();
        this.j = new HashSet();
        this.t = new n7();
        this.u = new b0(4, this);
        this.v = new v7(this, new Handler(Looper.getMainLooper()));
        this.w = new w7(this);
        this.x = new l6(2, this);
        this.B = new a8();
        this.b = p7Var;
        this.e = p7Var;
        b();
    }

    public final void a() {
        UiModeManager uiModeManager;
        Objects.toString(this.i);
        if (c()) {
            Iterator it = this.j.iterator();
            if (it.hasNext()) {
                it.next().getClass();
                o.a();
                return;
            }
            getContext().getContentResolver().unregisterContentObserver(this.v);
            bd bdVar = this.i.s;
            SparseArray sparseArray = bdVar.m;
            SparseArray sparseArray2 = bdVar.n;
            SparseArray sparseArray3 = bdVar.p;
            for (int i = 0; i < sparseArray3.size(); i++) {
                bdVar.e.removeView((vc) sparseArray3.valueAt(i));
            }
            for (int i2 = 0; i2 < sparseArray2.size(); i2++) {
                if (sparseArray2.valueAt(i2) != null) {
                    o.a();
                    return;
                }
                bdVar.e.removeView(null);
            }
            bdVar.b();
            SparseArray sparseArray4 = bdVar.o;
            if (bdVar.e == null) {
                Log.e("PlatformViewsController", "removeOverlaySurfaces called while flutter view is null");
            } else {
                for (int i3 = 0; i3 < sparseArray4.size(); i3++) {
                    bdVar.e.removeView((View) sparseArray4.valueAt(i3));
                }
                sparseArray4.clear();
            }
            bdVar.e = null;
            bdVar.r = false;
            if (sparseArray.size() > 0) {
                sparseArray.valueAt(0).getClass();
                o.a();
                return;
            }
            ad adVar = this.i.t;
            SparseArray sparseArray5 = adVar.i;
            SparseArray sparseArray6 = adVar.j;
            for (int i4 = 0; i4 < sparseArray6.size(); i4++) {
                if (sparseArray6.valueAt(i4) != null) {
                    o.a();
                    return;
                }
                adVar.e.removeView(null);
            }
            Surface surface = adVar.m;
            if (surface != null) {
                surface.release();
                adVar.m = null;
                adVar.n = null;
            }
            adVar.e = null;
            if (sparseArray5.size() > 0) {
                sparseArray5.valueAt(0).getClass();
                o.a();
                return;
            }
            this.i.s.c();
            this.i.t.c();
            io.flutter.view.b bVar = this.q;
            bVar.t = true;
            bVar.e.c();
            bVar.r = null;
            AccessibilityManager accessibilityManager = bVar.c;
            accessibilityManager.removeAccessibilityStateChangeListener(bVar.u);
            accessibilityManager.removeTouchExplorationStateChangeListener(bVar.v);
            ContentResolver contentResolver = bVar.f;
            contentResolver.unregisterContentObserver(bVar.y);
            contentResolver.unregisterContentObserver(bVar.x);
            if (Build.VERSION.SDK_INT >= 34 && (uiModeManager = (UiModeManager) bVar.a.getContext().getSystemService("uimode")) != null) {
                uiModeManager.removeContrastChangeListener(l.e(bVar.w));
            }
            q0 q0Var = bVar.b;
            q0Var.c = null;
            ((FlutterJNI) q0Var.b).setAccessibilityDelegate(null);
            this.q = null;
            this.l.b.restartInput(this);
            this.l.b();
            int size = ((HashSet) this.o.b).size();
            if (size > 0) {
                Log.w("KeyboardManager", "A KeyboardManager was destroyed with " + size + " unhandled redispatch event(s).");
            }
            of ofVar = this.m;
            if (ofVar != null) {
                ofVar.a.d = null;
                SpellCheckerSession spellCheckerSession = ofVar.c;
                if (spellCheckerSession != null) {
                    spellCheckerSession.close();
                }
            }
            p0 p0Var = this.k;
            if (p0Var != null) {
                ((b0) p0Var.e).d = null;
            }
            e eVar = this.i.b;
            this.h = false;
            eVar.c(this.x);
            FlutterJNI flutterJNI = eVar.a;
            if (this.a) {
                flutterJNI.removeResizingFlutterUiListener(this.w);
            }
            eVar.e();
            flutterJNI.setSemanticsEnabled(false);
            zd zdVar = this.f;
            if (zdVar != null && this.e == this.d) {
                this.e = zdVar;
            }
            this.e.c();
            c7 c7Var = this.d;
            if (c7Var != null) {
                c7Var.a.close();
                removeView(this.d);
                this.d = null;
            }
            this.f = null;
            this.i = null;
        }
    }

    @Override // android.view.View
    public final void autofill(SparseArray sparseArray) {
        pg pgVar;
        g0 g0Var;
        g0 g0Var2;
        CharSequence textValue;
        b bVar = this.l;
        if (bVar == null || Build.VERSION.SDK_INT < 26 || (pgVar = bVar.f) == null || bVar.g == null || (g0Var = pgVar.j) == null) {
            return;
        }
        HashMap hashMap = new HashMap();
        for (int i = 0; i < sparseArray.size(); i++) {
            pg pgVar2 = (pg) bVar.g.get(sparseArray.keyAt(i));
            if (pgVar2 != null && (g0Var2 = pgVar2.j) != null) {
                String str = (String) g0Var2.a;
                textValue = h0.f(sparseArray.valueAt(i)).getTextValue();
                String charSequence = textValue.toString();
                rg rgVar = new rg(charSequence, charSequence.length(), charSequence.length(), -1, -1);
                if (str.equals((String) g0Var.a)) {
                    bVar.h.f(rgVar);
                } else {
                    hashMap.put(str, rgVar);
                }
            }
        }
        p0 p0Var = bVar.d;
        int i2 = bVar.e.b;
        p0Var.getClass();
        hashMap.size();
        HashMap hashMap2 = new HashMap();
        for (Map.Entry entry : hashMap.entrySet()) {
            rg rgVar2 = (rg) entry.getValue();
            hashMap2.put((String) entry.getKey(), p0.y(rgVar2.a, rgVar2.b, rgVar2.c, -1, -1));
        }
        ((q0) p0Var.d).g("TextInputClient.updateEditingStateWithTag", Arrays.asList(Integer.valueOf(i2), hashMap2), null);
    }

    public final void b() {
        p7 p7Var = this.b;
        if (p7Var != null) {
            addView(p7Var);
        } else {
            r7 r7Var = this.c;
            if (r7Var != null) {
                addView(r7Var);
            } else {
                addView(this.d);
            }
        }
        this.a = dh.i(getContext());
        setFocusable(true);
        setFocusableInTouchMode(true);
        if (Build.VERSION.SDK_INT >= 26) {
            setImportantForAutofill(1);
        }
    }

    public final boolean c() {
        q6 q6Var = this.i;
        return q6Var != null && q6Var.b == this.e.getAttachedRenderer();
    }

    @Override // android.view.View
    public final boolean checkInputConnectionProxy(View view) {
        q6 q6Var = this.i;
        if (q6Var == null) {
            return super.checkInputConnectionProxy(view);
        }
        HashMap hashMap = q6Var.s.l;
        if (view == null || !hashMap.containsKey(view.getContext())) {
            return false;
        }
        View view2 = (View) hashMap.get(view.getContext());
        if (view2 == view) {
            return true;
        }
        return view2.checkInputConnectionProxy(view);
    }

    /* JADX WARN: Code restructure failed: missing block: B:17:0x004b, code lost:
    
        if (r1 != false) goto L20;
     */
    /* JADX WARN: Removed duplicated region for block: B:24:0x0092  */
    /* JADX WARN: Removed duplicated region for block: B:27:0x00b0  */
    /* JADX WARN: Removed duplicated region for block: B:41:0x00b6  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void d() {
        /*
            Method dump skipped, instructions count: 268
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.y7.d():void");
    }

    @Override // android.view.ViewGroup, android.view.View
    public final boolean dispatchKeyEvent(KeyEvent keyEvent) {
        if (keyEvent.getAction() == 0 && keyEvent.getRepeatCount() == 0) {
            getKeyDispatcherState().startTracking(keyEvent, this);
        } else if (keyEvent.getAction() == 1) {
            getKeyDispatcherState().handleUpEvent(keyEvent);
        }
        return (c() && this.o.f(keyEvent)) || super.dispatchKeyEvent(keyEvent);
    }

    public final void e() {
        if (!c()) {
            Log.w("FlutterView", "Tried to send viewport metrics from Android to Flutter but this FlutterView was not attached to a FlutterEngine.");
            return;
        }
        float f = getResources().getDisplayMetrics().density;
        n7 n7Var = this.t;
        n7Var.a = f;
        n7Var.t = ViewConfiguration.get(getContext()).getScaledTouchSlop();
        e eVar = this.i.b;
        eVar.getClass();
        int i = n7Var.b;
        ArrayList arrayList = n7Var.z;
        ArrayList arrayList2 = n7Var.y;
        if (i == 0) {
            int i2 = n7Var.d;
            int i3 = n7Var.e;
            if (i2 <= 0 && i3 <= 0) {
                return;
            }
        } else {
            int i4 = n7Var.c;
            if (i4 == 0) {
                int i5 = n7Var.f;
                int i6 = n7Var.g;
                if (i5 <= 0 && i6 <= 0) {
                    return;
                }
            } else if (i <= 0 || i4 <= 0 || n7Var.a <= 0.0f) {
                return;
            }
        }
        arrayList2.size();
        arrayList.size();
        int size = arrayList.size() + arrayList2.size();
        int[] iArr = new int[size * 4];
        int[] iArr2 = new int[size];
        int[] iArr3 = new int[size];
        for (int i7 = 0; i7 < arrayList2.size(); i7++) {
            l7 l7Var = (l7) arrayList2.get(i7);
            int i8 = i7 * 4;
            Rect rect = l7Var.a;
            iArr[i8] = rect.left;
            iArr[i8 + 1] = rect.top;
            iArr[i8 + 2] = rect.right;
            iArr[i8 + 3] = rect.bottom;
            iArr2[i7] = d6.f(l7Var.b);
            iArr3[i7] = d6.f(l7Var.c);
        }
        int size2 = arrayList2.size() * 4;
        for (int i9 = 0; i9 < arrayList.size(); i9++) {
            l7 l7Var2 = (l7) arrayList.get(i9);
            int i10 = (i9 * 4) + size2;
            Rect rect2 = l7Var2.a;
            iArr[i10] = rect2.left;
            iArr[i10 + 1] = rect2.top;
            iArr[i10 + 2] = rect2.right;
            iArr[i10 + 3] = rect2.bottom;
            iArr2[arrayList2.size() + i9] = d6.f(l7Var2.b);
            iArr3[arrayList2.size() + i9] = d6.f(l7Var2.c);
        }
        eVar.a.setViewportMetrics(n7Var.a, n7Var.b, n7Var.c, n7Var.h, n7Var.i, n7Var.j, n7Var.k, n7Var.l, n7Var.m, n7Var.n, n7Var.o, n7Var.p, n7Var.q, n7Var.r, n7Var.s, n7Var.t, iArr, iArr2, iArr3, n7Var.d, n7Var.e, n7Var.f, n7Var.g, n7Var.u, n7Var.v, n7Var.w, n7Var.x);
    }

    @Override // android.view.View
    public AccessibilityNodeProvider getAccessibilityNodeProvider() {
        io.flutter.view.b bVar = this.q;
        if (bVar == null || !bVar.c.isEnabled()) {
            return null;
        }
        return this.q;
    }

    public q6 getAttachedFlutterEngine() {
        return this.i;
    }

    public f1 getBinaryMessenger() {
        return this.i.c;
    }

    public c7 getCurrentImageSurface() {
        return this.d;
    }

    public n7 getViewportMetrics() {
        return this.t;
    }

    /* JADX WARN: Code restructure failed: missing block: B:18:0x01b6, code lost:
    
        r3 = r18.getDisplayCutout();
     */
    /* JADX WARN: Removed duplicated region for block: B:71:0x0139  */
    /* JADX WARN: Removed duplicated region for block: B:78:0x0150  */
    /* JADX WARN: Removed duplicated region for block: B:85:0x017f A[ADDED_TO_REGION] */
    /* JADX WARN: Removed duplicated region for block: B:89:0x01a2  */
    /* JADX WARN: Removed duplicated region for block: B:91:0x01a4  */
    /* JADX WARN: Removed duplicated region for block: B:95:0x0175  */
    /* JADX WARN: Removed duplicated region for block: B:97:0x013e  */
    @Override // android.view.View
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final android.view.WindowInsets onApplyWindowInsets(android.view.WindowInsets r18) {
        /*
            Method dump skipped, instructions count: 629
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.y7.onApplyWindowInsets(android.view.WindowInsets):android.view.WindowInsets");
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r7v3, types: [m3] */
    @Override // android.view.ViewGroup, android.view.View
    public final void onAttachedToWindow() {
        nf nfVar;
        super.onAttachedToWindow();
        h3 h3Var = null;
        try {
            yh yhVar = zh.b;
            Context context = getContext();
            yhVar.getClass();
            nfVar = new nf(4, new p0(yh.a(context)));
        } catch (NoClassDefFoundError unused) {
            nfVar = null;
        }
        this.s = nfVar;
        Activity g = p9.g(getContext());
        nf nfVar2 = this.s;
        if (nfVar2 == null || g == null) {
            return;
        }
        this.y = new u7(0, this);
        Context context2 = getContext();
        Executor a = Build.VERSION.SDK_INT >= 28 ? e3.a(context2) : new i5(new Handler(context2.getMainLooper()));
        u7 u7Var = this.y;
        p0 p0Var = (p0) nfVar2.d;
        a.getClass();
        u7Var.getClass();
        p0 p0Var2 = (p0) p0Var.e;
        nf nfVar3 = (nf) p0Var.d;
        nfVar3.getClass();
        w1 w1Var = new w1(nfVar3, g, h3Var, 1);
        b5 b5Var = b5.c;
        q1 q1Var = new q1(w1Var, b5Var, -2, 1);
        k4 k4Var = u4.a;
        c9 c9Var = ob.a;
        if (c9Var.a(n0.j) != null) {
            throw new IllegalArgumentException(("Flow context cannot contain job in it. Had " + c9Var).toString());
        }
        if (!c9Var.equals(b5Var)) {
            m3 j = c9Var.j(b5Var);
            if (!p9.a(j, b5Var)) {
                q1Var = new q1(q1Var.g, j, -2, 1);
            }
        }
        LinkedHashMap linkedHashMap = (LinkedHashMap) p0Var2.e;
        ReentrantLock reentrantLock = (ReentrantLock) p0Var2.d;
        reentrantLock.lock();
        try {
            if (linkedHashMap.get(u7Var) == null) {
                k5 k5Var = new k5(a);
                g3 g3Var = new g3(k5Var.a(n0.j) != null ? k5Var : g4.i(k5Var, new v9()));
                r1 r1Var = new r1(q1Var, u7Var, null);
                b qfVar = new qf(p9.j(g3Var, b5Var), true);
                qfVar.M(1, qfVar, r1Var);
                linkedHashMap.put(u7Var, qfVar);
            }
        } finally {
            reentrantLock.unlock();
        }
    }

    @Override // android.view.View
    public final void onConfigurationChanged(Configuration configuration) {
        super.onConfigurationChanged(configuration);
        if (this.i != null) {
            this.n.b(configuration);
            d();
            p9.c(getContext(), this.i);
        }
    }

    /* JADX WARN: Code restructure failed: missing block: B:29:0x0057, code lost:
    
        if (r2.c != false) goto L32;
     */
    /* JADX WARN: Removed duplicated region for block: B:46:0x00b0  */
    /* JADX WARN: Removed duplicated region for block: B:47:0x00b3  */
    @Override // android.view.View
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final android.view.inputmethod.InputConnection onCreateInputConnection(android.view.inputmethod.EditorInfo r17) {
        /*
            Method dump skipped, instructions count: 340
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.y7.onCreateInputConnection(android.view.inputmethod.EditorInfo):android.view.inputmethod.InputConnection");
    }

    @Override // android.view.ViewGroup, android.view.View
    public final void onDetachedFromWindow() {
        u7 u7Var;
        nf nfVar = this.s;
        if (nfVar != null && (u7Var = this.y) != null) {
            p0 p0Var = (p0) ((p0) nfVar.d).e;
            LinkedHashMap linkedHashMap = (LinkedHashMap) p0Var.e;
            ReentrantLock reentrantLock = (ReentrantLock) p0Var.d;
            reentrantLock.lock();
            try {
                aa aaVar = (aa) linkedHashMap.get(u7Var);
                if (aaVar != null) {
                    aaVar.g(null);
                }
                reentrantLock.unlock();
            } catch (Throwable th) {
                reentrantLock.unlock();
                throw th;
            }
        }
        this.y = null;
        this.s = null;
        super.onDetachedFromWindow();
    }

    @Override // android.view.View
    public final boolean onGenericMotionEvent(MotionEvent motionEvent) {
        if (c()) {
            o0 o0Var = this.p;
            Context context = getContext();
            o0Var.getClass();
            boolean isFromSource = motionEvent.isFromSource(2);
            boolean z = motionEvent.getActionMasked() == 7 || motionEvent.getActionMasked() == 8;
            if (isFromSource && z) {
                int b = o0.b(motionEvent.getActionMasked());
                ByteBuffer allocateDirect = ByteBuffer.allocateDirect(motionEvent.getPointerCount() * 288);
                allocateDirect.order(ByteOrder.LITTLE_ENDIAN);
                o0Var.a(motionEvent, motionEvent.getActionIndex(), b, 0, o0.f, allocateDirect, context);
                if (allocateDirect.position() % 288 != 0) {
                    throw new AssertionError("Packet position is not on field boundary.");
                }
                o0Var.a.a.dispatchPointerDataPacket(allocateDirect, allocateDirect.position());
                return true;
            }
        }
        return super.onGenericMotionEvent(motionEvent);
    }

    @Override // android.view.View
    public final boolean onHoverEvent(MotionEvent motionEvent) {
        return !c() ? super.onHoverEvent(motionEvent) : this.q.e(motionEvent, false);
    }

    @Override // android.widget.FrameLayout, android.view.View
    public final void onMeasure(int i, int i2) {
        this.z = View.MeasureSpec.getMode(i);
        this.A = View.MeasureSpec.getMode(i2);
        super.onMeasure(i, i2);
    }

    @Override // android.view.View
    public final void onProvideAutofillVirtualStructure(ViewStructure viewStructure, int i) {
        Rect rect;
        super.onProvideAutofillVirtualStructure(viewStructure, i);
        b bVar = this.l;
        if (bVar == null || Build.VERSION.SDK_INT < 26 || bVar.g == null) {
            return;
        }
        String str = (String) bVar.f.j.a;
        AutofillId autofillId = viewStructure.getAutofillId();
        for (int i2 = 0; i2 < bVar.g.size(); i2++) {
            int keyAt = bVar.g.keyAt(i2);
            g0 g0Var = ((pg) bVar.g.valueAt(i2)).j;
            if (g0Var != null) {
                viewStructure.addChildCount(1);
                ViewStructure newChild = viewStructure.newChild(i2);
                newChild.setAutofillId(autofillId, keyAt);
                String[] strArr = (String[]) g0Var.c;
                if (strArr.length > 0) {
                    newChild.setAutofillHints(strArr);
                }
                newChild.setAutofillType(1);
                newChild.setVisibility(0);
                String str2 = (String) g0Var.b;
                if (str2 != null) {
                    newChild.setHint(str2);
                }
                if (str.hashCode() != keyAt || (rect = bVar.m) == null) {
                    newChild.setDimens(0, 0, 0, 0, 1, 1);
                    newChild.setAutofillValue(AutofillValue.forText(((rg) g0Var.d).a));
                } else {
                    newChild.setDimens(rect.left, rect.top, 0, 0, rect.width(), bVar.m.height());
                    newChild.setAutofillValue(AutofillValue.forText(bVar.h));
                }
            }
        }
    }

    @Override // android.view.View
    public final void onSizeChanged(int i, int i2, int i3, int i4) {
        super.onSizeChanged(i, i2, i3, i4);
        n7 n7Var = this.t;
        n7Var.b = i;
        n7Var.c = i2;
        boolean z = this.a;
        if (z && this.A == 0) {
            n7Var.f = 0;
            n7Var.g = 8192;
        } else {
            n7Var.f = i2;
            n7Var.g = i2;
        }
        if (z && this.z == 0) {
            n7Var.d = 0;
            n7Var.e = 8192;
        } else {
            n7Var.d = i;
            n7Var.e = i;
        }
        e();
    }

    @Override // android.view.View
    public final boolean onTouchEvent(MotionEvent motionEvent) {
        if (!c()) {
            return super.onTouchEvent(motionEvent);
        }
        requestUnbufferedDispatch(motionEvent);
        o0 o0Var = this.p;
        Matrix matrix = o0.f;
        o0Var.getClass();
        int actionMasked = motionEvent.getActionMasked();
        int b = o0.b(motionEvent.getActionMasked());
        char c = 5;
        int i = 0;
        boolean z = actionMasked == 0 || actionMasked == 5;
        boolean z2 = !z && (actionMasked == 1 || actionMasked == 6);
        int toolType = motionEvent.getToolType(motionEvent.getActionIndex());
        if (toolType == 1) {
            c = 0;
        } else if (toolType == 2) {
            c = 2;
        } else if (toolType == 3) {
            c = 1;
        } else if (toolType == 4) {
            c = 3;
        }
        int i2 = (z2 && c == 0) ? 1 : 0;
        int pointerCount = motionEvent.getPointerCount();
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect((pointerCount + i2) * 288);
        allocateDirect.order(ByteOrder.LITTLE_ENDIAN);
        if (z) {
            o0Var.a(motionEvent, motionEvent.getActionIndex(), b, 0, matrix, allocateDirect, null);
        } else if (z2) {
            while (i < pointerCount) {
                if (i != motionEvent.getActionIndex() && motionEvent.getToolType(i) == 1) {
                    o0Var.a(motionEvent, i, 5, 1, matrix, allocateDirect, null);
                }
                i++;
            }
            o0Var.a(motionEvent, motionEvent.getActionIndex(), b, 0, matrix, allocateDirect, null);
            if (i2 != 0) {
                o0Var.a(motionEvent, motionEvent.getActionIndex(), 2, 0, matrix, allocateDirect, null);
            }
        } else {
            while (i < pointerCount) {
                o0Var.a(motionEvent, i, b, (pointerCount << 8) | 2, matrix, allocateDirect, null);
                i++;
            }
        }
        if (allocateDirect.position() % 288 != 0) {
            throw new AssertionError("Packet position is not on field boundary");
        }
        o0Var.a.a.dispatchPointerDataPacket(allocateDirect, allocateDirect.position());
        return true;
    }

    public void setDelegate(a8 a8Var) {
        this.B = a8Var;
    }

    @Override // android.view.View
    public void setVisibility(int i) {
        super.setVisibility(i);
        zd zdVar = this.e;
        if (zdVar instanceof p7) {
            ((p7) zdVar).setVisibility(i);
        }
    }

    public void setWindowInfoListenerDisplayFeatures(ri riVar) {
        b8 b8Var = b8.d;
        List<e9> list = riVar.a;
        ArrayList arrayList = new ArrayList();
        for (e9 e9Var : list) {
            e9Var.a.a().toString();
            int i = 1;
            if (e9Var instanceof e9) {
                h1 h1Var = e9Var.a;
                int i2 = ((h1Var.c - h1Var.a == 0 || h1Var.d - h1Var.b == 0) ? b8.c : b8Var) == b8Var ? 3 : 2;
                b8 b8Var2 = e9Var.c;
                if (b8Var2 == b8.e) {
                    i = 2;
                } else if (b8Var2 == b8.f) {
                    i = 3;
                }
                arrayList.add(new l7(h1Var.a(), i2, i));
            } else {
                arrayList.add(new l7(e9Var.a.a(), 1, 1));
            }
        }
        ArrayList arrayList2 = this.t.y;
        arrayList2.clear();
        arrayList2.addAll(arrayList);
        e();
    }

    public y7(Context context, r7 r7Var) {
        super(context, null);
        this.a = false;
        this.g = new HashSet();
        this.j = new HashSet();
        this.t = new n7();
        this.u = new b0(4, this);
        this.v = new v7(this, new Handler(Looper.getMainLooper()));
        this.w = new w7(this);
        this.x = new l6(2, this);
        this.B = new a8();
        this.c = r7Var;
        this.e = r7Var;
        b();
    }
}
