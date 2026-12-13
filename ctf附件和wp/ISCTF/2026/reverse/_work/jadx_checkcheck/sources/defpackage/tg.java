package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class tg {
    public final /* synthetic */ boolean a;
    public final /* synthetic */ double[] b;
    public final /* synthetic */ double[] c;

    public tg(boolean z, double[] dArr, double[] dArr2) {
        this.a = z;
        this.b = dArr;
        this.c = dArr2;
    }

    public final void a(double d, double d2) {
        boolean z = this.a;
        double[] dArr = this.b;
        double d3 = 1.0d;
        if (!z) {
            d3 = 1.0d / (((dArr[7] * d2) + (dArr[3] * d)) + dArr[15]);
        }
        double d4 = ((dArr[4] * d2) + (dArr[0] * d) + dArr[12]) * d3;
        double d5 = ((dArr[5] * d2) + (dArr[1] * d) + dArr[13]) * d3;
        double[] dArr2 = this.c;
        if (d4 < dArr2[0]) {
            dArr2[0] = d4;
        } else if (d4 > dArr2[1]) {
            dArr2[1] = d4;
        }
        if (d5 < dArr2[2]) {
            dArr2[2] = d5;
        } else if (d5 > dArr2[3]) {
            dArr2[3] = d5;
        }
    }
}
