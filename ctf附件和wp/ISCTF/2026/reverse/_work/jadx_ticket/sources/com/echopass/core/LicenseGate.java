package com.echopass.core;

import java.nio.charset.StandardCharsets;

/* loaded from: classes.dex */
public final class LicenseGate {
    private LicenseGate() {
    }

    public static boolean verify(String str) {
        byte[] collect;
        if (str == null) {
            return false;
        }
        byte[] bytes = str.trim().getBytes(StandardCharsets.UTF_8);
        if (bytes.length == 39 && (collect = SeedSource.collect()) != null && collect.length == 16) {
            return NativeBridge.nativeVerify(bytes, collect);
        }
        return false;
    }
}
