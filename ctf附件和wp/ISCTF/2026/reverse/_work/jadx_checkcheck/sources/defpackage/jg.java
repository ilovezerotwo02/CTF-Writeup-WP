package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class jg implements Serializable {
    public c8 c;
    public volatile Object d = n0.l;
    public final Object e = this;

    public jg(c8 c8Var) {
        this.c = c8Var;
    }

    public final Object a() {
        Object obj;
        Object obj2 = this.d;
        n0 n0Var = n0.l;
        if (obj2 != n0Var) {
            return obj2;
        }
        synchronized (this.e) {
            obj = this.d;
            if (obj == n0Var) {
                c8 c8Var = this.c;
                c8Var.getClass();
                obj = c8Var.a();
                this.d = obj;
                this.c = null;
            }
        }
        return obj;
    }

    public final String toString() {
        return this.d != n0.l ? String.valueOf(a()) : "Lazy value not initialized yet.";
    }
}
