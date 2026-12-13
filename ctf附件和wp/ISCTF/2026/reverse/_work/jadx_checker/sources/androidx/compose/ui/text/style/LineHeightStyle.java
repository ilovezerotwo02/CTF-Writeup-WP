package androidx.compose.ui.text.style;

import androidx.compose.ui.text.internal.InlineClassHelperKt;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public final class LineHeightStyle {
    public static final Companion Companion;
    public static final LineHeightStyle Default;
    public final float alignment;
    public final int mode;
    public final int trim;

    public /* synthetic */ LineHeightStyle(float f, int i, int i2, DefaultConstructorMarker defaultConstructorMarker) {
        this(f, i, i2);
    }

    public /* synthetic */ LineHeightStyle(float f, int i, DefaultConstructorMarker defaultConstructorMarker) {
        this(f, i);
    }

    public LineHeightStyle(float f, int i, int i2) {
        this.alignment = f;
        this.trim = i;
        this.mode = i2;
    }

    public LineHeightStyle(float f, int i) {
        this(f, i, Mode.Companion.m419getFixedlzQqcRY(), null);
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }
    }

    static {
        DefaultConstructorMarker defaultConstructorMarker = null;
        Companion = new Companion(defaultConstructorMarker);
        Default = new LineHeightStyle(Alignment.Companion.m414getProportionalPIaL0Z0(), Trim.Companion.m424getBothEVpEnUU(), Mode.Companion.m419getFixedlzQqcRY(), defaultConstructorMarker);
    }

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof LineHeightStyle)) {
            return false;
        }
        LineHeightStyle lineHeightStyle = (LineHeightStyle) obj;
        return Alignment.m410equalsimpl0(this.alignment, lineHeightStyle.alignment) && Trim.m421equalsimpl0(this.trim, lineHeightStyle.trim) && Mode.m416equalsimpl0(this.mode, lineHeightStyle.mode);
    }

    public int hashCode() {
        return (((Alignment.m411hashCodeimpl(this.alignment) * 31) + Trim.m422hashCodeimpl(this.trim)) * 31) + Mode.m417hashCodeimpl(this.mode);
    }

    public String toString() {
        return "LineHeightStyle(alignment=" + ((Object) Alignment.m412toStringimpl(this.alignment)) + ", trim=" + ((Object) Trim.m423toStringimpl(this.trim)) + ",mode=" + ((Object) Mode.m418toStringimpl(this.mode)) + ')';
    }

    public static final class Trim {
        public static final Companion Companion = new Companion(null);
        public static final int FirstLineTop = m420constructorimpl(1);
        public static final int LastLineBottom = m420constructorimpl(16);
        public static final int Both = m420constructorimpl(17);
        public static final int None = m420constructorimpl(0);

        /* renamed from: constructor-impl, reason: not valid java name */
        public static int m420constructorimpl(int i) {
            return i;
        }

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m421equalsimpl0(int i, int i2) {
            return i == i2;
        }

        /* renamed from: hashCode-impl, reason: not valid java name */
        public static int m422hashCodeimpl(int i) {
            return Integer.hashCode(i);
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m423toStringimpl(int i) {
            return i == FirstLineTop ? "LineHeightStyle.Trim.FirstLineTop" : i == LastLineBottom ? "LineHeightStyle.Trim.LastLineBottom" : i == Both ? "LineHeightStyle.Trim.Both" : i == None ? "LineHeightStyle.Trim.None" : "Invalid";
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getBoth-EVpEnUU, reason: not valid java name */
            public final int m424getBothEVpEnUU() {
                return Trim.Both;
            }

            /* renamed from: getNone-EVpEnUU, reason: not valid java name */
            public final int m425getNoneEVpEnUU() {
                return Trim.None;
            }
        }
    }

    public static final class Alignment {
        public static final Companion Companion = new Companion(null);
        public static final float Top = m409constructorimpl(0.0f);
        public static final float Center = m409constructorimpl(0.5f);
        public static final float Proportional = m409constructorimpl(-1.0f);
        public static final float Bottom = m409constructorimpl(1.0f);

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m410equalsimpl0(float f, float f2) {
            return Float.compare(f, f2) == 0;
        }

        /* renamed from: hashCode-impl, reason: not valid java name */
        public static int m411hashCodeimpl(float f) {
            return Float.hashCode(f);
        }

        /* renamed from: constructor-impl, reason: not valid java name */
        public static float m409constructorimpl(float f) {
            if (!((0.0f <= f && f <= 1.0f) || f == -1.0f)) {
                InlineClassHelperKt.throwIllegalStateException("topRatio should be in [0..1] range or -1");
            }
            return f;
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m412toStringimpl(float f) {
            if (f == Top) {
                return "LineHeightStyle.Alignment.Top";
            }
            if (f == Center) {
                return "LineHeightStyle.Alignment.Center";
            }
            if (f == Proportional) {
                return "LineHeightStyle.Alignment.Proportional";
            }
            if (f == Bottom) {
                return "LineHeightStyle.Alignment.Bottom";
            }
            return "LineHeightStyle.Alignment(topPercentage = " + f + ')';
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getCenter-PIaL0Z0, reason: not valid java name */
            public final float m413getCenterPIaL0Z0() {
                return Alignment.Center;
            }

            /* renamed from: getProportional-PIaL0Z0, reason: not valid java name */
            public final float m414getProportionalPIaL0Z0() {
                return Alignment.Proportional;
            }
        }
    }

    public static final class Mode {
        public static final Companion Companion = new Companion(null);
        public static final int Fixed = m415constructorimpl(0);
        public static final int Minimum = m415constructorimpl(1);
        public static final int Tight = m415constructorimpl(2);

        /* renamed from: constructor-impl, reason: not valid java name */
        public static int m415constructorimpl(int i) {
            return i;
        }

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m416equalsimpl0(int i, int i2) {
            return i == i2;
        }

        /* renamed from: hashCode-impl, reason: not valid java name */
        public static int m417hashCodeimpl(int i) {
            return Integer.hashCode(i);
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m418toStringimpl(int i) {
            return m416equalsimpl0(i, Fixed) ? "LineHeightStyle.Mode.Fixed" : m416equalsimpl0(i, Minimum) ? "LineHeightStyle.Mode.Minimum" : m416equalsimpl0(i, Tight) ? "LineHeightStyle.Mode.Tight" : "Invalid";
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getFixed-lzQqcRY, reason: not valid java name */
            public final int m419getFixedlzQqcRY() {
                return Mode.Fixed;
            }
        }
    }
}
