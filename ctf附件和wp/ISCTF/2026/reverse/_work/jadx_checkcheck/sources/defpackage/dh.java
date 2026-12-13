package defpackage;

import android.content.Context;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.Matrix;
import android.os.Build;
import android.os.Bundle;
import android.util.Log;
import android.view.View;
import android.view.Window;
import java.io.File;
import java.lang.reflect.Method;
import java.util.Iterator;
import java.util.concurrent.CancellationException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class dh {
    public static final q0 d;
    public static q0 e;
    public static final y1 a = new y1();
    public static final b8 b = new b8("UNDEFINED", 3);
    public static final b8 c = new b8("REUSABLE_CLAIMED", 3);
    public static final byte[] f = {48, 49, 53, 0};
    public static final byte[] g = {48, 49, 48, 0};
    public static final byte[] h = {48, 48, 57, 0};
    public static final byte[] i = {48, 48, 53, 0};
    public static final byte[] j = {48, 48, 49, 0};
    public static final byte[] k = {48, 48, 49, 0};
    public static final byte[] l = {48, 48, 50, 0};

    static {
        Object obj = null;
        d = new q0(obj, obj, obj);
    }

    public static void a(Throwable th, Throwable th2) {
        th.getClass();
        th2.getClass();
        if (th != th2) {
            Integer num = r9.a;
            if (num == null || num.intValue() >= 19) {
                th.addSuppressed(th2);
                return;
            }
            Method method = lc.a;
            if (method != null) {
                method.invoke(th, th2);
            }
        }
    }

    public static Bitmap b(Bitmap bitmap, int i2) {
        if (bitmap != null) {
            switch (i2) {
                case 1:
                case 3:
                case 6:
                case 8:
                    break;
                case 2:
                case 4:
                case 5:
                case 7:
                    int width = bitmap.getWidth();
                    int height = bitmap.getHeight();
                    Matrix matrix = new Matrix();
                    if (i2 == 2) {
                        matrix.setScale(-1.0f, 1.0f, width / 2.0f, height / 2.0f);
                    } else if (i2 == 7) {
                        matrix.setScale(-1.0f, 1.0f, width / 2.0f, height / 2.0f);
                    } else if (i2 == 4) {
                        matrix.setScale(1.0f, -1.0f, width / 2.0f, height / 2.0f);
                    } else if (i2 == 5) {
                        matrix.setScale(1.0f, -1.0f, width / 2.0f, height / 2.0f);
                    }
                    Bitmap createBitmap = Bitmap.createBitmap(bitmap, 0, 0, width, height, matrix, true);
                    if (createBitmap != bitmap) {
                        bitmap.recycle();
                        break;
                    }
                    break;
                default:
                    Log.e("ImageUtils", "Unknown EXIF orientation: " + i2);
                    break;
            }
            return bitmap;
        }
        return bitmap;
    }

    public static void c(int i2, Object obj) {
        if (obj == null || j(i2, obj)) {
            return;
        }
        String name = obj.getClass().getName();
        ClassCastException classCastException = new ClassCastException(name + " cannot be cast to " + ("kotlin.jvm.functions.Function" + i2));
        p9.v(classCastException, dh.class.getName());
        throw classCastException;
    }

    public static void d(int i2, int i3, int i4) {
        if (i2 < 0 || i3 > i4) {
            throw new IndexOutOfBoundsException("fromIndex: " + i2 + ", toIndex: " + i3 + ", size: " + i4);
        }
        if (i2 <= i3) {
            return;
        }
        throw new IllegalArgumentException("fromIndex: " + i2 + " > toIndex: " + i3);
    }

    public static boolean e(File file) {
        if (!file.isDirectory()) {
            file.delete();
            return true;
        }
        File[] listFiles = file.listFiles();
        if (listFiles == null) {
            return false;
        }
        boolean z = true;
        for (File file2 : listFiles) {
            z = e(file2) && z;
        }
        return z;
    }

    public static boolean f(Method method, f2 f2Var) {
        Class a2 = f2Var.a();
        a2.getClass();
        return method.getReturnType().equals(a2);
    }

    public static final void g(m3 m3Var, Throwable th) {
        Throwable runtimeException;
        Iterator it = r3.a.iterator();
        while (it.hasNext()) {
            try {
                ((m0) it.next()).b(th);
            } catch (Throwable th2) {
                if (th == th2) {
                    runtimeException = th;
                } else {
                    runtimeException = new RuntimeException("Exception while trying to handle coroutine exception", th2);
                    a(runtimeException, th);
                }
                Thread currentThread = Thread.currentThread();
                currentThread.getUncaughtExceptionHandler().uncaughtException(currentThread, runtimeException);
            }
        }
        try {
            a(th, new r4(m3Var));
        } catch (Throwable unused) {
        }
        Thread currentThread2 = Thread.currentThread();
        currentThread2.getUncaughtExceptionHandler().uncaughtException(currentThread2, th);
    }

    /* JADX WARN: Code restructure failed: missing block: B:42:0x00c1, code lost:
    
        return r2;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public static defpackage.x4 h(defpackage.aa r9, defpackage.w9 r10, int r11) {
        /*
            Method dump skipped, instructions count: 214
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.dh.h(aa, w9, int):x4");
    }

    public static boolean i(Context context) {
        Bundle bundle;
        Context applicationContext = context.getApplicationContext();
        try {
            bundle = applicationContext.getPackageManager().getApplicationInfo(applicationContext.getPackageName(), 128).metaData;
        } catch (PackageManager.NameNotFoundException e2) {
            Log.e("ContentSizingFlag", "Could not get metadata", e2);
            bundle = null;
        }
        if (bundle != null) {
            return bundle.getBoolean("io.flutter.embedding.android.EnableContentSizing", false);
        }
        return false;
    }

    public static boolean j(int i2, Object obj) {
        if (obj instanceof y8) {
            if ((obj instanceof z8 ? ((z8) obj).c() : obj instanceof c8 ? 0 : obj instanceof n8 ? 1 : obj instanceof r8 ? 2 : obj instanceof j1 ? 3 : -1) == i2) {
                return true;
            }
        }
        return false;
    }

    public static final void k(h3 h3Var, Object obj) {
        if (!(h3Var instanceof s4)) {
            h3Var.f(obj);
            return;
        }
        s4 s4Var = (s4) h3Var;
        q3 q3Var = s4Var.f;
        i3 i3Var = s4Var.g;
        Throwable a2 = he.a(obj);
        Object t2Var = a2 == null ? obj : new t2(a2, false);
        i3Var.d();
        m3 m3Var = i3Var.d;
        if (q3Var.c()) {
            s4Var.h = t2Var;
            s4Var.e = 1;
            m3Var.getClass();
            q3Var.b(m3Var, s4Var);
            return;
        }
        h5 a3 = yg.a();
        if (a3.e >= 4294967296L) {
            s4Var.h = t2Var;
            s4Var.e = 1;
            t0 t0Var = a3.g;
            if (t0Var == null) {
                t0Var = new t0();
                a3.g = t0Var;
            }
            t0Var.addLast(s4Var);
            return;
        }
        a3.g(true);
        try {
            m3Var.getClass();
            aa aaVar = (aa) m3Var.a(n0.j);
            if (aaVar == null || aaVar.B()) {
                Object obj2 = s4Var.i;
                m3Var.getClass();
                Object A = p9.A(m3Var, obj2);
                if (A != p9.g) {
                    p9.B(i3Var, m3Var);
                }
                try {
                    i3Var.f(obj);
                } finally {
                    p9.u(m3Var, A);
                }
            } else {
                CancellationException u = aaVar.u();
                s4Var.c(t2Var, u);
                s4Var.f(new ge(u));
            }
            while (a3.m()) {
            }
        } finally {
            try {
            } finally {
            }
        }
    }

    public static void l(Window window, boolean z) {
        if (Build.VERSION.SDK_INT >= 30) {
            wh.a(window, z);
            return;
        }
        View decorView = window.getDecorView();
        int systemUiVisibility = decorView.getSystemUiVisibility();
        decorView.setSystemUiVisibility(z ? systemUiVisibility & (-1793) : systemUiVisibility | 1792);
    }

    public static final boolean m(String str, c8 c8Var) {
        try {
            boolean booleanValue = ((Boolean) c8Var.a()).booleanValue();
            if (!booleanValue) {
                Log.e("ReflectionGuard", str);
            }
            return booleanValue;
        } catch (ClassNotFoundException unused) {
            Log.e("ReflectionGuard", "ClassNotFound: ".concat(str));
            return false;
        } catch (NoSuchMethodException unused2) {
            Log.e("ReflectionGuard", "NoSuchMethod: ".concat(str));
            return false;
        }
    }
}
