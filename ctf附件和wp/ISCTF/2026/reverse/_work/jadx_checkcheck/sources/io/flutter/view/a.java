package io.flutter.view;

import android.opengl.Matrix;
import android.os.Build;
import android.view.View;
import android.view.accessibility.AccessibilityEvent;
import defpackage.a0;
import defpackage.f7;
import defpackage.wc;
import defpackage.x;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Map;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class a implements f7 {
    public final /* synthetic */ b a;

    public a(b bVar) {
        this.a = bVar;
    }

    public final void a(ByteBuffer byteBuffer, String[] strArr, ByteBuffer[] byteBufferArr) {
        int i;
        a0 a0Var;
        int i2;
        int i3;
        a0 a0Var2;
        String str;
        float f;
        float f2;
        Integer num;
        byteBuffer.order(ByteOrder.LITTLE_ENDIAN);
        for (ByteBuffer byteBuffer2 : byteBufferArr) {
            byteBuffer2.order(ByteOrder.LITTLE_ENDIAN);
        }
        b bVar = this.a;
        HashMap hashMap = bVar.g;
        wc wcVar = bVar.e;
        ArrayList arrayList = bVar.p;
        ArrayList arrayList2 = new ArrayList();
        while (true) {
            i = 16;
            if (!byteBuffer.hasRemaining()) {
                break;
            }
            a0 b = bVar.b(byteBuffer.getInt());
            ArrayList arrayList3 = b.X;
            b bVar2 = b.a;
            b.H = true;
            b.N = b.r;
            b.O = b.p;
            b.I = b.c;
            b.J = b.d;
            b.K = b.g;
            b.L = b.h;
            b.M = b.l;
            b.c = byteBuffer.getLong();
            b.d = byteBuffer.getInt();
            b.e = byteBuffer.getInt();
            b.f = byteBuffer.getInt();
            b.g = byteBuffer.getInt();
            b.h = byteBuffer.getInt();
            b.i = byteBuffer.getInt();
            b.j = byteBuffer.getInt();
            b.k = byteBuffer.getInt();
            byteBuffer.getInt();
            b.l = byteBuffer.getFloat();
            b.m = byteBuffer.getFloat();
            b.n = byteBuffer.getFloat();
            b.E = byteBuffer.getInt();
            b.o = b.c(byteBuffer, strArr);
            b.p = b.c(byteBuffer, strArr);
            b.q = a0.d(byteBuffer, byteBufferArr);
            b.r = b.c(byteBuffer, strArr);
            b.s = a0.d(byteBuffer, byteBufferArr);
            b.t = b.c(byteBuffer, strArr);
            b.u = a0.d(byteBuffer, byteBufferArr);
            b.v = b.c(byteBuffer, strArr);
            b.w = a0.d(byteBuffer, byteBufferArr);
            b.x = b.c(byteBuffer, strArr);
            b.y = a0.d(byteBuffer, byteBufferArr);
            b.z = b.c(byteBuffer, strArr);
            b.A = b.c(byteBuffer, strArr);
            b.B = b.c(byteBuffer, strArr);
            b.C = b.c(byteBuffer, strArr);
            b.D = b.c(byteBuffer, strArr);
            b.F = byteBuffer.getInt();
            byteBuffer.getInt();
            b.P = byteBuffer.getFloat();
            b.Q = byteBuffer.getFloat();
            b.R = byteBuffer.getFloat();
            b.S = byteBuffer.getFloat();
            float[] fArr = b.T;
            if (fArr == null) {
                fArr = new float[16];
            }
            for (int i4 = 0; i4 < 16; i4++) {
                fArr[i4] = byteBuffer.getFloat();
            }
            b.T = fArr;
            float[] fArr2 = b.U;
            if (fArr2 == null) {
                fArr2 = new float[16];
            }
            for (int i5 = 0; i5 < 16; i5++) {
                fArr2[i5] = byteBuffer.getFloat();
            }
            b.U = fArr2;
            b.b0 = true;
            b.d0 = true;
            int i6 = byteBuffer.getInt();
            ArrayList arrayList4 = b.W;
            arrayList4.clear();
            for (int i7 = 0; i7 < i6; i7++) {
                a0 b2 = bVar2.b(byteBuffer.getInt());
                b2.V = b;
                arrayList4.add(b2);
            }
            int i8 = byteBuffer.getInt();
            arrayList3.clear();
            for (int i9 = 0; i9 < i8; i9++) {
                a0 b3 = bVar2.b(byteBuffer.getInt());
                b3.V = b;
                arrayList3.add(b3);
            }
            int i10 = byteBuffer.getInt();
            if (i10 == 0) {
                b.Y = null;
            } else {
                ArrayList arrayList5 = b.Y;
                if (arrayList5 == null) {
                    b.Y = new ArrayList(i10);
                } else {
                    arrayList5.clear();
                }
                for (int i11 = 0; i11 < i10; i11++) {
                    x a = bVar2.a(byteBuffer.getInt());
                    int i12 = a.c;
                    if (i12 == 1) {
                        b.Z = a;
                    } else if (i12 == 2) {
                        b.a0 = a;
                    } else {
                        b.Y.add(a);
                    }
                    b.Y.add(a);
                }
            }
            if (!b.h(14)) {
                if (b.h(6)) {
                    bVar.m = b;
                }
                if (b.H) {
                    arrayList2.add(b);
                }
                int i13 = b.i;
                if (i13 != -1 && !wcVar.k(i13)) {
                    wcVar.q(b.i);
                }
            }
        }
        HashSet hashSet = new HashSet();
        a0 a0Var3 = (a0) hashMap.get(0);
        ArrayList arrayList6 = new ArrayList();
        if (a0Var3 != null) {
            float[] fArr3 = new float[16];
            Matrix.setIdentityM(fArr3, 0);
            a0Var3.l(fArr3, hashSet, false, false);
            a0Var3.a(arrayList6);
        }
        int size = arrayList6.size();
        a0 a0Var4 = null;
        int i14 = 0;
        while (i14 < size) {
            Object obj = arrayList6.get(i14);
            i14++;
            a0 a0Var5 = (a0) obj;
            if (!arrayList.contains(Integer.valueOf(a0Var5.b))) {
                a0Var4 = a0Var5;
            }
        }
        if (a0Var4 == null && !arrayList6.isEmpty()) {
            a0Var4 = (a0) arrayList6.get(arrayList6.size() - 1);
        }
        int i15 = 28;
        if (a0Var4 != null && (a0Var4.b != bVar.q || arrayList6.size() != arrayList.size())) {
            bVar.q = a0Var4.b;
            String c = a0Var4.c();
            if (c == null) {
                c = " ";
            }
            if (Build.VERSION.SDK_INT >= 28) {
                bVar.a.setAccessibilityPaneTitle(c);
            } else {
                AccessibilityEvent d = bVar.d(a0Var4.b, 32);
                d.getText().add(c);
                bVar.h(d);
            }
        }
        arrayList.clear();
        int size2 = arrayList6.size();
        int i16 = 0;
        while (i16 < size2) {
            Object obj2 = arrayList6.get(i16);
            i16++;
            arrayList.add(Integer.valueOf(((a0) obj2).b));
        }
        Iterator it = hashMap.entrySet().iterator();
        while (it.hasNext()) {
            a0 a0Var6 = (a0) ((Map.Entry) it.next()).getValue();
            if (!hashSet.contains(a0Var6)) {
                a0Var6.V = null;
                if (a0Var6.i != -1 && (num = bVar.j) != null) {
                    View platformViewOfNode = bVar.d.platformViewOfNode(num.intValue());
                    wcVar.q(a0Var6.i);
                    if (platformViewOfNode == null) {
                        bVar.g(bVar.j.intValue(), 65536);
                        bVar.j = null;
                    }
                }
                int i17 = a0Var6.i;
                if (i17 != -1) {
                    wcVar.q(i17);
                }
                a0 a0Var7 = bVar.i;
                if (a0Var7 == a0Var6) {
                    bVar.g(a0Var7.b, 65536);
                    bVar.i = null;
                }
                if (bVar.m == a0Var6) {
                    bVar.m = null;
                }
                if (bVar.o == a0Var6) {
                    bVar.o = null;
                }
                it.remove();
            }
        }
        int i18 = 0;
        bVar.i(0, 1);
        int size3 = arrayList2.size();
        int i19 = 0;
        while (i19 < size3) {
            Object obj3 = arrayList2.get(i19);
            i19++;
            a0 a0Var8 = (a0) obj3;
            if (!Float.isNaN(a0Var8.l) && !Float.isNaN(a0Var8.M) && a0Var8.M != a0Var8.l) {
                AccessibilityEvent d2 = bVar.d(a0Var8.b, 4096);
                float f3 = a0Var8.l;
                float f4 = a0Var8.m;
                if (Float.isInfinite(f4)) {
                    if (f3 > 70000.0f) {
                        f3 = 70000.0f;
                    }
                    f4 = 100000.0f;
                }
                if (Float.isInfinite(a0Var8.n)) {
                    f = f4 + 100000.0f;
                    if (f3 < -70000.0f) {
                        f3 = -70000.0f;
                    }
                    f2 = f3 + 100000.0f;
                } else {
                    float f5 = a0Var8.n;
                    f = f4 - f5;
                    f2 = f3 - f5;
                }
                int i20 = a0Var8.J;
                if ((i20 & 16) != 0 || (i20 & 32) != 0) {
                    d2.setScrollY((int) f2);
                    d2.setMaxScrollY((int) f);
                } else if ((i20 & 4) != 0 || (i20 & 8) != 0) {
                    d2.setScrollX((int) f2);
                    d2.setMaxScrollX((int) f);
                }
                int i21 = a0Var8.j;
                if (i21 > 0) {
                    d2.setItemCount(i21);
                    d2.setFromIndex(a0Var8.k);
                    ArrayList arrayList7 = a0Var8.X;
                    int size4 = arrayList7.size();
                    int i22 = i18;
                    int i23 = i22;
                    while (i23 < size4) {
                        Object obj4 = arrayList7.get(i23);
                        i23++;
                        if (!((a0) obj4).h(14)) {
                            i22++;
                        }
                    }
                    d2.setToIndex((a0Var8.k + i22) - 1);
                }
                bVar.h(d2);
            }
            if (a0Var8.h(i) && (((str = a0Var8.p) != null || a0Var8.O != null) && (str == null || !str.equals(a0Var8.O)))) {
                bVar.i(a0Var8.b, 1);
            }
            if (Build.VERSION.SDK_INT >= 36) {
                if (a0Var8.H && (a0Var8.h(2) != a0Var8.f(2) || a0Var8.h(26) != a0Var8.f(26) || a0Var8.h(18) != a0Var8.f(18))) {
                    bVar.i(a0Var8.b, 8192);
                }
                if (a0Var8.H && (a0Var8.h(i15) != a0Var8.f(i15) || a0Var8.h(27) != a0Var8.f(27))) {
                    bVar.i(a0Var8.b, 16384);
                }
            }
            a0 a0Var9 = bVar.i;
            if (a0Var9 != null && a0Var9.b == a0Var8.b && !a0Var8.f(3) && a0Var8.h(3)) {
                AccessibilityEvent d3 = bVar.d(a0Var8.b, 4);
                d3.getText().add(a0Var8.p);
                bVar.h(d3);
            }
            a0 a0Var10 = bVar.m;
            if (a0Var10 != null && (i2 = a0Var10.b) == (i3 = a0Var8.b) && ((a0Var2 = bVar.n) == null || a0Var2.b != i2)) {
                bVar.n = a0Var10;
                bVar.h(bVar.d(i3, 8));
            } else if (a0Var10 == null) {
                bVar.n = null;
            }
            a0 a0Var11 = bVar.m;
            if (a0Var11 != null && a0Var11.b == a0Var8.b && a0Var8.f(5) && a0Var8.h(5) && ((a0Var = bVar.i) == null || a0Var.b == bVar.m.b)) {
                String str2 = a0Var8.N;
                if (str2 == null) {
                    str2 = "";
                }
                String str3 = a0Var8.r;
                String str4 = str3 != null ? str3 : "";
                AccessibilityEvent d4 = bVar.d(a0Var8.b, i);
                d4.setBeforeText(str2);
                d4.getText().add(str4);
                int i24 = 0;
                while (i24 < str2.length() && i24 < str4.length() && str2.charAt(i24) == str4.charAt(i24)) {
                    i24++;
                }
                if (i24 < str2.length() || i24 < str4.length()) {
                    d4.setFromIndex(i24);
                    int length = str2.length() - 1;
                    int length2 = str4.length() - 1;
                    while (length >= i24 && length2 >= i24 && str2.charAt(length) == str4.charAt(length2)) {
                        length--;
                        length2--;
                    }
                    d4.setRemovedCount((length - i24) + 1);
                    d4.setAddedCount((length2 - i24) + 1);
                } else {
                    d4 = null;
                }
                if (d4 != null) {
                    bVar.h(d4);
                }
                if (a0Var8.K != a0Var8.g || a0Var8.L != a0Var8.h) {
                    AccessibilityEvent d5 = bVar.d(a0Var8.b, 8192);
                    d5.getText().add(str4);
                    d5.setFromIndex(a0Var8.g);
                    d5.setToIndex(a0Var8.h);
                    d5.setItemCount(str4.length());
                    bVar.h(d5);
                }
            }
            i15 = 28;
            i18 = 0;
            i = 16;
        }
    }
}
