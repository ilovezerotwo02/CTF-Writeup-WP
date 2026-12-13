package defpackage;

import android.os.Trace;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class ch implements AutoCloseable {
    public static String a(String str) {
        return str.length() < 124 ? str : str.substring(0, 124).concat("...");
    }

    public static void b(String str) {
        Trace.beginSection(zi.u(a(str)));
    }
}
