package io.flutter.view;

import android.R;
import android.app.UiModeManager;
import android.content.ContentResolver;
import android.content.Context;
import android.graphics.Rect;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.text.SpannableString;
import android.text.TextUtils;
import android.view.MotionEvent;
import android.view.View;
import android.view.accessibility.AccessibilityEvent;
import android.view.accessibility.AccessibilityManager;
import android.view.accessibility.AccessibilityNodeInfo;
import android.view.accessibility.AccessibilityNodeProvider;
import defpackage.a0;
import defpackage.a1;
import defpackage.b0;
import defpackage.d6;
import defpackage.g0;
import defpackage.l;
import defpackage.n;
import defpackage.n0;
import defpackage.o;
import defpackage.p;
import defpackage.q;
import defpackage.q0;
import defpackage.r;
import defpackage.t;
import defpackage.v;
import defpackage.w;
import defpackage.wc;
import defpackage.x;
import defpackage.y;
import defpackage.z;
import defpackage.zi;
import io.flutter.embedding.engine.FlutterJNI;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.concurrent.Executor;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class b extends AccessibilityNodeProvider {
    public final View a;
    public final q0 b;
    public final AccessibilityManager c;
    public final AccessibilityViewEmbedder d;
    public final wc e;
    public final ContentResolver f;
    public final HashMap g;
    public final HashMap h;
    public a0 i;
    public Integer j;
    public int k;
    public String l;
    public a0 m;
    public a0 n;
    public a0 o;
    public final ArrayList p;
    public int q;
    public b0 r;
    public boolean s;
    public boolean t;
    public final q u;
    public final r v;
    public final w w;
    public final z x;
    public final y y;
    public static final int[] B = d6.g(33);
    public static final int z = 267386881;
    public static final int A = -1;

    public b(View view, q0 q0Var, AccessibilityManager accessibilityManager, ContentResolver contentResolver, wc wcVar) {
        Executor mainExecutor;
        AccessibilityViewEmbedder accessibilityViewEmbedder = new AccessibilityViewEmbedder(view, 65536);
        this.g = new HashMap();
        this.h = new HashMap();
        this.k = 0;
        this.p = new ArrayList();
        this.q = 0;
        this.s = false;
        this.t = false;
        a aVar = new a(this);
        q qVar = new q(this);
        this.u = qVar;
        int i = Build.VERSION.SDK_INT;
        w nVar = i >= 34 ? new n(this) : new o();
        this.w = nVar;
        this.a = view;
        this.b = q0Var;
        this.c = accessibilityManager;
        this.f = contentResolver;
        this.d = accessibilityViewEmbedder;
        this.e = wcVar;
        q0Var.c = aVar;
        ((FlutterJNI) q0Var.b).setAccessibilityDelegate(aVar);
        qVar.onAccessibilityStateChanged(accessibilityManager.isEnabled());
        accessibilityManager.addAccessibilityStateChangeListener(qVar);
        r rVar = new r(this, accessibilityManager);
        this.v = rVar;
        rVar.onTouchExplorationStateChanged(accessibilityManager.isTouchExplorationEnabled());
        accessibilityManager.addTouchExplorationStateChangeListener(rVar);
        this.k |= 128;
        y yVar = new y(this);
        this.y = yVar;
        m(yVar.a, yVar.a());
        contentResolver.registerContentObserver(Settings.Global.getUriFor("transition_animation_scale"), false, yVar);
        if (i >= 31 && view.getResources() != null) {
            m(4, v.a(view.getResources().getConfiguration()));
        }
        z zVar = new z(this);
        this.x = zVar;
        m(zVar.a, zVar.a());
        contentResolver.registerContentObserver(Settings.Secure.getUriFor("accessibility_display_inversion_enabled"), false, zVar);
        if (i >= 34) {
            k();
            Context context = view.getContext();
            UiModeManager uiModeManager = (UiModeManager) context.getSystemService("uimode");
            if (uiModeManager != null) {
                mainExecutor = context.getMainExecutor();
                uiModeManager.addContrastChangeListener(mainExecutor, l.d(nVar));
            }
        }
        wcVar.g(this);
    }

    public static String c(ByteBuffer byteBuffer, String[] strArr) {
        int i = byteBuffer.getInt();
        if (i == A) {
            return null;
        }
        return strArr[i];
    }

    public final x a(int i) {
        Integer valueOf = Integer.valueOf(i);
        HashMap hashMap = this.h;
        x xVar = (x) hashMap.get(valueOf);
        if (xVar != null) {
            return xVar;
        }
        x xVar2 = new x();
        xVar2.c = -1;
        xVar2.b = i;
        xVar2.a = z + i;
        hashMap.put(Integer.valueOf(i), xVar2);
        return xVar2;
    }

    public final a0 b(int i) {
        Integer valueOf = Integer.valueOf(i);
        HashMap hashMap = this.g;
        a0 a0Var = (a0) hashMap.get(valueOf);
        if (a0Var != null) {
            return a0Var;
        }
        a0 a0Var2 = new a0(this);
        a0Var2.b = i;
        hashMap.put(Integer.valueOf(i), a0Var2);
        return a0Var2;
    }

    @Override // android.view.accessibility.AccessibilityNodeProvider
    public final AccessibilityNodeInfo createAccessibilityNodeInfo(int i) {
        n0 n0Var;
        boolean h;
        int i2;
        String str;
        int i3;
        int i4;
        boolean z2 = true;
        j(true);
        if (i >= 65536) {
            return this.d.createAccessibilityNodeInfo(i);
        }
        HashMap hashMap = this.g;
        View view = this.a;
        if (i == -1) {
            AccessibilityNodeInfo obtain = AccessibilityNodeInfo.obtain(view);
            view.onInitializeAccessibilityNodeInfo(obtain);
            if (hashMap.containsKey(0)) {
                obtain.addChild(view, 0);
            }
            obtain.setImportantForAccessibility(false);
            return obtain;
        }
        a0 a0Var = (a0) hashMap.get(Integer.valueOf(i));
        if (a0Var == null) {
            return null;
        }
        int i5 = a0Var.i;
        wc wcVar = this.e;
        if (i5 != -1 && wcVar.k(i5)) {
            wcVar.q(a0Var.i);
            return null;
        }
        AccessibilityNodeInfo obtain2 = AccessibilityNodeInfo.obtain(view, i);
        obtain2.setImportantForAccessibility((a0Var.h(12) || (a0Var.e() == null && a0Var.d == 0)) ? false : true);
        obtain2.setViewIdResourceName("");
        String str2 = a0Var.o;
        if (str2 != null) {
            obtain2.setViewIdResourceName(str2);
        }
        obtain2.setPackageName(view.getContext().getPackageName());
        obtain2.setClassName("android.view.View");
        obtain2.setSource(view, i);
        int f = d6.f(B[a0Var.E]);
        if (f == 12) {
            n0Var = zi.e;
        } else if (f == 23) {
            n0Var = zi.d;
        } else if (f != 25) {
            switch (f) {
                case 14:
                    n0Var = zi.f;
                    break;
                case 15:
                case 16:
                case 17:
                    n0Var = zi.i;
                    break;
                case 18:
                    n0Var = zi.g;
                    break;
                default:
                    n0Var = zi.j;
                    break;
            }
        } else {
            n0Var = zi.h;
        }
        obtain2.setFocusable(a0Var.j());
        b bVar = a0Var.a;
        a0 a0Var2 = bVar.m;
        if (a0Var2 != null) {
            obtain2.setFocused(a0Var2.b == a0Var.b);
        }
        a0 a0Var3 = bVar.i;
        if (a0Var3 != null) {
            obtain2.setAccessibilityFocused(a0Var3.b == a0Var.b);
        }
        a0 a0Var4 = bVar.i;
        if (a0Var4 == null || a0Var4.b != a0Var.b) {
            obtain2.addAction(64);
        } else {
            obtain2.addAction(128);
        }
        if (a0Var.g(t.SET_SELECTION)) {
            obtain2.addAction(131072);
        }
        if (a0Var.g(t.COPY)) {
            obtain2.addAction(16384);
        }
        if (a0Var.g(t.CUT)) {
            obtain2.addAction(65536);
        }
        if (a0Var.g(t.PASTE)) {
            obtain2.addAction(32768);
        }
        if (a0Var.g(t.SET_TEXT)) {
            obtain2.addAction(2097152);
        }
        if (a0Var.g(t.DISMISS)) {
            obtain2.setDismissable(true);
            obtain2.addAction(1048576);
        }
        t tVar = t.TAP;
        if (a0Var.g(tVar)) {
            if (a0Var.Z != null) {
                obtain2.addAction(new AccessibilityNodeInfo.AccessibilityAction(16, a0Var.Z.e));
                obtain2.setClickable(true);
            } else {
                obtain2.addAction(16);
                obtain2.setClickable(true);
            }
        }
        if (a0Var.g(t.LONG_PRESS)) {
            if (a0Var.a0 != null) {
                obtain2.addAction(new AccessibilityNodeInfo.AccessibilityAction(32, a0Var.a0.e));
                obtain2.setLongClickable(true);
            } else {
                obtain2.addAction(32);
                obtain2.setLongClickable(true);
            }
        }
        if (a0Var.h(16)) {
            obtain2.setLiveRegion(1);
        }
        obtain2.setSelected(a0Var.h(3));
        if (Build.VERSION.SDK_INT >= 28) {
            obtain2.setHeading(a0Var.F > 0);
        }
        ArrayList arrayList = a0Var.Y;
        if (arrayList != null) {
            int size = arrayList.size();
            int i6 = 0;
            while (i6 < size) {
                Object obj = arrayList.get(i6);
                i6++;
                x xVar = (x) obj;
                obtain2.addAction(new AccessibilityNodeInfo.AccessibilityAction(xVar.a, xVar.d));
            }
        }
        if (a0Var.h(5)) {
            obtain2.setPassword(a0Var.h(11));
            if (!a0Var.h(21)) {
                obtain2.setClassName("android.widget.EditText");
            }
            obtain2.setEditable(!a0Var.h(21));
            int i7 = a0Var.g;
            if (i7 != -1 && (i4 = a0Var.h) != -1) {
                obtain2.setTextSelection(i7, i4);
            }
            a0 a0Var5 = bVar.i;
            if (a0Var5 != null && a0Var5.b == a0Var.b) {
                obtain2.setLiveRegion(1);
            }
            if (a0Var.g(t.MOVE_CURSOR_FORWARD_BY_CHARACTER)) {
                obtain2.addAction(256);
                i3 = 1;
            } else {
                i3 = 0;
            }
            if (a0Var.g(t.MOVE_CURSOR_BACKWARD_BY_CHARACTER)) {
                obtain2.addAction(512);
                i3 = 1;
            }
            if (a0Var.g(t.MOVE_CURSOR_FORWARD_BY_WORD)) {
                obtain2.addAction(256);
                i3 |= 2;
            }
            if (a0Var.g(t.MOVE_CURSOR_BACKWARD_BY_WORD)) {
                obtain2.addAction(512);
                i3 |= 2;
            }
            obtain2.setMovementGranularities(i3);
            if (a0Var.e >= 0) {
                String str3 = a0Var.r;
                obtain2.setMaxTextLength(((str3 == null ? 0 : str3.length()) - a0Var.f) + a0Var.e);
            }
        }
        if (a0Var.h(4)) {
            h = true;
        } else {
            String str4 = a0Var.A;
            h = (str4 == null || str4.isEmpty()) ? a0Var.h(23) : false;
        }
        if (h) {
            obtain2.setClassName("android.widget.Button");
        }
        if (a0Var.h(15)) {
            obtain2.setClassName("android.widget.ImageView");
        }
        if (!a0Var.g(tVar) && a0Var.h(24)) {
            obtain2.addAction(16);
            obtain2.setClickable(true);
        }
        t tVar2 = t.INCREASE;
        boolean g = a0Var.g(tVar2);
        t tVar3 = t.DECREASE;
        if (g || a0Var.g(tVar3)) {
            obtain2.setClassName("android.widget.SeekBar");
            if (a0Var.g(tVar2)) {
                obtain2.addAction(4096);
            }
            if (a0Var.g(tVar3)) {
                obtain2.addAction(8192);
            }
        }
        t tVar4 = t.SCROLL_LEFT;
        boolean g2 = a0Var.g(tVar4);
        t tVar5 = t.SCROLL_DOWN;
        t tVar6 = t.SCROLL_UP;
        t tVar7 = t.SCROLL_RIGHT;
        if (g2 || a0Var.g(tVar6) || a0Var.g(tVar7) || a0Var.g(tVar5)) {
            obtain2.setScrollable(true);
            if (a0Var.h(19)) {
                if (a0Var.g(tVar4) || a0Var.g(tVar7)) {
                    obtain2.setClassName("android.widget.HorizontalScrollView");
                } else {
                    obtain2.setClassName("android.widget.ScrollView");
                }
            }
        }
        if (a0Var.g(tVar4) || a0Var.g(tVar6)) {
            obtain2.addAction(4096);
        }
        if (a0Var.g(tVar7) || a0Var.g(tVar5)) {
            obtain2.addAction(8192);
        }
        if (bVar.l(a0Var)) {
            if (a0Var.g(tVar4) || a0Var.g(tVar7)) {
                if (Build.VERSION.SDK_INT < 33) {
                    obtain2.setCollectionInfo(AccessibilityNodeInfo.CollectionInfo.obtain(1, a0Var.j, false));
                } else {
                    obtain2.setCollectionInfo(a1.u(a0Var.j));
                }
            } else if (Build.VERSION.SDK_INT < 33) {
                obtain2.setCollectionInfo(AccessibilityNodeInfo.CollectionInfo.obtain(a0Var.j, 1, false));
            } else {
                obtain2.setCollectionInfo(a1.k(a0Var.j));
            }
        }
        a0 a0Var6 = a0Var.V;
        if (a0Var6 != null && bVar.l(a0Var6) && a0Var.V.h(19)) {
            a0 a0Var7 = a0Var.V;
            ArrayList arrayList2 = a0Var7.W;
            boolean z3 = (a0Var7.g(tVar4) || a0Var7.g(tVar7)) ? false : true;
            int indexOf = arrayList2.indexOf(a0Var);
            if (z3) {
                if (Build.VERSION.SDK_INT < 33) {
                    obtain2.setCollectionItemInfo(AccessibilityNodeInfo.CollectionItemInfo.obtain(indexOf, 1, 0, 1, a0Var.h(10)));
                } else {
                    obtain2.setCollectionItemInfo(a1.l(indexOf, a0Var.h(10)));
                }
            } else if (Build.VERSION.SDK_INT < 33) {
                obtain2.setCollectionItemInfo(AccessibilityNodeInfo.CollectionItemInfo.obtain(0, 1, indexOf, 1, a0Var.h(10)));
            } else {
                obtain2.setCollectionItemInfo(a1.v(indexOf, a0Var.h(10)));
            }
        }
        if (a0Var.h(5)) {
            g0 g0Var = new g0();
            g0Var.a = a0Var.r;
            g0Var.d = a0Var.s;
            g0Var.b = a0Var.b();
            obtain2.setText(g0Var.a());
            if (Build.VERSION.SDK_INT >= 28) {
                g0 g0Var2 = new g0();
                g0Var2.a = a0Var.p;
                g0Var2.d = a0Var.q;
                g0Var2.c = a0Var.A;
                g0Var2.b = a0Var.b();
                SpannableString a = g0Var2.a();
                g0 g0Var3 = new g0();
                g0Var3.a = a0Var.x;
                g0Var3.d = a0Var.y;
                g0Var3.b = a0Var.b();
                CharSequence[] charSequenceArr = {a, g0Var3.a()};
                CharSequence charSequence = null;
                for (int i8 = 0; i8 < 2; i8++) {
                    CharSequence charSequence2 = charSequenceArr[i8];
                    if (charSequence2 != null && charSequence2.length() > 0) {
                        if (charSequence != null && charSequence.length() != 0) {
                            charSequence2 = TextUtils.concat(charSequence, ", ", charSequence2);
                        }
                        charSequence = charSequence2;
                    }
                }
                i2 = 3;
                obtain2.setHintText(charSequence);
            } else {
                i2 = 3;
            }
        } else {
            i2 = 3;
            if (!a0Var.h(12)) {
                CharSequence e = a0Var.e();
                if (Build.VERSION.SDK_INT < 28 && a0Var.z != null) {
                    e = ((Object) (e != null ? e : "")) + "\n" + a0Var.z;
                }
                if (e != null) {
                    obtain2.setContentDescription(e);
                }
            }
        }
        int i9 = Build.VERSION.SDK_INT;
        if (i9 >= 28 && (str = a0Var.z) != null) {
            obtain2.setTooltipText(str);
            if (a0Var.e() == null) {
                obtain2.setContentDescription(a0Var.z);
            }
        }
        boolean h2 = a0Var.h(1);
        boolean h3 = a0Var.h(17);
        obtain2.setCheckable(h2 || h3);
        if (h2) {
            if (a0Var.h(9)) {
                obtain2.setClassName("android.widget.RadioButton");
            } else {
                obtain2.setClassName("android.widget.CheckBox");
            }
            boolean h4 = a0Var.h(2);
            boolean h5 = a0Var.h(26);
            if (i9 >= 36) {
                obtain2.setChecked(h5 ? 2 : h4 ? 1 : 0);
            } else {
                obtain2.setChecked(h4);
            }
        } else if (h3) {
            obtain2.setClassName("android.widget.Switch");
            boolean h6 = a0Var.h(18);
            if (i9 >= 36) {
                obtain2.setChecked(h6 ? 1 : 0);
            } else {
                obtain2.setChecked(h6);
            }
        }
        if (i9 >= 36 && a0Var.h(27)) {
            obtain2.setExpandedState(a0Var.h(28) ? i2 : 1);
            if (a0Var.g(t.EXPAND)) {
                obtain2.addAction(262144);
            }
            if (a0Var.g(t.COLLAPSE)) {
                obtain2.addAction(524288);
            }
        }
        n0Var.m(obtain2, a0Var);
        a0 a0Var8 = a0Var.V;
        if (a0Var8 != null) {
            obtain2.setParent(view, a0Var8.b);
        } else {
            obtain2.setParent(view);
        }
        int i10 = a0Var.G;
        if (i10 != -1) {
            obtain2.setTraversalAfter(view, i10);
        }
        Rect rect = a0Var.f0;
        a0 a0Var9 = a0Var.V;
        if (a0Var9 != null) {
            Rect rect2 = a0Var9.f0;
            Rect rect3 = new Rect(rect);
            rect3.offset(-rect2.left, -rect2.top);
            obtain2.setBoundsInParent(rect3);
        } else {
            obtain2.setBoundsInParent(rect);
        }
        Rect rect4 = new Rect(rect);
        int[] iArr = new int[2];
        view.getLocationOnScreen(iArr);
        rect4.offset(iArr[0], iArr[1]);
        obtain2.setBoundsInScreen(rect4);
        obtain2.setVisibleToUser(true);
        if (a0Var.h(7) && !a0Var.h(8)) {
            z2 = false;
        }
        obtain2.setEnabled(z2);
        ArrayList arrayList3 = a0Var.W;
        int size2 = arrayList3.size();
        int i11 = 0;
        while (i11 < size2) {
            Object obj2 = arrayList3.get(i11);
            i11++;
            a0 a0Var10 = (a0) obj2;
            if (!a0Var10.h(14)) {
                int i12 = a0Var10.i;
                if (i12 != -1) {
                    wcVar.q(i12);
                    wcVar.k(a0Var10.i);
                }
                obtain2.addChild(view, a0Var10.b);
            }
        }
        return obtain2;
    }

    public final AccessibilityEvent d(int i, int i2) {
        AccessibilityEvent obtain = AccessibilityEvent.obtain(i2);
        View view = this.a;
        obtain.setPackageName(view.getContext().getPackageName());
        obtain.setSource(view, i);
        return obtain;
    }

    public final boolean e(MotionEvent motionEvent, boolean z2) {
        a0 i;
        if (this.c.isTouchExplorationEnabled()) {
            HashMap hashMap = this.g;
            if (!hashMap.isEmpty()) {
                a0 i2 = ((a0) hashMap.get(0)).i(new float[]{motionEvent.getX(), motionEvent.getY(), 0.0f, 1.0f}, z2);
                if (i2 == null || i2.i == -1) {
                    if (motionEvent.getAction() == 9 || motionEvent.getAction() == 7) {
                        float x = motionEvent.getX();
                        float y = motionEvent.getY();
                        if (!hashMap.isEmpty() && (i = ((a0) hashMap.get(0)).i(new float[]{x, y, 0.0f, 1.0f}, z2)) != this.o) {
                            if (i != null) {
                                g(i.b, 128);
                            }
                            a0 a0Var = this.o;
                            if (a0Var != null) {
                                g(a0Var.b, 256);
                            }
                            this.o = i;
                        }
                    } else {
                        if (motionEvent.getAction() != 10) {
                            motionEvent.toString();
                            return false;
                        }
                        a0 a0Var2 = this.o;
                        if (a0Var2 != null) {
                            g(a0Var2.b, 256);
                            this.o = null;
                        }
                    }
                    return true;
                }
                if (!z2) {
                    return this.d.onAccessibilityHoverEvent(i2.b, motionEvent);
                }
            }
        }
        return false;
    }

    public final boolean f(a0 a0Var, int i, Bundle bundle, boolean z2) {
        int i2;
        int i3 = bundle.getInt("ACTION_ARGUMENT_MOVEMENT_GRANULARITY_INT");
        boolean z3 = bundle.getBoolean("ACTION_ARGUMENT_EXTEND_SELECTION_BOOLEAN");
        int i4 = a0Var.g;
        int i5 = a0Var.h;
        if (i5 >= 0 && i4 >= 0) {
            if (i3 != 1) {
                if (i3 != 2) {
                    if (i3 != 4) {
                        if (i3 == 8 || i3 == 16) {
                            if (z2) {
                                a0Var.h = a0Var.r.length();
                            } else {
                                a0Var.h = 0;
                            }
                        }
                    } else if (z2 && i5 < a0Var.r.length()) {
                        Matcher matcher = Pattern.compile("(?!^)(\\n)").matcher(a0Var.r.substring(a0Var.h));
                        if (matcher.find()) {
                            a0Var.h = matcher.start(1) + a0Var.h;
                        } else {
                            a0Var.h = a0Var.r.length();
                        }
                    } else if (!z2 && a0Var.h > 0) {
                        Matcher matcher2 = Pattern.compile("(?s:.*)(\\n)").matcher(a0Var.r.substring(0, a0Var.h));
                        if (matcher2.find()) {
                            a0Var.h = matcher2.start(1);
                        } else {
                            a0Var.h = 0;
                        }
                    }
                } else if (z2 && i5 < a0Var.r.length()) {
                    Matcher matcher3 = Pattern.compile("\\p{L}(\\b)").matcher(a0Var.r.substring(a0Var.h));
                    matcher3.find();
                    if (matcher3.find()) {
                        a0Var.h = matcher3.start(1) + a0Var.h;
                    } else {
                        a0Var.h = a0Var.r.length();
                    }
                } else if (!z2 && a0Var.h > 0) {
                    Matcher matcher4 = Pattern.compile("(?s:.*)(\\b)\\p{L}").matcher(a0Var.r.substring(0, a0Var.h));
                    if (matcher4.find()) {
                        a0Var.h = matcher4.start(1);
                    }
                }
            } else if (z2 && i5 < a0Var.r.length()) {
                a0Var.h++;
            } else if (!z2 && (i2 = a0Var.h) > 0) {
                a0Var.h = i2 - 1;
            }
            if (!z3) {
                a0Var.g = a0Var.h;
            }
        }
        if (i4 != a0Var.g || i5 != a0Var.h) {
            String str = a0Var.r;
            if (str == null) {
                str = "";
            }
            AccessibilityEvent d = d(a0Var.b, 8192);
            d.getText().add(str);
            d.setFromIndex(a0Var.g);
            d.setToIndex(a0Var.h);
            d.setItemCount(str.length());
            h(d);
        }
        q0 q0Var = this.b;
        if (i3 == 1) {
            if (z2) {
                t tVar = t.MOVE_CURSOR_FORWARD_BY_CHARACTER;
                if (a0Var.g(tVar)) {
                    q0Var.c(i, tVar, Boolean.valueOf(z3));
                    return true;
                }
            }
            if (!z2) {
                t tVar2 = t.MOVE_CURSOR_BACKWARD_BY_CHARACTER;
                if (a0Var.g(tVar2)) {
                    q0Var.c(i, tVar2, Boolean.valueOf(z3));
                    return true;
                }
            }
        } else if (i3 == 2) {
            if (z2) {
                t tVar3 = t.MOVE_CURSOR_FORWARD_BY_WORD;
                if (a0Var.g(tVar3)) {
                    q0Var.c(i, tVar3, Boolean.valueOf(z3));
                    return true;
                }
            }
            if (!z2) {
                t tVar4 = t.MOVE_CURSOR_BACKWARD_BY_WORD;
                if (a0Var.g(tVar4)) {
                    q0Var.c(i, tVar4, Boolean.valueOf(z3));
                    return true;
                }
            }
        } else if (i3 == 4 || i3 == 8 || i3 == 16) {
            return true;
        }
        return false;
    }

    @Override // android.view.accessibility.AccessibilityNodeProvider
    public final AccessibilityNodeInfo findFocus(int i) {
        if (i == 1) {
            a0 a0Var = this.m;
            if (a0Var != null) {
                return createAccessibilityNodeInfo(a0Var.b);
            }
        } else if (i != 2) {
            return null;
        }
        a0 a0Var2 = this.i;
        if (a0Var2 != null) {
            return createAccessibilityNodeInfo(a0Var2.b);
        }
        Integer num = this.j;
        if (num != null) {
            return createAccessibilityNodeInfo(num.intValue());
        }
        return null;
    }

    public final void g(int i, int i2) {
        if (this.c.isEnabled()) {
            h(d(i, i2));
        }
    }

    public final void h(AccessibilityEvent accessibilityEvent) {
        if (this.c.isEnabled()) {
            View view = this.a;
            view.getParent().requestSendAccessibilityEvent(view, accessibilityEvent);
        }
    }

    public final void i(int i, int i2) {
        AccessibilityEvent d = d(i, 2048);
        d.setContentChangeTypes(i2);
        h(d);
    }

    public final void j(boolean z2) {
        if (this.s == z2) {
            return;
        }
        this.s = z2;
        m(1, z2);
    }

    public final void k() {
        float contrast;
        UiModeManager uiModeManager = (UiModeManager) this.a.getContext().getSystemService("uimode");
        if (uiModeManager == null) {
            m(6, false);
        } else {
            contrast = uiModeManager.getContrast();
            m(6, contrast > 0.0f);
        }
    }

    public final boolean l(a0 a0Var) {
        if (a0Var.j > 1) {
            a0 a0Var2 = this.i;
            a0 a0Var3 = null;
            if (a0Var2 != null) {
                a0 a0Var4 = a0Var2.V;
                while (true) {
                    if (a0Var4 == null) {
                        a0Var4 = null;
                        break;
                    }
                    if (a0Var4 == a0Var) {
                        break;
                    }
                    a0Var4 = a0Var4.V;
                }
                if (a0Var4 != null) {
                    return true;
                }
            }
            a0 a0Var5 = this.i;
            p pVar = new p();
            if (a0Var5 != null) {
                a0 a0Var6 = a0Var5.V;
                while (true) {
                    if (a0Var6 == null) {
                        break;
                    }
                    if (pVar.test(a0Var6)) {
                        a0Var3 = a0Var6;
                        break;
                    }
                    a0Var6 = a0Var6.V;
                }
                if (a0Var3 != null) {
                }
            }
            return true;
        }
        return false;
    }

    public final void m(int i, boolean z2) {
        int i2 = this.k;
        if (z2) {
            this.k = d6.d(i) | i2;
        } else {
            this.k = (~d6.d(i)) & i2;
        }
        ((FlutterJNI) this.b.b).setAccessibilityFeatures(this.k);
    }

    @Override // android.view.accessibility.AccessibilityNodeProvider
    public final boolean performAction(int i, int i2, Bundle bundle) {
        if (i >= 65536) {
            boolean performAction = this.d.performAction(i, i2, bundle);
            if (performAction && i2 == 128) {
                this.j = null;
            }
            return performAction;
        }
        Integer valueOf = Integer.valueOf(i);
        HashMap hashMap = this.g;
        a0 a0Var = (a0) hashMap.get(valueOf);
        if (a0Var != null) {
            t tVar = t.INCREASE;
            t tVar2 = t.DECREASE;
            q0 q0Var = this.b;
            switch (i2) {
                case 16:
                    q0Var.b(i, t.TAP);
                    return true;
                case 32:
                    q0Var.b(i, t.LONG_PRESS);
                    return true;
                case 64:
                    if (this.i == null) {
                        this.a.invalidate();
                    }
                    this.i = a0Var;
                    q0Var.b(i, t.DID_GAIN_ACCESSIBILITY_FOCUS);
                    HashMap hashMap2 = new HashMap();
                    hashMap2.put("type", "didGainFocus");
                    hashMap2.put("nodeId", Integer.valueOf(a0Var.b));
                    ((q0) q0Var.a).j(hashMap2, null);
                    g(i, 32768);
                    if (!a0Var.g(tVar) && !a0Var.g(tVar2)) {
                        return true;
                    }
                    g(i, 4);
                    return true;
                case 128:
                    a0 a0Var2 = this.i;
                    if (a0Var2 != null && a0Var2.b == i) {
                        this.i = null;
                    }
                    Integer num = this.j;
                    if (num != null && num.intValue() == i) {
                        this.j = null;
                    }
                    q0Var.b(i, t.DID_LOSE_ACCESSIBILITY_FOCUS);
                    g(i, 65536);
                    return true;
                case 256:
                    return f(a0Var, i, bundle, true);
                case 512:
                    return f(a0Var, i, bundle, false);
                case 4096:
                    t tVar3 = t.SCROLL_UP;
                    if (a0Var.g(tVar3)) {
                        q0Var.b(i, tVar3);
                        return true;
                    }
                    t tVar4 = t.SCROLL_LEFT;
                    if (a0Var.g(tVar4)) {
                        q0Var.b(i, tVar4);
                        return true;
                    }
                    if (a0Var.g(tVar)) {
                        a0Var.r = a0Var.t;
                        a0Var.s = a0Var.u;
                        g(i, 4);
                        q0Var.b(i, tVar);
                        return true;
                    }
                    break;
                case 8192:
                    t tVar5 = t.SCROLL_DOWN;
                    if (a0Var.g(tVar5)) {
                        q0Var.b(i, tVar5);
                        return true;
                    }
                    t tVar6 = t.SCROLL_RIGHT;
                    if (a0Var.g(tVar6)) {
                        q0Var.b(i, tVar6);
                        return true;
                    }
                    if (a0Var.g(tVar2)) {
                        a0Var.r = a0Var.v;
                        a0Var.s = a0Var.w;
                        g(i, 4);
                        q0Var.b(i, tVar2);
                        return true;
                    }
                    break;
                case 16384:
                    q0Var.b(i, t.COPY);
                    return true;
                case 32768:
                    q0Var.b(i, t.PASTE);
                    return true;
                case 65536:
                    q0Var.b(i, t.CUT);
                    return true;
                case 131072:
                    HashMap hashMap3 = new HashMap();
                    if (bundle != null && bundle.containsKey("ACTION_ARGUMENT_SELECTION_START_INT") && bundle.containsKey("ACTION_ARGUMENT_SELECTION_END_INT")) {
                        hashMap3.put("base", Integer.valueOf(bundle.getInt("ACTION_ARGUMENT_SELECTION_START_INT")));
                        hashMap3.put("extent", Integer.valueOf(bundle.getInt("ACTION_ARGUMENT_SELECTION_END_INT")));
                    } else {
                        hashMap3.put("base", Integer.valueOf(a0Var.h));
                        hashMap3.put("extent", Integer.valueOf(a0Var.h));
                    }
                    q0Var.c(i, t.SET_SELECTION, hashMap3);
                    a0 a0Var3 = (a0) hashMap.get(Integer.valueOf(i));
                    a0Var3.g = ((Integer) hashMap3.get("base")).intValue();
                    a0Var3.h = ((Integer) hashMap3.get("extent")).intValue();
                    return true;
                case 262144:
                    q0Var.b(i, t.EXPAND);
                    return true;
                case 524288:
                    q0Var.b(i, t.COLLAPSE);
                    return true;
                case 1048576:
                    q0Var.b(i, t.DISMISS);
                    return true;
                case 2097152:
                    String string = (bundle == null || !bundle.containsKey("ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE")) ? "" : bundle.getString("ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE");
                    q0Var.c(i, t.SET_TEXT, string);
                    a0Var.r = string;
                    a0Var.s = null;
                    return true;
                case R.id.accessibilityActionShowOnScreen:
                    q0Var.b(i, t.SHOW_ON_SCREEN);
                    return true;
                default:
                    x xVar = (x) this.h.get(Integer.valueOf(i2 - z));
                    if (xVar != null) {
                        q0Var.c(i, t.CUSTOM_ACTION, Integer.valueOf(xVar.b));
                        return true;
                    }
                    break;
            }
        }
        return false;
    }
}
