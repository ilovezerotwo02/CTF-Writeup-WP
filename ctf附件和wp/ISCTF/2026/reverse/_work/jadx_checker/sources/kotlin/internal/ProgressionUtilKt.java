package kotlin.internal;

import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;

/* loaded from: classes.dex */
public abstract class ProgressionUtilKt {
    public static final int mod(int i, int i2) {
        int i3 = i % i2;
        return i3 >= 0 ? i3 : i3 + i2;
    }

    public static final int differenceModulo(int i, int i2, int i3) {
        return mod(mod(i, i3) - mod(i2, i3), i3);
    }

    public static final int getProgressionLastElement(int i, int i2, int i3) {
        if (i3 > 0) {
            if (i < i2) {
                return i2 - differenceModulo(i2, i, i3);
            }
        } else {
            if (i3 >= 0) {
                IntProgression$$ExternalSyntheticBUOutline0.m("Step is zero.");
                return 0;
            }
            if (i > i2) {
                return i2 + differenceModulo(i, i2, -i3);
            }
        }
        return i2;
    }
}
