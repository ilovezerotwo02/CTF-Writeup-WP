package com.echopass.core;

/* loaded from: classes.dex */
public final class EchoSalt {
    private EchoSalt() {
    }

    public static byte[] nativeSalt() {
        int[] iArr = {291273235, 961244674};
        byte[] bArr = new byte[8];
        for (int i = 0; i < 2; i++) {
            int i2 = i * 4;
            int i3 = iArr[i];
            bArr[i2] = (byte) i3;
            bArr[i2 + 1] = (byte) (i3 >>> 8);
            bArr[i2 + 2] = (byte) (i3 >>> 16);
            bArr[i2 + 3] = (byte) (i3 >>> 24);
        }
        return bArr;
    }
}
