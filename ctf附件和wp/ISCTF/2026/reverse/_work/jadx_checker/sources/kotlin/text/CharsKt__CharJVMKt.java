package kotlin.text;

import kotlin.ranges.IntRange;

/* loaded from: classes.dex */
public abstract class CharsKt__CharJVMKt {
    public static int checkRadix(int i) {
        if (2 <= i && i < 37) {
            return i;
        }
        throw new IllegalArgumentException("radix " + i + " was not in valid range " + new IntRange(2, 36));
    }
}
