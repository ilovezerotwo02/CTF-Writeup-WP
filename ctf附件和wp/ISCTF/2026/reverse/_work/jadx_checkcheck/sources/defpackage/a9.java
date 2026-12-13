package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class a9 extends o1 implements z8, ba, y8 {
    public final int i;

    public a9(int i, Object obj, Class cls, String str, String str2, int i2) {
        super(obj, cls, str, str2, (i2 & 1) == 1);
        this.i = i;
    }

    @Override // defpackage.z8
    public final int c() {
        return this.i;
    }

    public final ba d() {
        wd.a.getClass();
        return this;
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r0v2, types: [ba] */
    public final boolean equals(Object obj) {
        if (obj == this) {
            return true;
        }
        if (obj instanceof a9) {
            a9 a9Var = (a9) obj;
            return this.f.equals(a9Var.f) && this.g.equals(a9Var.g) && this.d.equals(a9Var.d) && b().equals(a9Var.b());
        }
        if (!(obj instanceof a9)) {
            return false;
        }
        ?? r0 = this.c;
        if (r0 == 0) {
            d();
            this.c = this;
        } else {
            this = r0;
        }
        return obj.equals(this);
    }

    public final int hashCode() {
        b();
        return this.g.hashCode() + ((this.f.hashCode() + (b().hashCode() * 31)) * 31);
    }

    public final String toString() {
        ba baVar = this.c;
        if (baVar == null) {
            d();
            this.c = this;
            baVar = this;
        }
        if (baVar != this) {
            return baVar.toString();
        }
        String str = this.f;
        if ("<init>".equals(str)) {
            return "constructor (Kotlin reflection is not available)";
        }
        return "function " + str + " (Kotlin reflection is not available)";
    }
}
