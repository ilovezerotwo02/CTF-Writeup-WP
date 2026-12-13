package androidx.compose.material3;

import androidx.compose.foundation.IndicationNodeFactory;
import androidx.compose.runtime.CompositionLocalKt;
import androidx.compose.runtime.ProvidableCompositionLocal;
import androidx.compose.ui.graphics.Color;
import androidx.compose.ui.unit.Dp;
import kotlin.jvm.functions.Function0;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class RippleKt {
    public static final RippleNodeFactory DefaultBoundedRipple;
    public static final RippleNodeFactory DefaultUnboundedRipple;
    public static final ProvidableCompositionLocal LocalRippleConfiguration = CompositionLocalKt.compositionLocalOf$default(null, new Function0() { // from class: androidx.compose.material3.RippleKt$$ExternalSyntheticLambda0
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            return RippleKt.m21$r8$lambda$q2pqrDkKdU8pTDC4Y1ndqpqgds();
        }
    }, 1, null);

    /* renamed from: ripple-H2RKhps$default, reason: not valid java name */
    public static /* synthetic */ IndicationNodeFactory m23rippleH2RKhps$default(boolean z, float f, long j, int i, Object obj) {
        if ((i & 1) != 0) {
            z = true;
        }
        if ((i & 2) != 0) {
            f = Dp.Companion.m440getUnspecifiedD9Ej5fM();
        }
        if ((i & 4) != 0) {
            j = Color.Companion.m317getUnspecified0d7_KjU();
        }
        return m22rippleH2RKhps(z, f, j);
    }

    /* renamed from: ripple-H2RKhps, reason: not valid java name */
    public static final IndicationNodeFactory m22rippleH2RKhps(boolean z, float f, long j) {
        if (Dp.m438equalsimpl0(f, Dp.Companion.m440getUnspecifiedD9Ej5fM()) && Color.m307equalsimpl0(j, Color.Companion.m317getUnspecified0d7_KjU())) {
            return z ? DefaultBoundedRipple : DefaultUnboundedRipple;
        }
        return new RippleNodeFactory(z, f, j, (DefaultConstructorMarker) null);
    }

    static {
        Dp.Companion companion = Dp.Companion;
        float m440getUnspecifiedD9Ej5fM = companion.m440getUnspecifiedD9Ej5fM();
        Color.Companion companion2 = Color.Companion;
        DefaultBoundedRipple = new RippleNodeFactory(true, m440getUnspecifiedD9Ej5fM, companion2.m317getUnspecified0d7_KjU(), (DefaultConstructorMarker) null);
        DefaultUnboundedRipple = new RippleNodeFactory(false, companion.m440getUnspecifiedD9Ej5fM(), companion2.m317getUnspecified0d7_KjU(), (DefaultConstructorMarker) null);
    }

    /* renamed from: $r8$lambda$q2pqrDkKd-U8pTDC4Y1ndqpqgds, reason: not valid java name */
    public static RippleConfiguration m21$r8$lambda$q2pqrDkKdU8pTDC4Y1ndqpqgds() {
        return new RippleConfiguration(0L, null, 3, null);
    }
}
