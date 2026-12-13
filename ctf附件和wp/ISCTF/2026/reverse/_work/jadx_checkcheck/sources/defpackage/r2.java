package defpackage;

import java.util.concurrent.CancellationException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r2 {
    public final Object a;
    public final n8 b;
    public final Object c;
    public final Throwable d;

    public /* synthetic */ r2(Object obj, n8 n8Var, CancellationException cancellationException, int i) {
        this(obj, (i & 4) != 0 ? null : n8Var, (Object) null, (i & 16) != 0 ? null : cancellationException);
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof r2)) {
            return false;
        }
        r2 r2Var = (r2) obj;
        return p9.a(this.a, r2Var.a) && p9.a(this.b, r2Var.b) && p9.a(this.c, r2Var.c) && p9.a(this.d, r2Var.d);
    }

    public final int hashCode() {
        Object obj = this.a;
        int hashCode = (obj == null ? 0 : obj.hashCode()) * 961;
        n8 n8Var = this.b;
        int hashCode2 = (hashCode + (n8Var == null ? 0 : n8Var.hashCode())) * 31;
        Object obj2 = this.c;
        int hashCode3 = (hashCode2 + (obj2 == null ? 0 : obj2.hashCode())) * 31;
        Throwable th = this.d;
        return hashCode3 + (th != null ? th.hashCode() : 0);
    }

    public final String toString() {
        return "CompletedContinuation(result=" + this.a + ", cancelHandler=null, onCancellation=" + this.b + ", idempotentResume=" + this.c + ", cancelCause=" + this.d + ')';
    }

    public r2(Object obj, n8 n8Var, Object obj2, Throwable th) {
        this.a = obj;
        this.b = n8Var;
        this.c = obj2;
        this.d = th;
    }
}
