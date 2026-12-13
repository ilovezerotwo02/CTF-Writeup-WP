package androidx.compose.ui.graphics.colorspace;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class RenderIntent {
    public static final Companion Companion = new Companion(null);
    public static final int Perceptual = m336constructorimpl(0);
    public static final int Relative = m336constructorimpl(1);
    public static final int Saturation = m336constructorimpl(2);
    public static final int Absolute = m336constructorimpl(3);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m336constructorimpl(int i) {
        return i;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m337equalsimpl0(int i, int i2) {
        return i == i2;
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getPerceptual-uksYyKA, reason: not valid java name */
        public final int m339getPerceptualuksYyKA() {
            return RenderIntent.Perceptual;
        }

        /* renamed from: getRelative-uksYyKA, reason: not valid java name */
        public final int m340getRelativeuksYyKA() {
            return RenderIntent.Relative;
        }

        /* renamed from: getAbsolute-uksYyKA, reason: not valid java name */
        public final int m338getAbsoluteuksYyKA() {
            return RenderIntent.Absolute;
        }
    }
}
