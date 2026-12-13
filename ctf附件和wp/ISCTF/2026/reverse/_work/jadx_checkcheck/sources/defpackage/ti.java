package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ti {
    public final h1 a;
    public final mi b;

    public ti(h1 h1Var, mi miVar) {
        miVar.getClass();
        this.a = h1Var;
        this.b = miVar;
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!ti.class.equals(obj != null ? obj.getClass() : null)) {
            return false;
        }
        obj.getClass();
        ti tiVar = (ti) obj;
        return p9.a(this.a, tiVar.a) && p9.a(this.b, tiVar.b);
    }

    public final int hashCode() {
        return this.b.hashCode() + (this.a.hashCode() * 31);
    }

    public final String toString() {
        return "WindowMetrics( bounds=" + this.a + ", windowInsetsCompat=" + this.b + ')';
    }
}
