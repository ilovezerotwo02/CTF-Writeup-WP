package defpackage;

import java.math.BigInteger;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class jh implements Comparable {
    public static final jh h;
    public final int c;
    public final int d;
    public final int e;
    public final String f;
    public final jg g = new jg(new je(1, this));

    static {
        new jh(0, 0, 0, "");
        h = new jh(0, 1, 0, "");
        new jh(1, 0, 0, "");
    }

    public jh(int i, int i2, int i3, String str) {
        this.c = i;
        this.d = i2;
        this.e = i3;
        this.f = str;
    }

    @Override // java.lang.Comparable
    public final int compareTo(Object obj) {
        jh jhVar = (jh) obj;
        jhVar.getClass();
        Object a = this.g.a();
        a.getClass();
        Object a2 = jhVar.g.a();
        a2.getClass();
        return ((BigInteger) a).compareTo((BigInteger) a2);
    }

    public final boolean equals(Object obj) {
        if (!(obj instanceof jh)) {
            return false;
        }
        jh jhVar = (jh) obj;
        return this.c == jhVar.c && this.d == jhVar.d && this.e == jhVar.e;
    }

    public final int hashCode() {
        return ((((527 + this.c) * 31) + this.d) * 31) + this.e;
    }

    public final String toString() {
        String str = this.f;
        return this.c + '.' + this.d + '.' + this.e + (!eg.o(str) ? "-".concat(str) : "");
    }
}
