package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class ig extends i3 implements z8 {
    public final int f;

    public ig(h3 h3Var) {
        super(h3Var);
        this.f = 2;
    }

    @Override // defpackage.z8
    public final int c() {
        return this.f;
    }

    @Override // defpackage.i3
    public final String toString() {
        if (this.c != null) {
            return super.toString();
        }
        wd.a.getClass();
        String obj = getClass().getGenericInterfaces()[0].toString();
        return obj.startsWith("kotlin.jvm.functions.") ? obj.substring(21) : obj;
    }
}
