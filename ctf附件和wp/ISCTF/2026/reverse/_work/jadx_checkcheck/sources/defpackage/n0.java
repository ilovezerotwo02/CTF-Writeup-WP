package defpackage;

import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.util.Log;
import android.view.accessibility.AccessibilityNodeInfo;
import java.io.Closeable;
import java.io.File;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.HashSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.json.JSONTokener;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class n0 implements l3, tb, xb, wb, d1, kd {
    public static final n0 d = new n0(0);
    public static final /* synthetic */ n0 e = new n0(1);
    public static final /* synthetic */ n0 f = new n0(2);
    public static final n0 g = new n0(3);
    public static final n0 h = new n0(4);
    public static final n0 i = new n0(5);
    public static final /* synthetic */ n0 j = new n0(6);
    public static final n0 k = new n0(7);
    public static final n0 l = new n0(8);
    public static final /* synthetic */ n0 m = new n0(9);
    public final /* synthetic */ int c;

    public n0(z3 z3Var) {
        this.c = 15;
        new q0(z3Var, "flutter/deferredcomponent", tf.c).k(new n0(14, this));
        p0.z().getClass();
        new HashMap();
    }

    public static void l(Closeable closeable) {
        if (closeable != null) {
            try {
                closeable.close();
            } catch (IOException unused) {
            }
        }
    }

    /* JADX WARN: Multi-variable type inference failed */
    public static p0 n(Context context, String[] strArr, String str, g0 g0Var) {
        String[] t = t(context);
        int length = t.length;
        int i2 = 0;
        Object[] objArr = 0;
        int i3 = 0;
        while (true) {
            ZipFile zipFile = null;
            if (i3 >= length) {
                return null;
            }
            String str2 = t[i3];
            int i4 = 0;
            while (true) {
                int i5 = i4 + 1;
                if (i4 >= 5) {
                    break;
                }
                try {
                    zipFile = new ZipFile(new File(str2), 1);
                    break;
                } catch (IOException unused) {
                    i4 = i5;
                }
            }
            if (zipFile != null) {
                int i6 = 0;
                while (true) {
                    int i7 = i6 + 1;
                    if (i6 < 5) {
                        for (String str3 : strArr) {
                            StringBuilder sb = new StringBuilder("lib");
                            char c = File.separatorChar;
                            sb.append(c);
                            sb.append(str3);
                            sb.append(c);
                            sb.append(str);
                            String sb2 = sb.toString();
                            g0Var.f("Looking for %s in APK %s...", sb2, str2);
                            ZipEntry entry = zipFile.getEntry(sb2);
                            if (entry != null) {
                                p0 p0Var = new p0(i2, (boolean) (objArr == true ? 1 : 0));
                                p0Var.d = zipFile;
                                p0Var.e = entry;
                                return p0Var;
                            }
                        }
                        i6 = i7;
                    } else {
                        try {
                            zipFile.close();
                            break;
                        } catch (IOException unused2) {
                        }
                    }
                }
            }
            i3++;
        }
    }

    public static String[] o(Context context, String str) {
        StringBuilder sb = new StringBuilder("lib");
        char c = File.separatorChar;
        sb.append(c);
        sb.append("([^\\");
        sb.append(c);
        sb.append("]*)");
        sb.append(c);
        sb.append(str);
        Pattern compile = Pattern.compile(sb.toString());
        HashSet hashSet = new HashSet();
        for (String str2 : t(context)) {
            try {
                Enumeration<? extends ZipEntry> entries = new ZipFile(new File(str2), 1).entries();
                while (entries.hasMoreElements()) {
                    Matcher matcher = compile.matcher(entries.nextElement().getName());
                    if (matcher.matches()) {
                        hashSet.add(matcher.group(1));
                    }
                }
            } catch (IOException unused) {
            }
        }
        return (String[]) hashSet.toArray(new String[hashSet.size()]);
    }

    public static String[] t(Context context) {
        ApplicationInfo applicationInfo = context.getApplicationInfo();
        String[] strArr = applicationInfo.splitSourceDirs;
        if (strArr == null || strArr.length == 0) {
            return new String[]{applicationInfo.sourceDir};
        }
        String[] strArr2 = new String[strArr.length + 1];
        strArr2[0] = applicationInfo.sourceDir;
        System.arraycopy(strArr, 0, strArr2, 1, strArr.length);
        return strArr2;
    }

    @Override // defpackage.tb
    public Object a(ByteBuffer byteBuffer) {
        if (byteBuffer == null) {
            return null;
        }
        try {
            xf.d.getClass();
            JSONTokener jSONTokener = new JSONTokener(xf.c(byteBuffer));
            Object nextValue = jSONTokener.nextValue();
            if (jSONTokener.more()) {
                throw new IllegalArgumentException("Invalid JSON");
            }
            return nextValue;
        } catch (JSONException e2) {
            throw new IllegalArgumentException("Invalid JSON", e2);
        }
    }

    @Override // defpackage.tb
    public ByteBuffer b(Object obj) {
        if (obj == null) {
            return null;
        }
        Object C = p9.C(obj);
        if (C instanceof String) {
            xf xfVar = xf.d;
            String quote = JSONObject.quote((String) C);
            xfVar.getClass();
            return xf.d(quote);
        }
        xf xfVar2 = xf.d;
        String obj2 = C.toString();
        xfVar2.getClass();
        return xf.d(obj2);
    }

    @Override // defpackage.kd
    public void c() {
        switch (this.c) {
            case 20:
                break;
            default:
                Log.d("ProfileInstaller", "DIAGNOSTIC_PROFILE_IS_COMPRESSED");
                break;
        }
    }

    @Override // defpackage.xb
    public ByteBuffer d(p0 p0Var) {
        try {
            JSONObject jSONObject = new JSONObject();
            jSONObject.put("method", (String) p0Var.d);
            jSONObject.put("args", p9.C(p0Var.e));
            Object C = p9.C(jSONObject);
            if (C instanceof String) {
                xf xfVar = xf.d;
                String quote = JSONObject.quote((String) C);
                xfVar.getClass();
                return xf.d(quote);
            }
            xf xfVar2 = xf.d;
            String obj = C.toString();
            xfVar2.getClass();
            return xf.d(obj);
        } catch (JSONException e2) {
            throw new IllegalArgumentException("Invalid JSON", e2);
        }
    }

    @Override // defpackage.xb
    public ByteBuffer e(Object obj) {
        JSONArray put = new JSONArray().put(p9.C(obj));
        if (put == null) {
            return null;
        }
        Object C = p9.C(put);
        if (C instanceof String) {
            xf xfVar = xf.d;
            String quote = JSONObject.quote((String) C);
            xfVar.getClass();
            return xf.d(quote);
        }
        xf xfVar2 = xf.d;
        String obj2 = C.toString();
        xfVar2.getClass();
        return xf.d(obj2);
    }

    @Override // defpackage.xb
    public p0 f(ByteBuffer byteBuffer) {
        Object nextValue;
        Object obj = null;
        try {
            if (byteBuffer == null) {
                nextValue = null;
            } else {
                try {
                    xf.d.getClass();
                    JSONTokener jSONTokener = new JSONTokener(xf.c(byteBuffer));
                    nextValue = jSONTokener.nextValue();
                    if (jSONTokener.more()) {
                        throw new IllegalArgumentException("Invalid JSON");
                    }
                } catch (JSONException e2) {
                    throw new IllegalArgumentException("Invalid JSON", e2);
                }
            }
            if (nextValue instanceof JSONObject) {
                JSONObject jSONObject = (JSONObject) nextValue;
                Object obj2 = jSONObject.get("method");
                Object opt = jSONObject.opt("args");
                if (opt != JSONObject.NULL) {
                    obj = opt;
                }
                if (obj2 instanceof String) {
                    return new p0((String) obj2, obj);
                }
            }
            throw new IllegalArgumentException("Invalid method call: " + nextValue);
        } catch (JSONException e3) {
            throw new IllegalArgumentException("Invalid JSON", e3);
        }
    }

    @Override // defpackage.xb
    public Object g(ByteBuffer byteBuffer) {
        try {
            try {
                xf.d.getClass();
                JSONTokener jSONTokener = new JSONTokener(xf.c(byteBuffer));
                Object nextValue = jSONTokener.nextValue();
                if (jSONTokener.more()) {
                    throw new IllegalArgumentException("Invalid JSON");
                }
                if (nextValue instanceof JSONArray) {
                    JSONArray jSONArray = (JSONArray) nextValue;
                    Object obj = null;
                    if (jSONArray.length() == 1) {
                        Object opt = jSONArray.opt(0);
                        if (opt == JSONObject.NULL) {
                            return null;
                        }
                        return opt;
                    }
                    if (jSONArray.length() == 3) {
                        Object obj2 = jSONArray.get(0);
                        Object opt2 = jSONArray.opt(1);
                        Object obj3 = JSONObject.NULL;
                        if (opt2 == obj3) {
                            opt2 = null;
                        }
                        Object opt3 = jSONArray.opt(2);
                        if (opt3 != obj3) {
                            obj = opt3;
                        }
                        if ((obj2 instanceof String) && (opt2 == null || (opt2 instanceof String))) {
                            throw new a7((String) obj2, (String) opt2, obj);
                        }
                    }
                }
                throw new IllegalArgumentException("Invalid envelope: " + nextValue);
            } catch (JSONException e2) {
                throw new IllegalArgumentException("Invalid JSON", e2);
            }
        } catch (JSONException e3) {
            throw new IllegalArgumentException("Invalid JSON", e3);
        }
    }

    @Override // defpackage.d1
    public void h(ByteBuffer byteBuffer, d4 d4Var) {
        xf.d.getClass();
        xf.c(byteBuffer);
    }

    @Override // defpackage.xb
    public ByteBuffer i(String str, String str2) {
        JSONArray put = new JSONArray().put("error").put(p9.C(str)).put(JSONObject.NULL).put(p9.C(str2));
        if (put == null) {
            return null;
        }
        Object C = p9.C(put);
        if (C instanceof String) {
            xf xfVar = xf.d;
            String quote = JSONObject.quote((String) C);
            xfVar.getClass();
            return xf.d(quote);
        }
        xf xfVar2 = xf.d;
        String obj = C.toString();
        xfVar2.getClass();
        return xf.d(obj);
    }

    @Override // defpackage.xb
    public ByteBuffer j(String str, String str2, Object obj) {
        JSONArray put = new JSONArray().put(str).put(p9.C(str2)).put(p9.C(obj));
        if (put == null) {
            return null;
        }
        Object C = p9.C(put);
        if (C instanceof String) {
            xf xfVar = xf.d;
            String quote = JSONObject.quote((String) C);
            xfVar.getClass();
            return xf.d(quote);
        }
        xf xfVar2 = xf.d;
        String obj2 = C.toString();
        xfVar2.getClass();
        return xf.d(obj2);
    }

    @Override // defpackage.kd
    public void k(int i2, Object obj) {
        String str;
        switch (this.c) {
            case 20:
                break;
            default:
                switch (i2) {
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
                if (i2 != 6 && i2 != 7 && i2 != 8) {
                    Log.d("ProfileInstaller", str);
                    break;
                } else {
                    Log.e("ProfileInstaller", str, (Throwable) obj);
                    break;
                }
                break;
        }
    }

    @Override // defpackage.wb
    public void s(p0 p0Var, vb vbVar) {
        switch (this.c) {
            case 11:
                vbVar.d(null);
                break;
            case 14:
                break;
            default:
                vbVar.d(null);
                break;
        }
    }

    public /* synthetic */ n0(int i2, Object obj) {
        this.c = i2;
    }

    public /* synthetic */ n0(int i2) {
        this.c = i2;
    }

    private final void p() {
    }

    private final void q(p0 p0Var, vb vbVar) {
    }

    private final void r(int i2, Object obj) {
    }

    public void m(AccessibilityNodeInfo accessibilityNodeInfo, a0 a0Var) {
    }
}
