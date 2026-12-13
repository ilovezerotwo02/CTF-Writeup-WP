package defpackage;

import java.io.IOException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class o implements w {
    public static /* synthetic */ void a() {
        throw new ClassCastException();
    }

    public static /* synthetic */ void b(String str) {
        throw new IllegalStateException(str);
    }

    public static /* synthetic */ void c(String str, int i) {
        throw new IndexOutOfBoundsException(str + i);
    }

    public static /* synthetic */ void d(String str, int i, Object obj) {
        throw new IllegalArgumentException((str + i + obj).toString());
    }

    public static /* synthetic */ void e(String str, int i, Object obj, int i2) {
        throw new IndexOutOfBoundsException(str + i + obj + i2);
    }

    public static /* synthetic */ void f(String str, int i, Object obj, int i2, Object obj2) {
        throw new IndexOutOfBoundsException(str + i + obj + i2 + obj2);
    }

    public static /* synthetic */ void g(String str, Object obj) {
        throw new IOException(str + obj);
    }

    public static /* synthetic */ void h(String str, int i, Object obj, int i2) {
        throw new IllegalArgumentException((str + i + obj + i2).toString());
    }

    public static /* synthetic */ void i(String str, Object obj) {
        throw new IllegalStateException((str + obj).toString());
    }

    public static /* synthetic */ void j(String str, Object obj) {
        throw new NoSuchFieldException(str + obj);
    }
}
