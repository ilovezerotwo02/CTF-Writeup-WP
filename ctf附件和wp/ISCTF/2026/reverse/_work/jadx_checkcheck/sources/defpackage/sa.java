package defpackage;

import java.io.Serializable;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class sa implements z8, Serializable {
    public final int c;

    public sa(int i) {
        this.c = i;
    }

    @Override // defpackage.z8
    public final int c() {
        return this.c;
    }

    public final String toString() {
        wd.a.getClass();
        String obj = getClass().getGenericInterfaces()[0].toString();
        return obj.startsWith("kotlin.jvm.functions.") ? obj.substring(21) : obj;
    }
}
