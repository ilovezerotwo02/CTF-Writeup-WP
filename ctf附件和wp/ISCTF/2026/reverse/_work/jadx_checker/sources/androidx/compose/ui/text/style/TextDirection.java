package androidx.compose.ui.text.style;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class TextDirection {
    public static final Companion Companion = new Companion(null);
    public static final int Ltr = m431constructorimpl(1);
    public static final int Rtl = m431constructorimpl(2);
    public static final int Content = m431constructorimpl(3);
    public static final int ContentOrLtr = m431constructorimpl(4);
    public static final int ContentOrRtl = m431constructorimpl(5);
    public static final int Unspecified = m431constructorimpl(0);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m431constructorimpl(int i) {
        return i;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m432equalsimpl0(int i, int i2) {
        return i == i2;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m433hashCodeimpl(int i) {
        return Integer.hashCode(i);
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m434toStringimpl(int i) {
        return m432equalsimpl0(i, Ltr) ? "Ltr" : m432equalsimpl0(i, Rtl) ? "Rtl" : m432equalsimpl0(i, Content) ? "Content" : m432equalsimpl0(i, ContentOrLtr) ? "ContentOrLtr" : m432equalsimpl0(i, ContentOrRtl) ? "ContentOrRtl" : m432equalsimpl0(i, Unspecified) ? "Unspecified" : "Invalid";
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-s_7X-co, reason: not valid java name */
        public final int m435getUnspecifieds_7Xco() {
            return TextDirection.Unspecified;
        }
    }
}
