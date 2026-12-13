package com.echopass.compat;

import java.nio.charset.StandardCharsets;

/* loaded from: classes.dex */
public final class CompatShim {
    private CompatShim() {
    }

    public static byte[] packTag() {
        return "echo2.41".getBytes(StandardCharsets.US_ASCII);
    }
}
