package androidx.compose.ui.text.style;

import androidx.compose.ui.graphics.Brush;
import androidx.compose.ui.graphics.Color;
import androidx.compose.ui.graphics.ShaderBrush;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public final class BrushStyle implements TextForegroundStyle {
    public final float alpha;

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (obj instanceof BrushStyle) {
            return Intrinsics.areEqual(null, null) && Float.compare(this.alpha, ((BrushStyle) obj).alpha) == 0;
        }
        return false;
    }

    @Override // androidx.compose.ui.text.style.TextForegroundStyle
    public Brush getBrush() {
        return null;
    }

    public final ShaderBrush getValue() {
        return null;
    }

    public int hashCode() {
        throw null;
    }

    public String toString() {
        return "BrushStyle(value=null, alpha=" + this.alpha + ')';
    }

    public BrushStyle(ShaderBrush shaderBrush, float f) {
        this.alpha = f;
    }

    @Override // androidx.compose.ui.text.style.TextForegroundStyle
    public float getAlpha() {
        return this.alpha;
    }

    @Override // androidx.compose.ui.text.style.TextForegroundStyle
    /* renamed from: getColor-0d7_KjU, reason: not valid java name */
    public long mo378getColor0d7_KjU() {
        return Color.Companion.m317getUnspecified0d7_KjU();
    }
}
