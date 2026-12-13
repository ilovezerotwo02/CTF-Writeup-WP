package defpackage;

import android.app.ActivityManager;
import android.content.Context;
import android.hardware.display.DisplayManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Looper;
import android.os.SystemClock;
import android.os.Trace;
import android.util.DisplayMetrics;
import android.util.Log;
import io.flutter.embedding.engine.FlutterJNI;
import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.Objects;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Future;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class k7 {
    public boolean a;
    public boolean b;
    public n0 c;
    public long d;
    public q0 e;
    public FlutterJNI f;
    public ExecutorService g;
    public Future h;

    public static String b(Context context, String str) {
        File file = new File(str);
        try {
            String canonicalPath = file.getCanonicalPath();
            boolean startsWith = canonicalPath.startsWith(context.getApplicationContext().getFilesDir().getCanonicalPath() + File.separator);
            boolean endsWith = canonicalPath.endsWith(".so");
            if (startsWith && endsWith) {
                return canonicalPath;
            }
            Log.e("FlutterLoader", "External path " + canonicalPath + " rejected; not overriding aot-shared-library-name.");
            return null;
        } catch (IOException unused) {
            Log.e("FlutterLoader", "External path " + file.getPath() + " is not a valid path. Please ensure this shared AOT library exists.");
            return null;
        }
    }

    public static void c(Context context, String str, ArrayList arrayList) {
        String str2;
        try {
            str2 = b(context, str);
        } catch (IOException e) {
            Log.e("FlutterLoader", "Error while validating AOT shared library name flag: ".concat(str), e);
            str2 = null;
        }
        if (str2 != null) {
            arrayList.add(0, v6.a.a + str2);
            return;
        }
        Log.e("FlutterLoader", "Skipping unsafe AOT shared library name flag: " + str + ". Please ensure that the library is vetted and placed in your application's internal storage.");
    }

    public final void a(Context context, String[] strArr) {
        boolean z;
        boolean z2;
        Iterator it;
        if (this.b) {
            return;
        }
        if (Looper.myLooper() != Looper.getMainLooper()) {
            o.b("ensureInitializationComplete must be called on the main thread");
            return;
        }
        if (this.c == null) {
            o.b("ensureInitializationComplete must be called after startInitialization");
            return;
        }
        try {
            ch.b("FlutterLoader#ensureInitializationComplete");
            try {
                j7 j7Var = (j7) this.h.get();
                ArrayList arrayList = new ArrayList();
                arrayList.add("--icu-symbol-prefix=_binary_icudtl_dat");
                arrayList.add("--icu-native-lib-path=" + ((String) this.e.c) + File.separator + "libflutter.so");
                Bundle bundle = context.getPackageManager().getApplicationInfo(context.getPackageName(), 128).metaData;
                if (bundle != null) {
                    z = false;
                    z2 = false;
                    for (Iterator it2 = v6.k.iterator(); it2.hasNext(); it2 = it) {
                        u6 u6Var = (u6) it2.next();
                        String str = u6Var.b;
                        if (bundle.containsKey(str)) {
                            if (u6Var == v6.i) {
                                Log.w("FlutterLoader", "For testing purposes only: test flag specified in the manifest was loaded by the FlutterLoader.");
                            } else {
                                if (v6.l.contains(u6Var)) {
                                    throw new IllegalArgumentException(str + " is disabled and no longer allowed. Please remove this flag from your application manifest.");
                                }
                                t6 t6Var = v6.m;
                                if (((u6) t6Var.get(u6Var)) != null) {
                                    StringBuilder sb = new StringBuilder();
                                    it = it2;
                                    sb.append("If you are trying to specify ");
                                    sb.append(str);
                                    sb.append(" in your application manifest, please make sure to use the new metadata key name: ");
                                    sb.append(((u6) t6Var.get(u6Var)).b);
                                    Log.w("FlutterLoader", sb.toString());
                                } else {
                                    it = it2;
                                    if (!u6Var.c) {
                                        Log.e("FlutterLoader", "Flag with metadata key " + str + " is not allowed in release builds and will be ignored if specified in the application manifest or via the command line.");
                                    }
                                }
                                if (u6Var == v6.e) {
                                    z = true;
                                } else if (u6Var == v6.j) {
                                    z2 = true;
                                } else {
                                    u6 u6Var2 = v6.h;
                                    if (u6Var == u6Var2) {
                                        this.a = bundle.getBoolean(u6Var2.b, false);
                                    } else {
                                        if (u6Var != v6.a) {
                                            if (u6Var == v6.b) {
                                            }
                                        }
                                        String string = bundle.getString(str);
                                        if (string == null) {
                                            Log.e("FlutterLoader", "Flag " + str + " was specified with an empty path. Please specify a path to the desired AOT shared library.");
                                        } else {
                                            c(context, string, arrayList);
                                        }
                                    }
                                }
                                String str2 = u6Var.a;
                                if (str2.endsWith("=")) {
                                    Object obj = bundle.get(str);
                                    String obj2 = obj != null ? obj.toString() : null;
                                    if (obj2 == null) {
                                        Log.e("FlutterLoader", "Flag with metadata key " + str + " requires a value, but no value was found. Please specify a value.");
                                    } else {
                                        arrayList.add(str2 + obj2);
                                    }
                                } else if (bundle.getBoolean(str, false)) {
                                    arrayList.add(str2);
                                }
                            }
                        }
                        it = it2;
                    }
                } else {
                    z = false;
                    z2 = false;
                }
                if (strArr != null) {
                    for (String str3 : strArr) {
                        u6 a = v6.a(str3);
                        if (a == null) {
                            arrayList.add(str3);
                        } else if (a != v6.i) {
                            u6 u6Var3 = v6.a;
                            if (a == u6Var3 || a == v6.b) {
                                c(context, str3.substring(u6Var3.a.length()), arrayList);
                            } else if (a.c) {
                                arrayList.add(str3);
                            } else {
                                Log.e("FlutterLoader", "Command line argument " + str3 + " is not allowed in release builds and will be ignored if specified in the application manifest or via the command line.");
                            }
                        } else {
                            Log.w("FlutterLoader", "For testing purposes only: test flag specified on the command line was loaded by the FlutterLoader.");
                        }
                    }
                }
                StringBuilder sb2 = new StringBuilder();
                u6 u6Var4 = v6.a;
                sb2.append(u6Var4.a);
                sb2.append((String) this.e.a);
                arrayList.add(sb2.toString());
                arrayList.add(u6Var4.a + ((String) this.e.c) + File.separator + ((String) this.e.a));
                StringBuilder sb3 = new StringBuilder();
                sb3.append("--cache-dir-path=");
                sb3.append(j7Var.b);
                arrayList.add(sb3.toString());
                Objects.requireNonNull(this.e);
                StringBuilder sb4 = new StringBuilder();
                sb4.append("--domain-network-policy=");
                Objects.requireNonNull(this.e);
                sb4.append("");
                arrayList.add(sb4.toString());
                this.c.getClass();
                if (!z) {
                    ((ActivityManager) context.getSystemService("activity")).getMemoryInfo(new ActivityManager.MemoryInfo());
                    arrayList.add(v6.e.a + ((int) ((r3.totalMem / 1000000.0d) / 2.0d)));
                }
                DisplayMetrics displayMetrics = context.getResources().getDisplayMetrics();
                arrayList.add("--resource-cache-max-bytes-threshold=" + (displayMetrics.widthPixels * displayMetrics.heightPixels * 48));
                arrayList.add("--prefetched-default-font-manager");
                if (!z2) {
                    arrayList.add(v6.j.a + "true");
                }
                this.f.init(context, (String[]) arrayList.toArray(new String[0]), null, j7Var.a, j7Var.b, SystemClock.uptimeMillis() - this.d, Build.VERSION.SDK_INT);
                this.b = true;
                Trace.endSection();
            } finally {
            }
        } catch (Exception e) {
            Log.e("FlutterLoader", "Flutter initialization failed.", e);
            throw new RuntimeException(e);
        }
    }

    public final void d(Context context) {
        n0 n0Var = new n0(17);
        if (this.c != null) {
            return;
        }
        if (Looper.myLooper() != Looper.getMainLooper()) {
            o.b("startInitialization must be called on the main thread");
            return;
        }
        ch.b("FlutterLoader#startInitialization");
        try {
            Context applicationContext = context.getApplicationContext();
            this.c = n0Var;
            this.d = SystemClock.uptimeMillis();
            this.e = g4.f(applicationContext);
            sh a = sh.a((DisplayManager) applicationContext.getSystemService("display"), this.f);
            a.b.setAsyncWaitForVsyncDelegate(a.d);
            this.h = this.g.submit(new i7(this, applicationContext));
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
