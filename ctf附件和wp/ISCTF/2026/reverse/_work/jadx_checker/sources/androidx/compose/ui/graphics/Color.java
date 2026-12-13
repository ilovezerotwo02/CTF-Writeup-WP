package androidx.compose.ui.graphics;

import androidx.compose.ui.graphics.colorspace.ColorSpace;
import androidx.compose.ui.graphics.colorspace.ColorSpaceKt;
import androidx.compose.ui.graphics.colorspace.ColorSpaces;
import kotlin.ULong;
import kotlin.UnsignedKt;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class Color {
    public static final Companion Companion = new Companion(null);
    public static final long Black = ColorKt.Color(4278190080L);
    public static final long DarkGray = ColorKt.Color(4282664004L);
    public static final long Gray = ColorKt.Color(4287137928L);
    public static final long LightGray = ColorKt.Color(4291611852L);
    public static final long White = ColorKt.Color(4294967295L);
    public static final long Red = ColorKt.Color(4294901760L);
    public static final long Green = ColorKt.Color(4278255360L);
    public static final long Blue = ColorKt.Color(4278190335L);
    public static final long Yellow = ColorKt.Color(4294967040L);
    public static final long Cyan = ColorKt.Color(4278255615L);
    public static final long Magenta = ColorKt.Color(4294902015L);
    public static final long Transparent = ColorKt.Color(0);
    public static final long Unspecified = ColorKt.Color(0.0f, 0.0f, 0.0f, 0.0f, ColorSpaces.INSTANCE.getUnspecified$ui_graphics());

    /* renamed from: constructor-impl, reason: not valid java name */
    public static long m303constructorimpl(long j) {
        return j;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m307equalsimpl0(long j, long j2) {
        return ULong.m481equalsimpl0(j, j2);
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m313hashCodeimpl(long j) {
        return ULong.m482hashCodeimpl(j);
    }

    /* renamed from: getColorSpace-impl, reason: not valid java name */
    public static final ColorSpace m310getColorSpaceimpl(long j) {
        ColorSpaces colorSpaces = ColorSpaces.INSTANCE;
        return colorSpaces.getColorSpacesArray$ui_graphics()[(int) ULong.m480constructorimpl(j & 63)];
    }

    /* renamed from: convert-vNxB06k, reason: not valid java name */
    public static final long m304convertvNxB06k(long j, ColorSpace colorSpace) {
        return ColorSpaceKt.m330connectYBCOT_4$default(m310getColorSpaceimpl(j), colorSpace, 0, 2, null).mo332transformToColorl2rxGTc$ui_graphics(j);
    }

    /* renamed from: getRed-impl, reason: not valid java name */
    public static final float m312getRedimpl(long j) {
        int i;
        int i2;
        int i3;
        float f;
        if (ULong.m480constructorimpl(63 & j) == 0) {
            return ((float) UnsignedKt.ulongToDouble(ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 48) & 255))) / 255.0f;
        }
        short m480constructorimpl = (short) ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 48) & 65535);
        int i4 = 32768 & m480constructorimpl;
        int i5 = ((65535 & m480constructorimpl) >>> 10) & 31;
        int i6 = m480constructorimpl & 1023;
        if (i5 != 0) {
            int i7 = i6 << 13;
            if (i5 == 31) {
                i = 255;
                if (i7 != 0) {
                    i7 |= 4194304;
                }
            } else {
                i = i5 + 112;
            }
            int i8 = i;
            i2 = i7;
            i3 = i8;
        } else {
            if (i6 != 0) {
                float intBitsToFloat = Float.intBitsToFloat(i6 + 1056964608);
                f = Float16Kt.Fp32DenormalFloat;
                float f2 = intBitsToFloat - f;
                return i4 == 0 ? f2 : -f2;
            }
            i3 = 0;
            i2 = 0;
        }
        return Float.intBitsToFloat((i3 << 23) | (i4 << 16) | i2);
    }

    /* renamed from: getGreen-impl, reason: not valid java name */
    public static final float m311getGreenimpl(long j) {
        int i;
        int i2;
        int i3;
        float f;
        if (ULong.m480constructorimpl(63 & j) == 0) {
            return ((float) UnsignedKt.ulongToDouble(ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 40) & 255))) / 255.0f;
        }
        short m480constructorimpl = (short) ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 32) & 65535);
        int i4 = 32768 & m480constructorimpl;
        int i5 = ((65535 & m480constructorimpl) >>> 10) & 31;
        int i6 = m480constructorimpl & 1023;
        if (i5 != 0) {
            int i7 = i6 << 13;
            if (i5 == 31) {
                i = 255;
                if (i7 != 0) {
                    i7 |= 4194304;
                }
            } else {
                i = i5 + 112;
            }
            int i8 = i;
            i2 = i7;
            i3 = i8;
        } else {
            if (i6 != 0) {
                float intBitsToFloat = Float.intBitsToFloat(i6 + 1056964608);
                f = Float16Kt.Fp32DenormalFloat;
                float f2 = intBitsToFloat - f;
                return i4 == 0 ? f2 : -f2;
            }
            i3 = 0;
            i2 = 0;
        }
        return Float.intBitsToFloat((i3 << 23) | (i4 << 16) | i2);
    }

    /* renamed from: getBlue-impl, reason: not valid java name */
    public static final float m309getBlueimpl(long j) {
        int i;
        int i2;
        int i3;
        float f;
        if (ULong.m480constructorimpl(63 & j) == 0) {
            return ((float) UnsignedKt.ulongToDouble(ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 32) & 255))) / 255.0f;
        }
        short m480constructorimpl = (short) ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 16) & 65535);
        int i4 = 32768 & m480constructorimpl;
        int i5 = ((65535 & m480constructorimpl) >>> 10) & 31;
        int i6 = m480constructorimpl & 1023;
        if (i5 != 0) {
            int i7 = i6 << 13;
            if (i5 == 31) {
                i = 255;
                if (i7 != 0) {
                    i7 |= 4194304;
                }
            } else {
                i = i5 + 112;
            }
            int i8 = i;
            i2 = i7;
            i3 = i8;
        } else {
            if (i6 != 0) {
                float intBitsToFloat = Float.intBitsToFloat(i6 + 1056964608);
                f = Float16Kt.Fp32DenormalFloat;
                float f2 = intBitsToFloat - f;
                return i4 == 0 ? f2 : -f2;
            }
            i3 = 0;
            i2 = 0;
        }
        return Float.intBitsToFloat((i3 << 23) | (i4 << 16) | i2);
    }

    /* renamed from: getAlpha-impl, reason: not valid java name */
    public static final float m308getAlphaimpl(long j) {
        float ulongToDouble;
        float f;
        if (ULong.m480constructorimpl(63 & j) == 0) {
            ulongToDouble = (float) UnsignedKt.ulongToDouble(ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 56) & 255));
            f = 255.0f;
        } else {
            ulongToDouble = (float) UnsignedKt.ulongToDouble(ULong.m480constructorimpl(ULong.m480constructorimpl(j >>> 6) & 1023));
            f = 1023.0f;
        }
        return ulongToDouble / f;
    }

    /* renamed from: copy-wmQWz5c$default, reason: not valid java name */
    public static /* synthetic */ long m306copywmQWz5c$default(long j, float f, float f2, float f3, float f4, int i, Object obj) {
        if ((i & 1) != 0) {
            f = m308getAlphaimpl(j);
        }
        float f5 = f;
        if ((i & 2) != 0) {
            f2 = m312getRedimpl(j);
        }
        float f6 = f2;
        if ((i & 4) != 0) {
            f3 = m311getGreenimpl(j);
        }
        float f7 = f3;
        if ((i & 8) != 0) {
            f4 = m309getBlueimpl(j);
        }
        return m305copywmQWz5c(j, f5, f6, f7, f4);
    }

    /* renamed from: copy-wmQWz5c, reason: not valid java name */
    public static final long m305copywmQWz5c(long j, float f, float f2, float f3, float f4) {
        return ColorKt.Color(f2, f3, f4, f, m310getColorSpaceimpl(j));
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m314toStringimpl(long j) {
        return "Color(" + m312getRedimpl(j) + ", " + m311getGreenimpl(j) + ", " + m309getBlueimpl(j) + ", " + m308getAlphaimpl(j) + ", " + m310getColorSpaceimpl(j).getName() + ')';
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getBlack-0d7_KjU, reason: not valid java name */
        public final long m315getBlack0d7_KjU() {
            return Color.Black;
        }

        /* renamed from: getTransparent-0d7_KjU, reason: not valid java name */
        public final long m316getTransparent0d7_KjU() {
            return Color.Transparent;
        }

        /* renamed from: getUnspecified-0d7_KjU, reason: not valid java name */
        public final long m317getUnspecified0d7_KjU() {
            return Color.Unspecified;
        }
    }
}
