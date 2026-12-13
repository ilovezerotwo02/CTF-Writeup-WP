package com.echopass.core;

/* loaded from: classes.dex */
public final class NativeBridge {
    public static native boolean nativeVerify(byte[] bArr, byte[] bArr2);

    static {
        System.loadLibrary("ticket");
    }

    private NativeBridge() {
    }
}
