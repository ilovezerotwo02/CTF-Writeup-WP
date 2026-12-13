package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class e9 {
    public final h1 a;
    public final b8 b;
    public final b8 c;

    public e9(h1 h1Var, b8 b8Var, b8 b8Var2) {
        int i = h1Var.b;
        this.a = h1Var;
        this.b = b8Var;
        this.c = b8Var2;
        int i2 = h1Var.c;
        int i3 = h1Var.a;
        if (i2 - i3 == 0 && h1Var.d - i == 0) {
            throw new IllegalArgumentException("Bounds must be non zero");
        }
        if (i3 != 0 && i != 0) {
            throw new IllegalArgumentException("Bounding rectangle must start at the top or left window edge for folding features");
        }
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (e9.class.equals(obj != null ? obj.getClass() : null)) {
            obj.getClass();
            e9 e9Var = (e9) obj;
            return this.a.equals(e9Var.a) && this.b == e9Var.b && this.c == e9Var.c;
        }
        return false;
    }

    public final int hashCode() {
        return this.c.hashCode() + ((this.b.hashCode() + (this.a.hashCode() * 31)) * 31);
    }

    public final String toString() {
        return e9.class.getSimpleName() + " { " + this.a + ", type=" + this.b + ", state=" + this.c + " }";
    }
}
