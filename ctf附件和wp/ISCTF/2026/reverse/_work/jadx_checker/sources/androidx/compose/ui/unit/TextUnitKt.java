package androidx.compose.ui.unit;

/* loaded from: classes.dex */
public abstract class TextUnitKt {
    /* renamed from: checkArithmetic--R2X_6o, reason: not valid java name */
    public static final void m449checkArithmeticR2X_6o(long j) {
        if (TextUnit.m443getRawTypeimpl(j) == 0) {
            InlineClassHelperKt.throwIllegalArgumentException("Cannot perform operation for Unspecified type.");
        }
    }

    public static final long getSp(double d) {
        return pack(4294967296L, (float) d);
    }

    public static final long getSp(int i) {
        return pack(4294967296L, i);
    }

    public static final long pack(long j, float f) {
        return TextUnit.m441constructorimpl(j | (Float.floatToRawIntBits(f) & 4294967295L));
    }
}
