package com.blueshark.blueshark_checkcheck;

import defpackage.k6;
import defpackage.p0;
import defpackage.vb;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class MainActivity extends k6 {
    static {
        System.loadLibrary("blueshark_check");
    }

    public static void l(MainActivity mainActivity, p0 p0Var, vb vbVar) {
        p0Var.getClass();
        if (!((String) p0Var.d).equals("check")) {
            vbVar.b();
            return;
        }
        byte[] bArr = (byte[]) p0Var.x("bytes");
        Integer num = (Integer) p0Var.x("roundKey");
        Integer num2 = (Integer) p0Var.x("salt");
        if (bArr == null || num == null || num2 == null) {
            vbVar.a("BAD_ARGUMENTS", "Expected bytes, roundKey and salt", null);
        } else {
            vbVar.d(Boolean.valueOf(mainActivity.nativeCheck(bArr, num.intValue(), num2.intValue())));
        }
    }

    private final native boolean nativeCheck(byte[] bArr, int i, int i2);
}
