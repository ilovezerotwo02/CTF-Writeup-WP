package kotlin.collections.builders;

import java.util.Arrays;
import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;

/* loaded from: classes.dex */
public abstract class ListBuilderKt {
    public static final Object[] arrayOfUninitializedElements(int i) {
        if (i < 0) {
            IntProgression$$ExternalSyntheticBUOutline0.m("capacity must be non-negative.");
            return null;
        }
        return new Object[i];
    }

    public static final Object[] copyOfUninitializedElements(Object[] objArr, int i) {
        objArr.getClass();
        return Arrays.copyOf(objArr, i);
    }

    public static final void resetAt(Object[] objArr, int i) {
        objArr.getClass();
        objArr[i] = null;
    }

    public static final void resetRange(Object[] objArr, int i, int i2) {
        objArr.getClass();
        while (i < i2) {
            resetAt(objArr, i);
            i++;
        }
    }
}
