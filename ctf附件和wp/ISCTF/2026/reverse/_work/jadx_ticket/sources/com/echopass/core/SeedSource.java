package com.echopass.core;

import com.echopass.compat.CompatShim;
import com.echopass.ui.UiTheme;
import com.echopass.util.PaletteIndex;

/* loaded from: classes.dex */
public final class SeedSource {
    private SeedSource() {
    }

    public static byte[] collect() {
        int resolveAccent = UiTheme.resolveAccent();
        int baseOffset = PaletteIndex.baseOffset();
        byte[] bArr = {(byte) resolveAccent, (byte) (resolveAccent >>> 8), (byte) (resolveAccent >>> 16), (byte) (resolveAccent >>> 24), (byte) baseOffset, (byte) (baseOffset >>> 8), (byte) (baseOffset >>> 16), (byte) (baseOffset >>> 24), 0, 0, 0, 0, 0, 0, 0, 0};
        byte[] packTag = CompatShim.packTag();
        if (packTag.length != 8) {
            return null;
        }
        System.arraycopy(packTag, 0, bArr, 8, 8);
        return bArr;
    }
}
