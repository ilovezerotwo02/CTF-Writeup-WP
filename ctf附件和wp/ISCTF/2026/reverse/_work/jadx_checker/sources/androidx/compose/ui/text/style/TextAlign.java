package androidx.compose.ui.text.style;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class TextAlign {
    public static final Companion Companion = new Companion(null);
    public static final int Left = m426constructorimpl(1);
    public static final int Right = m426constructorimpl(2);
    public static final int Center = m426constructorimpl(3);
    public static final int Justify = m426constructorimpl(4);
    public static final int Start = m426constructorimpl(5);
    public static final int End = m426constructorimpl(6);
    public static final int Unspecified = m426constructorimpl(0);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m426constructorimpl(int i) {
        return i;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m427equalsimpl0(int i, int i2) {
        return i == i2;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m428hashCodeimpl(int i) {
        return Integer.hashCode(i);
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m429toStringimpl(int i) {
        return m427equalsimpl0(i, Left) ? "Left" : m427equalsimpl0(i, Right) ? "Right" : m427equalsimpl0(i, Center) ? "Center" : m427equalsimpl0(i, Justify) ? "Justify" : m427equalsimpl0(i, Start) ? "Start" : m427equalsimpl0(i, End) ? "End" : m427equalsimpl0(i, Unspecified) ? "Unspecified" : "Invalid";
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-e0LSkKk, reason: not valid java name */
        public final int m430getUnspecifiede0LSkKk() {
            return TextAlign.Unspecified;
        }
    }
}
