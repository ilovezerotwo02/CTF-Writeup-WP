package androidx.compose.foundation.shape;

import androidx.compose.foundation.internal.InlineClassHelperKt;

/* loaded from: classes.dex */
public final class PercentCornerSize implements CornerSize {
    public final float percent;

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        return (obj instanceof PercentCornerSize) && Float.compare(this.percent, ((PercentCornerSize) obj).percent) == 0;
    }

    public int hashCode() {
        return Float.hashCode(this.percent);
    }

    public PercentCornerSize(float f) {
        this.percent = f;
        if (f < 0.0f || f > 100.0f) {
            InlineClassHelperKt.throwIllegalArgumentException("The percent should be in the range of [0, 100]");
        }
    }

    public String toString() {
        return "CornerSize(size = " + this.percent + "%)";
    }
}
