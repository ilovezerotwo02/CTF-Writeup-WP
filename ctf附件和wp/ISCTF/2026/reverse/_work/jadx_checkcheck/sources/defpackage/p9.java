package defpackage;

import android.app.Activity;
import android.content.Context;
import android.content.ContextWrapper;
import android.graphics.Point;
import android.graphics.Rect;
import android.os.Build;
import android.util.Log;
import android.view.Display;
import android.view.WindowManager;
import android.view.WindowMetrics;
import io.flutter.plugins.GeneratedPluginRegistrant;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.FileInputStream;
import java.io.InputStream;
import java.lang.reflect.Array;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.BitSet;
import java.util.Collection;
import java.util.Iterator;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.Deflater;
import java.util.zip.DeflaterOutputStream;
import org.json.JSONArray;
import org.json.JSONObject;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class p9 {
    public static final b8 a = new b8("RESUME_TOKEN", 3);
    public static final int[] b = new int[0];
    public static final Object[] c = new Object[0];
    public static final b8 d = new b8("CONDITION_FALSE", 3);
    public static final byte[] e = {112, 114, 111, 0};
    public static final byte[] f = {112, 114, 109, 0};
    public static final b8 g = new b8("NO_THREAD_ELEMENTS", 3);

    public static final Object A(m3 m3Var, Object obj) {
        if (obj == null) {
            obj = y(m3Var);
        }
        if (obj == 0) {
            return g;
        }
        if (obj instanceof Integer) {
            return m3Var.i(new ah(((Number) obj).intValue(), m3Var), n3.i);
        }
        o.a();
        return null;
    }

    public static final void B(h3 h3Var, m3 m3Var) {
        if ((h3Var instanceof w3) && m3Var.a(fh.c) != null) {
            w3 w3Var = (w3) h3Var;
            do {
                w3Var = w3Var.b();
            } while (w3Var != null);
        }
    }

    public static Object C(Object obj) {
        if (obj == null) {
            return JSONObject.NULL;
        }
        if (obj instanceof JSONArray) {
            return obj;
        }
        if (obj instanceof JSONObject) {
            return obj;
        }
        if (obj.equals(JSONObject.NULL)) {
            return obj;
        }
        if (obj instanceof Collection) {
            JSONArray jSONArray = new JSONArray();
            Iterator it = ((Collection) obj).iterator();
            while (it.hasNext()) {
                jSONArray.put(C(it.next()));
            }
            return jSONArray;
        }
        if (obj.getClass().isArray()) {
            JSONArray jSONArray2 = new JSONArray();
            int length = Array.getLength(obj);
            for (int i = 0; i < length; i++) {
                jSONArray2.put(C(Array.get(obj, i)));
            }
            return jSONArray2;
        }
        if (obj instanceof Map) {
            JSONObject jSONObject = new JSONObject();
            for (Map.Entry entry : ((Map) obj).entrySet()) {
                jSONObject.put((String) entry.getKey(), C(entry.getValue()));
            }
            return jSONObject;
        }
        if ((obj instanceof Boolean) || (obj instanceof Byte) || (obj instanceof Character) || (obj instanceof Double) || (obj instanceof Float) || (obj instanceof Integer) || (obj instanceof Long) || (obj instanceof Short)) {
            return obj;
        }
        if (obj instanceof String) {
            return obj;
        }
        if (obj.getClass().getPackage().getName().startsWith("java.")) {
            return obj.toString();
        }
        return null;
    }

    public static void D(ByteArrayOutputStream byteArrayOutputStream, q4 q4Var, String str) {
        Charset charset = StandardCharsets.UTF_8;
        H(byteArrayOutputStream, str.getBytes(charset).length);
        H(byteArrayOutputStream, q4Var.e);
        G(byteArrayOutputStream, q4Var.f, 4);
        G(byteArrayOutputStream, q4Var.c, 4);
        G(byteArrayOutputStream, q4Var.g, 4);
        byteArrayOutputStream.write(str.getBytes(charset));
    }

    public static void E(ByteArrayOutputStream byteArrayOutputStream, q4 q4Var) {
        byte[] bArr = new byte[(((q4Var.g * 2) + 7) & (-8)) / 8];
        for (Map.Entry entry : q4Var.i.entrySet()) {
            int intValue = ((Integer) entry.getKey()).intValue();
            int intValue2 = ((Integer) entry.getValue()).intValue();
            if ((intValue2 & 2) != 0) {
                int i = intValue / 8;
                bArr[i] = (byte) (bArr[i] | (1 << (intValue % 8)));
            }
            if ((intValue2 & 4) != 0) {
                int i2 = intValue + q4Var.g;
                int i3 = i2 / 8;
                bArr[i3] = (byte) ((1 << (i2 % 8)) | bArr[i3]);
            }
        }
        byteArrayOutputStream.write(bArr);
    }

    public static void F(ByteArrayOutputStream byteArrayOutputStream, q4 q4Var) {
        int i = 0;
        for (Map.Entry entry : q4Var.i.entrySet()) {
            int intValue = ((Integer) entry.getKey()).intValue();
            if ((((Integer) entry.getValue()).intValue() & 1) != 0) {
                H(byteArrayOutputStream, intValue - i);
                H(byteArrayOutputStream, 0);
                i = intValue;
            }
        }
    }

    public static void G(ByteArrayOutputStream byteArrayOutputStream, long j, int i) {
        byte[] bArr = new byte[i];
        for (int i2 = 0; i2 < i; i2++) {
            bArr[i2] = (byte) ((j >> (i2 * 8)) & 255);
        }
        byteArrayOutputStream.write(bArr);
    }

    public static void H(ByteArrayOutputStream byteArrayOutputStream, int i) {
        G(byteArrayOutputStream, i, 2);
    }

    public static boolean a(Object obj, Object obj2) {
        return obj == null ? obj2 == null : obj.equals(obj2);
    }

    /* JADX WARN: Removed duplicated region for block: B:18:0x0030  */
    /* JADX WARN: Removed duplicated region for block: B:9:0x0020  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static final java.lang.Object b(defpackage.id r4, defpackage.ai r5, defpackage.i3 r6) {
        /*
            boolean r0 = r6 instanceof defpackage.gd
            if (r0 == 0) goto L13
            r0 = r6
            gd r0 = (defpackage.gd) r0
            int r1 = r0.h
            r2 = -2147483648(0xffffffff80000000, float:-0.0)
            r3 = r1 & r2
            if (r3 == 0) goto L13
            int r1 = r1 - r2
            r0.h = r1
            goto L18
        L13:
            gd r0 = new gd
            r0.<init>(r6)
        L18:
            java.lang.Object r6 = r0.g
            int r1 = r0.h
            r2 = 0
            r3 = 1
            if (r1 == 0) goto L30
            if (r1 != r3) goto L2a
            ai r5 = r0.f
            defpackage.zi.r(r6)     // Catch: java.lang.Throwable -> L28
            goto L61
        L28:
            r4 = move-exception
            goto L67
        L2a:
            java.lang.String r4 = "call to 'resume' before 'invoke' with coroutine"
            defpackage.o.b(r4)
            return r2
        L30:
            defpackage.zi.r(r6)
            m3 r6 = r0.d
            r6.getClass()
            n0 r1 = defpackage.n0.j
            k3 r6 = r6.a(r1)
            if (r6 != r4) goto L6b
            r0.f = r5     // Catch: java.lang.Throwable -> L28
            r0.h = r3     // Catch: java.lang.Throwable -> L28
            s1 r6 = new s1     // Catch: java.lang.Throwable -> L28
            h3 r0 = defpackage.g4.e(r0)     // Catch: java.lang.Throwable -> L28
            r6.<init>(r0, r3)     // Catch: java.lang.Throwable -> L28
            r6.q()     // Catch: java.lang.Throwable -> L28
            hd r0 = new hd     // Catch: java.lang.Throwable -> L28
            r0.<init>(r6)     // Catch: java.lang.Throwable -> L28
            r4.N(r0)     // Catch: java.lang.Throwable -> L28
            java.lang.Object r4 = r6.p()     // Catch: java.lang.Throwable -> L28
            v3 r6 = defpackage.v3.c
            if (r4 != r6) goto L61
            return r6
        L61:
            r5.a()
            gh r4 = defpackage.gh.a
            return r4
        L67:
            r5.a()
            throw r4
        L6b:
            java.lang.String r4 = "awaitClose() can only be invoked from the producer context"
            defpackage.o.b(r4)
            return r2
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.p9.b(id, ai, i3):java.lang.Object");
    }

    public static void c(Context context, q6 q6Var) {
        Rect rect;
        mi b2;
        WindowMetrics maximumWindowMetrics;
        Activity g2 = g(context);
        if (g2 != null) {
            ui.a.getClass();
            int i = vi.b;
            int i2 = Build.VERSION.SDK_INT;
            if (i2 >= 30) {
                maximumWindowMetrics = ((WindowManager) g2.getSystemService(WindowManager.class)).getMaximumWindowMetrics();
                rect = maximumWindowMetrics.getBounds();
                rect.getClass();
            } else {
                Object systemService = g2.getSystemService("window");
                systemService.getClass();
                Display defaultDisplay = ((WindowManager) systemService).getDefaultDisplay();
                defaultDisplay.getClass();
                Point point = new Point();
                defaultDisplay.getRealSize(point);
                rect = new Rect(0, 0, point.x, point.y);
            }
            if (i2 < 30) {
                b2 = (i2 >= 30 ? new di() : i2 >= 29 ? new ci() : new bi()).b();
                b2.getClass();
            } else {
                if (i2 < 30) {
                    throw new Exception("Incompatible SDK version");
                }
                b2 = f3.a.a(g2);
            }
            int i3 = rect.left;
            int i4 = rect.top;
            int i5 = rect.right;
            int i6 = rect.bottom;
            if (i3 > i5) {
                o.h("Left must be less than or equal to right, left: ", i3, ", right: ", i5);
            } else if (i4 > i6) {
                o.h("top must be less than or equal to bottom, top: ", i4, ", bottom: ", i6);
            } else {
                b2.getClass();
                q6Var.a.updateDisplayMetrics(0, new Rect(i3, i4, i5, i6).width(), new Rect(i3, i4, i5, i6).height(), context.getResources().getDisplayMetrics().density);
            }
        }
    }

    public static byte[] d(byte[] bArr) {
        Deflater deflater = new Deflater(1);
        ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
        try {
            DeflaterOutputStream deflaterOutputStream = new DeflaterOutputStream(byteArrayOutputStream, deflater);
            try {
                deflaterOutputStream.write(bArr);
                deflaterOutputStream.close();
                deflater.end();
                return byteArrayOutputStream.toByteArray();
            } finally {
            }
        } catch (Throwable th) {
            deflater.end();
            throw th;
        }
    }

    public static byte[] e(q4[] q4VarArr, byte[] bArr) {
        int i = 0;
        for (q4 q4Var : q4VarArr) {
            i += ((((q4Var.g * 2) + 7) & (-8)) / 8) + (q4Var.e * 2) + f(q4Var.a, q4Var.b, bArr).getBytes(StandardCharsets.UTF_8).length + 16 + q4Var.f;
        }
        ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream(i);
        if (Arrays.equals(bArr, dh.h)) {
            for (q4 q4Var2 : q4VarArr) {
                D(byteArrayOutputStream, q4Var2, f(q4Var2.a, q4Var2.b, bArr));
                F(byteArrayOutputStream, q4Var2);
                int[] iArr = q4Var2.h;
                int length = iArr.length;
                int i2 = 0;
                int i3 = 0;
                while (i2 < length) {
                    int i4 = iArr[i2];
                    H(byteArrayOutputStream, i4 - i3);
                    i2++;
                    i3 = i4;
                }
                E(byteArrayOutputStream, q4Var2);
            }
        } else {
            for (q4 q4Var3 : q4VarArr) {
                D(byteArrayOutputStream, q4Var3, f(q4Var3.a, q4Var3.b, bArr));
            }
            for (q4 q4Var4 : q4VarArr) {
                F(byteArrayOutputStream, q4Var4);
                int[] iArr2 = q4Var4.h;
                int length2 = iArr2.length;
                int i5 = 0;
                int i6 = 0;
                while (i5 < length2) {
                    int i7 = iArr2[i5];
                    H(byteArrayOutputStream, i7 - i6);
                    i5++;
                    i6 = i7;
                }
                E(byteArrayOutputStream, q4Var4);
            }
        }
        if (byteArrayOutputStream.size() == i) {
            return byteArrayOutputStream.toByteArray();
        }
        throw new IllegalStateException("The bytes saved do not match expectation. actual=" + byteArrayOutputStream.size() + " expected=" + i);
    }

    public static String f(String str, String str2, byte[] bArr) {
        byte[] bArr2 = dh.i;
        byte[] bArr3 = dh.j;
        String str3 = (Arrays.equals(bArr, bArr3) || Arrays.equals(bArr, bArr2)) ? ":" : "!";
        if (str.length() <= 0) {
            if ("!".equals(str3)) {
                return str2.replace(":", "!");
            }
            if (":".equals(str3)) {
                return str2.replace("!", ":");
            }
        } else {
            if (str2.equals("classes.dex")) {
                return str;
            }
            if (str2.contains("!") || str2.contains(":")) {
                if ("!".equals(str3)) {
                    return str2.replace(":", "!");
                }
                if (":".equals(str3)) {
                    return str2.replace("!", ":");
                }
            } else if (!str2.endsWith(".apk")) {
                StringBuilder sb = new StringBuilder();
                sb.append(str);
                sb.append((Arrays.equals(bArr, bArr3) || Arrays.equals(bArr, bArr2)) ? ":" : "!");
                sb.append(str2);
                return sb.toString();
            }
        }
        return str2;
    }

    public static Activity g(Context context) {
        if (context == null) {
            return null;
        }
        if (context instanceof Activity) {
            return (Activity) context;
        }
        if (context instanceof ContextWrapper) {
            return g(((ContextWrapper) context).getBaseContext());
        }
        return null;
    }

    public static final ne h(Object obj) {
        if (obj != g4.d) {
            obj.getClass();
            return (ne) obj;
        }
        o.b("Does not contain segment");
        return null;
    }

    public static final boolean i(Object obj) {
        return obj == g4.d;
    }

    public static final m3 j(u3 u3Var, m3 m3Var) {
        m3 j;
        m3 e2 = u3Var.e();
        Boolean bool = Boolean.FALSE;
        n3 n3Var = n3.f;
        boolean booleanValue = ((Boolean) e2.i(bool, n3Var)).booleanValue();
        boolean booleanValue2 = ((Boolean) m3Var.i(bool, n3Var)).booleanValue();
        if (booleanValue || booleanValue2) {
            n3 n3Var2 = new n3(2, 5);
            b5 b5Var = b5.c;
            m3 m3Var2 = (m3) e2.i(b5Var, n3Var2);
            Object obj = m3Var;
            if (booleanValue2) {
                obj = m3Var.i(b5Var, n3.e);
            }
            j = m3Var2.j((m3) obj);
        } else {
            j = e2.j(m3Var);
        }
        k4 k4Var = u4.a;
        return (j == k4Var || j.a(n0.e) != null) ? j : j.j(k4Var);
    }

    public static byte[] k(InputStream inputStream, int i) {
        byte[] bArr = new byte[i];
        int i2 = 0;
        while (i2 < i) {
            int read = inputStream.read(bArr, i2, i - i2);
            if (read < 0) {
                throw new IllegalStateException("Not enough bytes to read: " + i);
            }
            i2 += read;
        }
        return bArr;
    }

    public static int[] l(ByteArrayInputStream byteArrayInputStream, int i) {
        int[] iArr = new int[i];
        int i2 = 0;
        for (int i3 = 0; i3 < i; i3++) {
            i2 += (int) r(byteArrayInputStream, 2);
            iArr[i3] = i2;
        }
        return iArr;
    }

    /* JADX WARN: Code restructure failed: missing block: B:27:0x005d, code lost:
    
        if (r0.finished() == false) goto L27;
     */
    /* JADX WARN: Code restructure failed: missing block: B:29:0x0062, code lost:
    
        return r1;
     */
    /* JADX WARN: Code restructure failed: missing block: B:31:0x006a, code lost:
    
        throw new java.lang.IllegalStateException("Inflater did not finish");
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static byte[] m(java.io.FileInputStream r8, int r9, int r10) {
        /*
            java.util.zip.Inflater r0 = new java.util.zip.Inflater
            r0.<init>()
            byte[] r1 = new byte[r10]     // Catch: java.lang.Throwable -> L2e
            r2 = 2048(0x800, float:2.87E-42)
            byte[] r2 = new byte[r2]     // Catch: java.lang.Throwable -> L2e
            r3 = 0
            r4 = r3
            r5 = r4
        Le:
            boolean r6 = r0.finished()     // Catch: java.lang.Throwable -> L2e
            if (r6 != 0) goto L57
            boolean r6 = r0.needsDictionary()     // Catch: java.lang.Throwable -> L2e
            if (r6 != 0) goto L57
            if (r4 >= r9) goto L57
            int r6 = r8.read(r2)     // Catch: java.lang.Throwable -> L2e
            if (r6 < 0) goto L3b
            r0.setInput(r2, r3, r6)     // Catch: java.lang.Throwable -> L2e
            int r7 = r10 - r5
            int r7 = r0.inflate(r1, r5, r7)     // Catch: java.lang.Throwable -> L2e java.util.zip.DataFormatException -> L30
            int r5 = r5 + r7
            int r4 = r4 + r6
            goto Le
        L2e:
            r8 = move-exception
            goto L8a
        L30:
            r8 = move-exception
            java.lang.String r8 = r8.getMessage()     // Catch: java.lang.Throwable -> L2e
            java.lang.IllegalStateException r9 = new java.lang.IllegalStateException     // Catch: java.lang.Throwable -> L2e
            r9.<init>(r8)     // Catch: java.lang.Throwable -> L2e
            throw r9     // Catch: java.lang.Throwable -> L2e
        L3b:
            java.lang.StringBuilder r8 = new java.lang.StringBuilder     // Catch: java.lang.Throwable -> L2e
            r8.<init>()     // Catch: java.lang.Throwable -> L2e
            java.lang.String r10 = "Invalid zip data. Stream ended after $totalBytesRead bytes. Expected "
            r8.append(r10)     // Catch: java.lang.Throwable -> L2e
            r8.append(r9)     // Catch: java.lang.Throwable -> L2e
            java.lang.String r9 = " bytes"
            r8.append(r9)     // Catch: java.lang.Throwable -> L2e
            java.lang.String r8 = r8.toString()     // Catch: java.lang.Throwable -> L2e
            java.lang.IllegalStateException r9 = new java.lang.IllegalStateException     // Catch: java.lang.Throwable -> L2e
            r9.<init>(r8)     // Catch: java.lang.Throwable -> L2e
            throw r9     // Catch: java.lang.Throwable -> L2e
        L57:
            if (r4 != r9) goto L6b
            boolean r8 = r0.finished()     // Catch: java.lang.Throwable -> L2e
            if (r8 == 0) goto L63
            r0.end()
            return r1
        L63:
            java.lang.String r8 = "Inflater did not finish"
            java.lang.IllegalStateException r9 = new java.lang.IllegalStateException     // Catch: java.lang.Throwable -> L2e
            r9.<init>(r8)     // Catch: java.lang.Throwable -> L2e
            throw r9     // Catch: java.lang.Throwable -> L2e
        L6b:
            java.lang.StringBuilder r8 = new java.lang.StringBuilder     // Catch: java.lang.Throwable -> L2e
            r8.<init>()     // Catch: java.lang.Throwable -> L2e
            java.lang.String r10 = "Didn't read enough bytes during decompression. expected="
            r8.append(r10)     // Catch: java.lang.Throwable -> L2e
            r8.append(r9)     // Catch: java.lang.Throwable -> L2e
            java.lang.String r9 = " actual="
            r8.append(r9)     // Catch: java.lang.Throwable -> L2e
            r8.append(r4)     // Catch: java.lang.Throwable -> L2e
            java.lang.String r8 = r8.toString()     // Catch: java.lang.Throwable -> L2e
            java.lang.IllegalStateException r9 = new java.lang.IllegalStateException     // Catch: java.lang.Throwable -> L2e
            r9.<init>(r8)     // Catch: java.lang.Throwable -> L2e
            throw r9     // Catch: java.lang.Throwable -> L2e
        L8a:
            r0.end()
            throw r8
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.p9.m(java.io.FileInputStream, int, int):byte[]");
    }

    public static q4[] n(FileInputStream fileInputStream, byte[] bArr, byte[] bArr2, q4[] q4VarArr) {
        byte[] bArr3 = dh.k;
        if (!Arrays.equals(bArr, bArr3)) {
            if (!Arrays.equals(bArr, dh.l)) {
                o.b("Unsupported meta version");
                return null;
            }
            int r = (int) r(fileInputStream, 2);
            byte[] m = m(fileInputStream, (int) r(fileInputStream, 4), (int) r(fileInputStream, 4));
            if (fileInputStream.read() > 0) {
                o.b("Content found after the end of file");
                return null;
            }
            ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(m);
            try {
                q4[] p = p(byteArrayInputStream, bArr2, r, q4VarArr);
                byteArrayInputStream.close();
                return p;
            } catch (Throwable th) {
                try {
                    byteArrayInputStream.close();
                } catch (Throwable th2) {
                    th.addSuppressed(th2);
                }
                throw th;
            }
        }
        if (Arrays.equals(dh.f, bArr2)) {
            o.b("Requires new Baseline Profile Metadata. Please rebuild the APK with Android Gradle Plugin 7.2 Canary 7 or higher");
            return null;
        }
        if (!Arrays.equals(bArr, bArr3)) {
            o.b("Unsupported meta version");
            return null;
        }
        int r2 = (int) r(fileInputStream, 1);
        byte[] m2 = m(fileInputStream, (int) r(fileInputStream, 4), (int) r(fileInputStream, 4));
        if (fileInputStream.read() > 0) {
            o.b("Content found after the end of file");
            return null;
        }
        ByteArrayInputStream byteArrayInputStream2 = new ByteArrayInputStream(m2);
        try {
            q4[] o = o(byteArrayInputStream2, r2, q4VarArr);
            byteArrayInputStream2.close();
            return o;
        } catch (Throwable th3) {
            try {
                byteArrayInputStream2.close();
            } catch (Throwable th4) {
                th3.addSuppressed(th4);
            }
            throw th3;
        }
    }

    public static q4[] o(ByteArrayInputStream byteArrayInputStream, int i, q4[] q4VarArr) {
        if (byteArrayInputStream.available() == 0) {
            return new q4[0];
        }
        if (i != q4VarArr.length) {
            o.b("Mismatched number of dex files found in metadata");
            return null;
        }
        String[] strArr = new String[i];
        int[] iArr = new int[i];
        for (int i2 = 0; i2 < i; i2++) {
            int r = (int) r(byteArrayInputStream, 2);
            iArr[i2] = (int) r(byteArrayInputStream, 2);
            strArr[i2] = new String(k(byteArrayInputStream, r), StandardCharsets.UTF_8);
        }
        for (int i3 = 0; i3 < i; i3++) {
            q4 q4Var = q4VarArr[i3];
            if (!q4Var.b.equals(strArr[i3])) {
                o.b("Order of dexfiles in metadata did not match baseline");
                return null;
            }
            int i4 = iArr[i3];
            q4Var.e = i4;
            q4Var.h = l(byteArrayInputStream, i4);
        }
        return q4VarArr;
    }

    public static q4[] p(ByteArrayInputStream byteArrayInputStream, byte[] bArr, int i, q4[] q4VarArr) {
        q4 q4Var;
        if (byteArrayInputStream.available() == 0) {
            return new q4[0];
        }
        if (i != q4VarArr.length) {
            o.b("Mismatched number of dex files found in metadata");
            return null;
        }
        for (int i2 = 0; i2 < i; i2++) {
            r(byteArrayInputStream, 2);
            String str = new String(k(byteArrayInputStream, (int) r(byteArrayInputStream, 2)), StandardCharsets.UTF_8);
            long r = r(byteArrayInputStream, 4);
            int r2 = (int) r(byteArrayInputStream, 2);
            if (q4VarArr.length > 0) {
                int indexOf = str.indexOf("!");
                if (indexOf < 0) {
                    indexOf = str.indexOf(":");
                }
                String substring = indexOf > 0 ? str.substring(indexOf + 1) : str;
                for (int i3 = 0; i3 < q4VarArr.length; i3++) {
                    if (q4VarArr[i3].b.equals(substring)) {
                        q4Var = q4VarArr[i3];
                        break;
                    }
                }
            }
            q4Var = null;
            if (q4Var == null) {
                o.b("Missing profile key: ".concat(str));
                return null;
            }
            q4Var.d = r;
            int[] l = l(byteArrayInputStream, r2);
            if (Arrays.equals(bArr, dh.j)) {
                q4Var.e = r2;
                q4Var.h = l;
            }
        }
        return q4VarArr;
    }

    public static q4[] q(FileInputStream fileInputStream, byte[] bArr, String str) {
        if (!Arrays.equals(bArr, dh.g)) {
            o.b("Unsupported version");
            return null;
        }
        int r = (int) r(fileInputStream, 1);
        byte[] m = m(fileInputStream, (int) r(fileInputStream, 4), (int) r(fileInputStream, 4));
        if (fileInputStream.read() > 0) {
            o.b("Content found after the end of file");
            return null;
        }
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(m);
        try {
            q4[] s = s(byteArrayInputStream, str, r);
            byteArrayInputStream.close();
            return s;
        } catch (Throwable th) {
            try {
                byteArrayInputStream.close();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    public static long r(InputStream inputStream, int i) {
        byte[] k = k(inputStream, i);
        long j = 0;
        for (int i2 = 0; i2 < i; i2++) {
            j += (k[i2] & 255) << (i2 * 8);
        }
        return j;
    }

    public static q4[] s(ByteArrayInputStream byteArrayInputStream, String str, int i) {
        int i2 = 0;
        if (byteArrayInputStream.available() == 0) {
            return new q4[0];
        }
        q4[] q4VarArr = new q4[i];
        for (int i3 = 0; i3 < i; i3++) {
            int r = (int) r(byteArrayInputStream, 2);
            int r2 = (int) r(byteArrayInputStream, 2);
            q4VarArr[i3] = new q4(str, new String(k(byteArrayInputStream, r), StandardCharsets.UTF_8), r(byteArrayInputStream, 4), r2, (int) r(byteArrayInputStream, 4), (int) r(byteArrayInputStream, 4), new int[r2], new TreeMap());
        }
        int i4 = 0;
        while (i4 < i) {
            q4 q4Var = q4VarArr[i4];
            int available = byteArrayInputStream.available();
            int i5 = q4Var.f;
            int i6 = q4Var.g;
            TreeMap treeMap = q4Var.i;
            int i7 = available - i5;
            int i8 = i2;
            while (byteArrayInputStream.available() > i7) {
                i8 += (int) r(byteArrayInputStream, 2);
                treeMap.put(Integer.valueOf(i8), 1);
                int r3 = (int) r(byteArrayInputStream, 2);
                while (r3 > 0) {
                    r(byteArrayInputStream, 2);
                    int r4 = (int) r(byteArrayInputStream, 1);
                    if (r4 != 6 && r4 != 7) {
                        while (r4 > 0) {
                            r(byteArrayInputStream, 1);
                            int i9 = i2;
                            int i10 = i4;
                            for (int r5 = (int) r(byteArrayInputStream, 1); r5 > 0; r5--) {
                                r(byteArrayInputStream, 2);
                            }
                            r4--;
                            i2 = i9;
                            i4 = i10;
                        }
                    }
                    r3--;
                    i2 = i2;
                    i4 = i4;
                }
            }
            int i11 = i2;
            int i12 = i4;
            if (byteArrayInputStream.available() != i7) {
                o.b("Read too much data during profile line parse");
                return null;
            }
            q4Var.h = l(byteArrayInputStream, q4Var.e);
            BitSet valueOf = BitSet.valueOf(k(byteArrayInputStream, (((i6 * 2) + 7) & (-8)) / 8));
            for (int i13 = i11; i13 < i6; i13++) {
                int i14 = valueOf.get(i13) ? 2 : i11;
                if (valueOf.get(i13 + i6)) {
                    i14 |= 4;
                }
                if (i14 != 0) {
                    Integer num = (Integer) treeMap.get(Integer.valueOf(i13));
                    if (num == null) {
                        num = Integer.valueOf(i11);
                    }
                    treeMap.put(Integer.valueOf(i13), Integer.valueOf(i14 | num.intValue()));
                }
            }
            i4 = i12 + 1;
            i2 = i11;
        }
        return q4VarArr;
    }

    public static void t(q6 q6Var) {
        try {
            GeneratedPluginRegistrant.class.getDeclaredMethod("registerWith", q6.class).invoke(null, q6Var);
        } catch (Exception e2) {
            Log.e("GeneratedPluginsRegister", "Tried to automatically register plugins with FlutterEngine (" + q6Var + ") but could not find or invoke the GeneratedPluginRegistrant.");
            Log.e("GeneratedPluginsRegister", "Received exception while registering", e2);
        }
    }

    public static final void u(m3 m3Var, Object obj) {
        if (obj == g) {
            return;
        }
        if (!(obj instanceof ah)) {
            m3Var.i(null, n3.h).getClass();
            o.a();
            return;
        }
        j3[] j3VarArr = ((ah) obj).b;
        int length = j3VarArr.length - 1;
        if (length < 0) {
            return;
        }
        j3 j3Var = j3VarArr[length];
        throw null;
    }

    public static void v(RuntimeException runtimeException, String str) {
        StackTraceElement[] stackTrace = runtimeException.getStackTrace();
        int length = stackTrace.length;
        int i = -1;
        for (int i2 = 0; i2 < length; i2++) {
            if (str.equals(stackTrace[i2].getClassName())) {
                i = i2;
            }
        }
        runtimeException.setStackTrace((StackTraceElement[]) Arrays.copyOfRange(stackTrace, i + 1, length));
    }

    /* JADX WARN: Removed duplicated region for block: B:40:0x0091  */
    /* JADX WARN: Removed duplicated region for block: B:47:0x00cf  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static final long w(java.lang.String r21, long r22, long r24, long r26) {
        /*
            Method dump skipped, instructions count: 240
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.p9.w(java.lang.String, long, long, long):long");
    }

    public static int x(String str, int i, int i2) {
        return (int) w(str, i, 1L, (i2 & 8) != 0 ? Integer.MAX_VALUE : 2097150);
    }

    public static final Object y(m3 m3Var) {
        Object i = m3Var.i(0, n3.g);
        i.getClass();
        return i;
    }

    /* JADX WARN: Finally extract failed */
    public static boolean z(ByteArrayOutputStream byteArrayOutputStream, byte[] bArr, q4[] q4VarArr) {
        int i;
        long j;
        int length;
        byte[] bArr2 = dh.j;
        byte[] bArr3 = dh.i;
        byte[] bArr4 = dh.f;
        int i2 = 0;
        if (!Arrays.equals(bArr, bArr4)) {
            byte[] bArr5 = dh.g;
            if (Arrays.equals(bArr, bArr5)) {
                byte[] e2 = e(q4VarArr, bArr5);
                G(byteArrayOutputStream, q4VarArr.length, 1);
                G(byteArrayOutputStream, e2.length, 4);
                byte[] d2 = d(e2);
                G(byteArrayOutputStream, d2.length, 4);
                byteArrayOutputStream.write(d2);
                return true;
            }
            if (Arrays.equals(bArr, bArr3)) {
                G(byteArrayOutputStream, q4VarArr.length, 1);
                for (q4 q4Var : q4VarArr) {
                    int size = q4Var.i.size() * 4;
                    String f2 = f(q4Var.a, q4Var.b, bArr3);
                    Charset charset = StandardCharsets.UTF_8;
                    H(byteArrayOutputStream, f2.getBytes(charset).length);
                    H(byteArrayOutputStream, q4Var.h.length);
                    G(byteArrayOutputStream, size, 4);
                    G(byteArrayOutputStream, q4Var.c, 4);
                    byteArrayOutputStream.write(f2.getBytes(charset));
                    Iterator it = q4Var.i.keySet().iterator();
                    while (it.hasNext()) {
                        H(byteArrayOutputStream, ((Integer) it.next()).intValue());
                        H(byteArrayOutputStream, 0);
                    }
                    for (int i3 : q4Var.h) {
                        H(byteArrayOutputStream, i3);
                    }
                }
                return true;
            }
            byte[] bArr6 = dh.h;
            if (Arrays.equals(bArr, bArr6)) {
                byte[] e3 = e(q4VarArr, bArr6);
                G(byteArrayOutputStream, q4VarArr.length, 1);
                G(byteArrayOutputStream, e3.length, 4);
                byte[] d3 = d(e3);
                G(byteArrayOutputStream, d3.length, 4);
                byteArrayOutputStream.write(d3);
                return true;
            }
            if (!Arrays.equals(bArr, bArr2)) {
                return false;
            }
            H(byteArrayOutputStream, q4VarArr.length);
            for (q4 q4Var2 : q4VarArr) {
                String str = q4Var2.a;
                TreeMap treeMap = q4Var2.i;
                String f3 = f(str, q4Var2.b, bArr2);
                Charset charset2 = StandardCharsets.UTF_8;
                H(byteArrayOutputStream, f3.getBytes(charset2).length);
                H(byteArrayOutputStream, treeMap.size());
                H(byteArrayOutputStream, q4Var2.h.length);
                G(byteArrayOutputStream, q4Var2.c, 4);
                byteArrayOutputStream.write(f3.getBytes(charset2));
                Iterator it2 = treeMap.keySet().iterator();
                while (it2.hasNext()) {
                    H(byteArrayOutputStream, ((Integer) it2.next()).intValue());
                }
                for (int i4 : q4Var2.h) {
                    H(byteArrayOutputStream, i4);
                }
            }
            return true;
        }
        ArrayList arrayList = new ArrayList(3);
        ArrayList arrayList2 = new ArrayList(3);
        ByteArrayOutputStream byteArrayOutputStream2 = new ByteArrayOutputStream();
        try {
            H(byteArrayOutputStream2, q4VarArr.length);
            int i5 = 2;
            int i6 = 2;
            for (q4 q4Var3 : q4VarArr) {
                G(byteArrayOutputStream2, q4Var3.c, 4);
                G(byteArrayOutputStream2, q4Var3.d, 4);
                G(byteArrayOutputStream2, q4Var3.g, 4);
                String f4 = f(q4Var3.a, q4Var3.b, bArr4);
                Charset charset3 = StandardCharsets.UTF_8;
                int length2 = f4.getBytes(charset3).length;
                H(byteArrayOutputStream2, length2);
                i6 = i6 + 14 + length2;
                byteArrayOutputStream2.write(f4.getBytes(charset3));
            }
            byte[] byteArray = byteArrayOutputStream2.toByteArray();
            if (i6 != byteArray.length) {
                throw new IllegalStateException("Expected size " + i6 + ", does not match actual size " + byteArray.length);
            }
            yi yiVar = new yi(1, byteArray, false);
            byteArrayOutputStream2.close();
            arrayList.add(yiVar);
            ByteArrayOutputStream byteArrayOutputStream3 = new ByteArrayOutputStream();
            int i7 = 0;
            int i8 = 0;
            while (i7 < q4VarArr.length) {
                try {
                    q4 q4Var4 = q4VarArr[i7];
                    H(byteArrayOutputStream3, i7);
                    H(byteArrayOutputStream3, q4Var4.e);
                    i8 = i8 + 4 + (q4Var4.e * i5);
                    int[] iArr = q4Var4.h;
                    int length3 = iArr.length;
                    int i9 = i2;
                    while (i2 < length3) {
                        int i10 = iArr[i2];
                        H(byteArrayOutputStream3, i10 - i9);
                        i2++;
                        i5 = i5;
                        i9 = i10;
                    }
                    i7++;
                    i2 = 0;
                } catch (Throwable th) {
                }
            }
            int i11 = i5;
            byte[] byteArray2 = byteArrayOutputStream3.toByteArray();
            if (i8 != byteArray2.length) {
                throw new IllegalStateException("Expected size " + i8 + ", does not match actual size " + byteArray2.length);
            }
            yi yiVar2 = new yi(3, byteArray2, true);
            byteArrayOutputStream3.close();
            arrayList.add(yiVar2);
            byteArrayOutputStream3 = new ByteArrayOutputStream();
            int i12 = 0;
            for (int i13 = 0; i13 < q4VarArr.length; i13++) {
                try {
                    q4 q4Var5 = q4VarArr[i13];
                    Iterator it3 = q4Var5.i.entrySet().iterator();
                    int i14 = 0;
                    while (it3.hasNext()) {
                        i14 |= ((Integer) ((Map.Entry) it3.next()).getValue()).intValue();
                    }
                    ByteArrayOutputStream byteArrayOutputStream4 = new ByteArrayOutputStream();
                    try {
                        E(byteArrayOutputStream4, q4Var5);
                        byte[] byteArray3 = byteArrayOutputStream4.toByteArray();
                        byteArrayOutputStream4.close();
                        byteArrayOutputStream4 = new ByteArrayOutputStream();
                        try {
                            F(byteArrayOutputStream4, q4Var5);
                            byte[] byteArray4 = byteArrayOutputStream4.toByteArray();
                            byteArrayOutputStream4.close();
                            H(byteArrayOutputStream3, i13);
                            int length4 = byteArray3.length + 2 + byteArray4.length;
                            int i15 = i12 + 6;
                            G(byteArrayOutputStream3, length4, 4);
                            H(byteArrayOutputStream3, i14);
                            byteArrayOutputStream3.write(byteArray3);
                            byteArrayOutputStream3.write(byteArray4);
                            i12 = i15 + length4;
                        } finally {
                        }
                    } finally {
                    }
                } finally {
                    try {
                        byteArrayOutputStream3.close();
                        throw th;
                    } catch (Throwable th2) {
                        th.addSuppressed(th2);
                    }
                }
            }
            byte[] byteArray5 = byteArrayOutputStream3.toByteArray();
            if (i12 != byteArray5.length) {
                throw new IllegalStateException("Expected size " + i12 + ", does not match actual size " + byteArray5.length);
            }
            yi yiVar3 = new yi(4, byteArray5, true);
            byteArrayOutputStream3.close();
            arrayList.add(yiVar3);
            long size2 = 12 + (arrayList.size() * 16);
            G(byteArrayOutputStream, arrayList.size(), 4);
            int i16 = 0;
            while (i16 < arrayList.size()) {
                yi yiVar4 = (yi) arrayList.get(i16);
                int i17 = yiVar4.a;
                byte[] bArr7 = yiVar4.b;
                if (i17 != 1) {
                    i = i11;
                    if (i17 == i) {
                        j = 1;
                    } else if (i17 == 3) {
                        j = 2;
                    } else if (i17 == 4) {
                        j = 3;
                    } else {
                        if (i17 != 5) {
                            throw null;
                        }
                        j = 4;
                    }
                } else {
                    i = i11;
                    j = 0;
                }
                G(byteArrayOutputStream, j, 4);
                G(byteArrayOutputStream, size2, 4);
                if (yiVar4.c) {
                    long length5 = bArr7.length;
                    byte[] d4 = d(bArr7);
                    arrayList2.add(d4);
                    G(byteArrayOutputStream, d4.length, 4);
                    G(byteArrayOutputStream, length5, 4);
                    length = d4.length;
                } else {
                    arrayList2.add(bArr7);
                    G(byteArrayOutputStream, bArr7.length, 4);
                    G(byteArrayOutputStream, 0L, 4);
                    length = bArr7.length;
                }
                size2 += length;
                i16++;
                i11 = i;
            }
            for (int i18 = 0; i18 < arrayList2.size(); i18++) {
                byteArrayOutputStream.write((byte[]) arrayList2.get(i18));
            }
            return true;
        } catch (Throwable th3) {
            try {
                byteArrayOutputStream2.close();
                throw th3;
            } catch (Throwable th4) {
                th3.addSuppressed(th4);
                throw th3;
            }
        }
    }
}
