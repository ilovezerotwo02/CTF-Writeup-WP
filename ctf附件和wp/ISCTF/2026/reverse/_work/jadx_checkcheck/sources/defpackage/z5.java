package defpackage;

import android.util.Log;
import java.util.Arrays;
import java.util.Collection;
import java.util.Collections;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z5 extends zi {
    public final Object o;
    public final String p;
    public final int q;
    public final wi r;

    public z5(Object obj, String str, n0 n0Var, int i) {
        Collection collection;
        obj.getClass();
        if (i == 0) {
            throw null;
        }
        this.o = obj;
        this.p = str;
        this.q = i;
        wi wiVar = new wi(str + " value: " + obj);
        StackTraceElement[] stackTrace = wiVar.getStackTrace();
        stackTrace.getClass();
        int length = stackTrace.length + (-2);
        length = length < 0 ? 0 : length;
        if (length < 0) {
            o.d("Requested element count ", length, " is less than zero.");
            throw null;
        }
        if (length != 0) {
            int length2 = stackTrace.length;
            if (length >= length2) {
                int length3 = stackTrace.length;
                if (length3 != 0) {
                    if (length3 != 1) {
                        collection = Arrays.asList(Arrays.copyOf(stackTrace, stackTrace.length));
                        collection.getClass();
                    } else {
                        collection = Collections.singletonList(stackTrace[0]);
                        collection.getClass();
                    }
                }
            } else if (length == 1) {
                collection = Collections.singletonList(stackTrace[length2 - 1]);
                collection.getClass();
            } else {
                int i2 = length2 - length;
                int length4 = stackTrace.length;
                if (length2 > length4) {
                    o.f("toIndex (", length2, ") is greater than size (", length4, ").");
                    throw null;
                }
                Object[] copyOfRange = Arrays.copyOfRange(stackTrace, i2, length2);
                copyOfRange.getClass();
                collection = Arrays.asList(copyOfRange);
                collection.getClass();
            }
            wiVar.setStackTrace((StackTraceElement[]) collection.toArray(new StackTraceElement[0]));
            this.r = wiVar;
        }
        collection = d5.c;
        wiVar.setStackTrace((StackTraceElement[]) collection.toArray(new StackTraceElement[0]));
        this.r = wiVar;
    }

    @Override // defpackage.zi
    public final Object d() {
        int f = d6.f(this.q);
        if (f == 0) {
            throw this.r;
        }
        if (f != 1) {
            if (f == 2) {
                return null;
            }
            throw new v2();
        }
        Object obj = this.o;
        obj.getClass();
        Log.d("bf", this.p + " value: " + obj);
        return null;
    }

    @Override // defpackage.zi
    public final zi n(String str, n8 n8Var) {
        return this;
    }
}
