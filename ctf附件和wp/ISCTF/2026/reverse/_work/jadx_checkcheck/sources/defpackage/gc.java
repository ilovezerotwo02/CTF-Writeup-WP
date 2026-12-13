package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class gc implements Serializable {
    public final Object c;
    public final Integer d;

    public gc(Class cls, Integer num) {
        this.c = cls;
        this.d = num;
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof gc)) {
            return false;
        }
        gc gcVar = (gc) obj;
        return p9.a(this.c, gcVar.c) && this.d.equals(gcVar.d);
    }

    public final int hashCode() {
        Object obj = this.c;
        return this.d.hashCode() + ((obj == null ? 0 : obj.hashCode()) * 31);
    }

    public final String toString() {
        return "(" + this.c + ", " + this.d + ')';
    }
}
