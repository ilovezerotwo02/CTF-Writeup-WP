package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class jb extends o1 implements c8, ba {
    public final boolean i;

    public jb(kb kbVar) {
        super(kbVar, g4.class, "classSimpleName", "getClassSimpleName(Ljava/lang/Object;)Ljava/lang/String;", true);
        this.i = false;
    }

    @Override // defpackage.c8
    public final Object a() {
        return this.d.getClass().getSimpleName();
    }

    public final ba d() {
        if (this.i) {
            return this;
        }
        ba baVar = this.c;
        if (baVar != null) {
            return baVar;
        }
        wd.a.getClass();
        this.c = this;
        return this;
    }

    public final boolean equals(Object obj) {
        if (obj == this) {
            return true;
        }
        if (obj instanceof jb) {
            jb jbVar = (jb) obj;
            return b().equals(jbVar.b()) && this.f.equals(jbVar.f) && this.g.equals(jbVar.g) && this.d.equals(jbVar.d);
        }
        if (obj instanceof jb) {
            return obj.equals(d());
        }
        return false;
    }

    public final int hashCode() {
        return this.g.hashCode() + ((this.f.hashCode() + (b().hashCode() * 31)) * 31);
    }

    public final String toString() {
        ba d = d();
        if (d != this) {
            return d.toString();
        }
        return "property " + this.f + " (Kotlin reflection is not available)";
    }
}
