package defpackage;

import java.util.HashMap;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class fe {
    public final boolean a;
    public byte[] b;
    public final q0 c;
    public vb d;
    public boolean e;
    public boolean f;

    public fe(z3 z3Var, boolean z) {
        q0 q0Var = new q0(z3Var, "flutter/restoration", tf.c);
        this.e = false;
        this.f = false;
        b0 b0Var = new b0(24, this);
        this.c = q0Var;
        this.a = z;
        q0Var.k(b0Var);
    }

    public static HashMap a(byte[] bArr) {
        HashMap hashMap = new HashMap();
        hashMap.put("enabled", Boolean.TRUE);
        hashMap.put("data", bArr);
        return hashMap;
    }
}
