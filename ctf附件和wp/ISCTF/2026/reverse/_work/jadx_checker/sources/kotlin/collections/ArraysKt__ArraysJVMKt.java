package kotlin.collections;

import java.lang.reflect.Array;

/* loaded from: classes.dex */
public abstract class ArraysKt__ArraysJVMKt {
    public static final Object[] arrayOfNulls(Object[] objArr, int i) {
        objArr.getClass();
        Object newInstance = Array.newInstance(objArr.getClass().getComponentType(), i);
        newInstance.getClass();
        return (Object[]) newInstance;
    }

    public static final void copyOfRangeToIndexCheck(int i, int i2) {
        if (i <= i2) {
            return;
        }
        throw new IndexOutOfBoundsException("toIndex (" + i + ") is greater than size (" + i2 + ").");
    }
}
