package androidx.compose.ui.graphics.colorspace;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class ColorModel {
    public static final Companion Companion = new Companion(null);
    public static final long Rgb = m319constructorimpl(12884901888L);
    public static final long Xyz = m319constructorimpl(12884901889L);
    public static final long Lab = m319constructorimpl(12884901890L);
    public static final long Cmyk = m319constructorimpl(17179869187L);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static long m319constructorimpl(long j) {
        return j;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m320equalsimpl0(long j, long j2) {
        return j == j2;
    }

    /* renamed from: getComponentCount-impl, reason: not valid java name */
    public static final int m321getComponentCountimpl(long j) {
        return (int) (j >> 32);
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m322hashCodeimpl(long j) {
        return Long.hashCode(j);
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getRgb-xdoWZVw, reason: not valid java name */
        public final long m325getRgbxdoWZVw() {
            return ColorModel.Rgb;
        }

        /* renamed from: getXyz-xdoWZVw, reason: not valid java name */
        public final long m326getXyzxdoWZVw() {
            return ColorModel.Xyz;
        }

        /* renamed from: getLab-xdoWZVw, reason: not valid java name */
        public final long m324getLabxdoWZVw() {
            return ColorModel.Lab;
        }
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m323toStringimpl(long j) {
        return m320equalsimpl0(j, Rgb) ? "Rgb" : m320equalsimpl0(j, Xyz) ? "Xyz" : m320equalsimpl0(j, Lab) ? "Lab" : m320equalsimpl0(j, Cmyk) ? "Cmyk" : "Unknown";
    }
}
