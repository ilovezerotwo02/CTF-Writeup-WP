package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z4 implements k9 {
    public final boolean c;

    public z4(boolean z) {
        this.c = z;
    }

    @Override // defpackage.k9
    public final bc e() {
        return null;
    }

    @Override // defpackage.k9
    public final boolean f() {
        return this.c;
    }

    public final String toString() {
        StringBuilder sb = new StringBuilder("Empty{");
        sb.append(this.c ? "Active" : "New");
        sb.append('}');
        return sb.toString();
    }
}
