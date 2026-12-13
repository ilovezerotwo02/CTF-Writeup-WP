package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class o1 implements ba, Serializable {
    public transient ba c;
    public final Object d;
    public final Class e;
    public final String f;
    public final String g;
    public final boolean h;

    public o1(Object obj, Class cls, String str, String str2, boolean z) {
        this.d = obj;
        this.e = cls;
        this.f = str;
        this.g = str2;
        this.h = z;
    }

    public final d2 b() {
        boolean z = this.h;
        Class cls = this.e;
        if (!z) {
            return wd.a(cls);
        }
        wd.a.getClass();
        return new fc(cls);
    }
}
