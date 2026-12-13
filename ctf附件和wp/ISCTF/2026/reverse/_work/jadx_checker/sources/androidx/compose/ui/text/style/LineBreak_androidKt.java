package androidx.compose.ui.text.style;

/* loaded from: classes.dex */
public abstract class LineBreak_androidKt {
    public static final int packBytes(int i, int i2, int i3) {
        return i | (i2 << 8) | (i3 << 16);
    }

    public static final int unpackByte1(int i) {
        return i & 255;
    }

    public static final int unpackByte2(int i) {
        return (i >> 8) & 255;
    }

    public static final int unpackByte3(int i) {
        return (i >> 16) & 255;
    }
}
