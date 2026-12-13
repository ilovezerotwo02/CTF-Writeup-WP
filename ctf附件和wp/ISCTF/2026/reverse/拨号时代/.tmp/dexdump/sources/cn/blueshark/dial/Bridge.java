package cn.blueshark.dial;

/* loaded from: classes.dex */
final class Bridge {
    static native void arm(byte[] bArr);

    static native String eval(String str);

    static native byte[] gate(byte[] bArr, byte[] bArr2, byte[] bArr3, byte[] bArr4, byte[] bArr5);

    static {
        System.loadLibrary("dial");
    }

    Bridge() {
    }
}
