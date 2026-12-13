package androidx.collection;

import java.lang.reflect.Array;

/* loaded from: classes.dex */
public abstract class ArraySetJvmUtil {
    public static Object[] resizeForToArray(Object[] objArr, int i) {
        if (objArr.length < i) {
            return (Object[]) Array.newInstance(objArr.getClass().getComponentType(), i);
        }
        if (objArr.length > i) {
            objArr[i] = null;
        }
        return objArr;
    }
}
