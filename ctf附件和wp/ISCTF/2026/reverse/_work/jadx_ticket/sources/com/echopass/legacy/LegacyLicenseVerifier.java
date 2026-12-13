package com.echopass.legacy;

import java.nio.charset.StandardCharsets;

/* loaded from: classes.dex */
public final class LegacyLicenseVerifier {
    private static final byte[] KEY = "echopass".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] TARGET = {9, 80, 15, 91, 19, 24, 44, 3, 81, 23, 0, 48, 65, 18, 44, 29, 85, 23, 55, 91, 28, 22, 71, 10, 22, 60, 26, 94, 23, 9, 7, 82};

    private LegacyLicenseVerifier() {
    }

    public static boolean verify(String str) {
        if (str == null) {
            return false;
        }
        String trim = str.trim();
        if (trim.startsWith("ISCTF{") && trim.endsWith("}")) {
            trim = trim.substring(6, trim.length() - 1);
        }
        byte[] bytes = trim.getBytes(StandardCharsets.US_ASCII);
        if (bytes.length != TARGET.length) {
            return false;
        }
        int i = 0;
        for (int i2 = 0; i2 < bytes.length; i2++) {
            byte b = bytes[i2];
            byte[] bArr = KEY;
            i |= (b ^ bArr[i2 % bArr.length]) ^ TARGET[i2];
        }
        return i == 0;
    }
}
