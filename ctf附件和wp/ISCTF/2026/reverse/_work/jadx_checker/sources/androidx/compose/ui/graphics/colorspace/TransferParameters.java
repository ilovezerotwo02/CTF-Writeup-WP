package androidx.compose.ui.graphics.colorspace;

import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;

/* loaded from: classes.dex */
public final class TransferParameters {
    public final double a;
    public final double b;
    public final double c;
    public final double d;
    public final double e;
    public final double f;
    public final double gamma;

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof TransferParameters)) {
            return false;
        }
        TransferParameters transferParameters = (TransferParameters) obj;
        return Double.compare(this.gamma, transferParameters.gamma) == 0 && Double.compare(this.a, transferParameters.a) == 0 && Double.compare(this.b, transferParameters.b) == 0 && Double.compare(this.c, transferParameters.c) == 0 && Double.compare(this.d, transferParameters.d) == 0 && Double.compare(this.e, transferParameters.e) == 0 && Double.compare(this.f, transferParameters.f) == 0;
    }

    public int hashCode() {
        return (((((((((((Double.hashCode(this.gamma) * 31) + Double.hashCode(this.a)) * 31) + Double.hashCode(this.b)) * 31) + Double.hashCode(this.c)) * 31) + Double.hashCode(this.d)) * 31) + Double.hashCode(this.e)) * 31) + Double.hashCode(this.f);
    }

    public String toString() {
        return "TransferParameters(gamma=" + this.gamma + ", a=" + this.a + ", b=" + this.b + ", c=" + this.c + ", d=" + this.d + ", e=" + this.e + ", f=" + this.f + ')';
    }

    public TransferParameters(double d, double d2, double d3, double d4, double d5, double d6, double d7) {
        boolean isSpecialG;
        this.gamma = d;
        this.a = d2;
        this.b = d3;
        this.c = d4;
        this.d = d5;
        this.e = d6;
        this.f = d7;
        if (!Double.isNaN(d2) && !Double.isNaN(d3) && !Double.isNaN(d4) && !Double.isNaN(d5) && !Double.isNaN(d6) && !Double.isNaN(d7) && !Double.isNaN(d)) {
            isSpecialG = TransferParametersKt.isSpecialG(d);
            if (isSpecialG) {
                return;
            }
            if (d5 < 0.0d || d5 > 1.0d) {
                throw new IllegalArgumentException("Parameter d must be in the range [0..1], was " + d5);
            }
            if (d5 == 0.0d && (d2 == 0.0d || d == 0.0d)) {
                IntProgression$$ExternalSyntheticBUOutline0.m("Parameter a or g is zero, the transfer function is constant");
                throw null;
            }
            if (d5 >= 1.0d && d4 == 0.0d) {
                IntProgression$$ExternalSyntheticBUOutline0.m("Parameter c is zero, the transfer function is constant");
                throw null;
            }
            if ((d2 == 0.0d || d == 0.0d) && d4 == 0.0d) {
                IntProgression$$ExternalSyntheticBUOutline0.m("Parameter a or g is zero, and c is zero, the transfer function is constant");
                throw null;
            }
            if (d4 < 0.0d) {
                IntProgression$$ExternalSyntheticBUOutline0.m("The transfer function must be increasing");
                throw null;
            }
            if (d2 < 0.0d || d < 0.0d) {
                IntProgression$$ExternalSyntheticBUOutline0.m("The transfer function must be positive or increasing");
                throw null;
            }
            return;
        }
        IntProgression$$ExternalSyntheticBUOutline0.m("Parameters cannot be NaN");
        throw null;
    }

    public /* synthetic */ TransferParameters(double d, double d2, double d3, double d4, double d5, double d6, double d7, int i, DefaultConstructorMarker defaultConstructorMarker) {
        this(d, d2, d3, d4, d5, (i & 32) != 0 ? 0.0d : d6, (i & 64) != 0 ? 0.0d : d7);
    }

    public final double getGamma() {
        return this.gamma;
    }

    public final double getA() {
        return this.a;
    }

    public final double getB() {
        return this.b;
    }

    public final double getC() {
        return this.c;
    }

    public final double getD() {
        return this.d;
    }

    public final double getE() {
        return this.e;
    }

    public final double getF() {
        return this.f;
    }

    public final boolean isHLGish$ui_graphics() {
        return this.gamma == -3.0d;
    }

    public final boolean isPQish$ui_graphics() {
        return this.gamma == -2.0d;
    }
}
