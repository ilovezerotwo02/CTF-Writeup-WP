package androidx.compose.ui.unit;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class Dp implements Comparable {
    public static final Companion Companion = new Companion(null);
    public static final float Hairline = m437constructorimpl(0.0f);
    public static final float Infinity = m437constructorimpl(Float.POSITIVE_INFINITY);
    public static final float Unspecified = m437constructorimpl(Float.NaN);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static float m437constructorimpl(float f) {
        return f;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m438equalsimpl0(float f, float f2) {
        return Float.compare(f, f2) == 0;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m439hashCodeimpl(float f) {
        return Float.hashCode(f);
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-D9Ej5fM, reason: not valid java name */
        public final float m440getUnspecifiedD9Ej5fM() {
            return Dp.Unspecified;
        }
    }
}
