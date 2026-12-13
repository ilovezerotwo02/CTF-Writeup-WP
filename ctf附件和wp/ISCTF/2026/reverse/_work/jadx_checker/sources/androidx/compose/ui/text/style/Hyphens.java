package androidx.compose.ui.text.style;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class Hyphens {
    public static final Companion Companion = new Companion(null);
    public static final int None = m379constructorimpl(1);
    public static final int Auto = m379constructorimpl(2);
    public static final int Unspecified = m379constructorimpl(0);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m379constructorimpl(int i) {
        return i;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m380equalsimpl0(int i, int i2) {
        return i == i2;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m381hashCodeimpl(int i) {
        return Integer.hashCode(i);
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-vmbZdU8, reason: not valid java name */
        public final int m383getUnspecifiedvmbZdU8() {
            return Hyphens.Unspecified;
        }
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m382toStringimpl(int i) {
        return m380equalsimpl0(i, None) ? "Hyphens.None" : m380equalsimpl0(i, Auto) ? "Hyphens.Auto" : m380equalsimpl0(i, Unspecified) ? "Hyphens.Unspecified" : "Invalid";
    }
}
