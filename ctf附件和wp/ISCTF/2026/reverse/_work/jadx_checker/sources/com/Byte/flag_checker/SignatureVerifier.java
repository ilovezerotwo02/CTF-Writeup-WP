package com.Byte.flag_checker;

import android.content.Context;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Build;
import java.security.MessageDigest;
import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;

/* loaded from: classes.dex */
public final class SignatureVerifier {
    private static final String EXPECTED_CERT_SHA256 = "C0:EA:2C:DE:0F:ED:3A:D0:E2:3E:68:38:6C:B1:67:05:31:9D:DE:F8:B1:44:53:79:FD:D3:AC:BE:2D:47:35:A5";

    private SignatureVerifier() {
    }

    public static boolean isTrusted(Context context) {
        PackageManager packageManager;
        String packageName;
        byte[] hexToBytes;
        boolean hasSigningCertificate;
        try {
            packageManager = context.getPackageManager();
            packageName = context.getPackageName();
            hexToBytes = hexToBytes(EXPECTED_CERT_SHA256);
        } catch (Exception unused) {
        }
        if (Build.VERSION.SDK_INT >= 28) {
            hasSigningCertificate = packageManager.hasSigningCertificate(packageName, hexToBytes, 1);
            return hasSigningCertificate;
        }
        Signature[] signatureArr = packageManager.getPackageInfo(packageName, 64).signatures;
        if (signatureArr == null) {
            return false;
        }
        for (Signature signature : signatureArr) {
            if (MessageDigest.isEqual(MessageDigest.getInstance("SHA-256").digest(signature.toByteArray()), hexToBytes)) {
                return true;
            }
        }
        return false;
    }

    private static byte[] hexToBytes(String str) {
        String replace = str.replace(":", "").replace(" ", "");
        if (replace.length() != 64) {
            IntProgression$$ExternalSyntheticBUOutline0.m("SHA-256 指纹长度错误");
            return null;
        }
        byte[] bArr = new byte[32];
        for (int i = 0; i < 32; i++) {
            int i2 = i * 2;
            int digit = Character.digit(replace.charAt(i2), 16);
            int digit2 = Character.digit(replace.charAt(i2 + 1), 16);
            if (digit < 0 || digit2 < 0) {
                IntProgression$$ExternalSyntheticBUOutline0.m("SHA-256 指纹格式错误");
                return null;
            }
            bArr[i] = (byte) ((digit << 4) + digit2);
        }
        return bArr;
    }

    public static void verifyOrExit(Context context) {
        if (isTrusted(context)) {
            return;
        }
        System.exit(-1);
    }
}
