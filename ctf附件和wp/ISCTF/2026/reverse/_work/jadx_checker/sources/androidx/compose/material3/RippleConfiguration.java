package androidx.compose.material3;

import androidx.compose.material.ripple.RippleAlpha;
import androidx.compose.ui.graphics.Color;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public final class RippleConfiguration {
    public final long color;

    public /* synthetic */ RippleConfiguration(long j, RippleAlpha rippleAlpha, DefaultConstructorMarker defaultConstructorMarker) {
        this(j, rippleAlpha);
    }

    public RippleConfiguration(long j, RippleAlpha rippleAlpha) {
        this.color = j;
    }

    public /* synthetic */ RippleConfiguration(long j, RippleAlpha rippleAlpha, int i, DefaultConstructorMarker defaultConstructorMarker) {
        this((i & 1) != 0 ? Color.Companion.m317getUnspecified0d7_KjU() : j, (i & 2) != 0 ? null : rippleAlpha, null);
    }

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        return (obj instanceof RippleConfiguration) && Color.m307equalsimpl0(this.color, ((RippleConfiguration) obj).color) && Intrinsics.areEqual(null, null);
    }

    public int hashCode() {
        return Color.m313hashCodeimpl(this.color) * 31;
    }

    public String toString() {
        return "RippleConfiguration(color=" + ((Object) Color.m314toStringimpl(this.color)) + ", rippleAlpha=null)";
    }
}
