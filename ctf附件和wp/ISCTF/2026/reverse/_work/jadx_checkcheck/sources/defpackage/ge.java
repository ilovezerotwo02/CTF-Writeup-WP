package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ge implements Serializable {
    public final Throwable c;

    public ge(Throwable th) {
        th.getClass();
        this.c = th;
    }

    public final boolean equals(Object obj) {
        if (obj instanceof ge) {
            return p9.a(this.c, ((ge) obj).c);
        }
        return false;
    }

    public final int hashCode() {
        return this.c.hashCode();
    }

    public final String toString() {
        return "Failure(" + this.c + ')';
    }
}
