package defpackage;

import android.graphics.Rect;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class h1 {
    public final int a;
    public final int b;
    public final int c;
    public final int d;

    public h1(Rect rect) {
        int i = rect.left;
        int i2 = rect.top;
        int i3 = rect.right;
        int i4 = rect.bottom;
        this.a = i;
        this.b = i2;
        this.c = i3;
        this.d = i4;
        if (i > i3) {
            o.h("Left must be less than or equal to right, left: ", i, ", right: ", i3);
            throw null;
        }
        if (i2 <= i4) {
            return;
        }
        o.h("top must be less than or equal to bottom, top: ", i2, ", bottom: ", i4);
        throw null;
    }

    public final Rect a() {
        return new Rect(this.a, this.b, this.c, this.d);
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!h1.class.equals(obj != null ? obj.getClass() : null)) {
            return false;
        }
        obj.getClass();
        h1 h1Var = (h1) obj;
        return this.a == h1Var.a && this.b == h1Var.b && this.c == h1Var.c && this.d == h1Var.d;
    }

    public final int hashCode() {
        return (((((this.a * 31) + this.b) * 31) + this.c) * 31) + this.d;
    }

    public final String toString() {
        return h1.class.getSimpleName() + " { [" + this.a + ',' + this.b + ',' + this.c + ',' + this.d + "] }";
    }
}
