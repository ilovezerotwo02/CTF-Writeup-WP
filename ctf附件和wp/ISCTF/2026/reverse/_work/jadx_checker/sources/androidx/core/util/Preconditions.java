package androidx.core.util;

import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline1;

/* loaded from: classes.dex */
public abstract class Preconditions {
    public static void checkArgument(boolean z, Object obj) {
        if (!z) {
            throw new IllegalArgumentException(String.valueOf(obj));
        }
    }

    public static Object checkNotNull(Object obj) {
        obj.getClass();
        return obj;
    }

    public static Object checkNotNull(Object obj, Object obj2) {
        if (obj != null) {
            return obj;
        }
        throw new NullPointerException(String.valueOf(obj2));
    }

    public static void checkState(boolean z, String str) {
        if (z) {
            return;
        }
        Recreator$$ExternalSyntheticBUOutline1.m(str);
    }
}
