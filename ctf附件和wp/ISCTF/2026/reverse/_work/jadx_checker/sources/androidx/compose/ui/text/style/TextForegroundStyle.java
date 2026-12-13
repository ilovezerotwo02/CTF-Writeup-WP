package androidx.compose.ui.text.style;

import androidx.compose.ui.graphics.Brush;
import androidx.compose.ui.graphics.Color;
import kotlin.jvm.functions.Function0;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public interface TextForegroundStyle {
    public static final Companion Companion = Companion.$$INSTANCE;

    static TextForegroundStyle $r8$lambda$E028q3rV8Q8FnWvK7I0PlKQTwyo(TextForegroundStyle textForegroundStyle) {
        return textForegroundStyle;
    }

    float getAlpha();

    Brush getBrush();

    /* renamed from: getColor-0d7_KjU */
    long mo378getColor0d7_KjU();

    default TextForegroundStyle merge(TextForegroundStyle textForegroundStyle) {
        float takeOrElse;
        boolean z = textForegroundStyle instanceof BrushStyle;
        if (!z || !(this instanceof BrushStyle)) {
            return (!z || (this instanceof BrushStyle)) ? (z || !(this instanceof BrushStyle)) ? textForegroundStyle.takeOrElse(new Function0() { // from class: androidx.compose.ui.text.style.TextForegroundStyle$$ExternalSyntheticLambda1
                @Override // kotlin.jvm.functions.Function0
                public final Object invoke() {
                    return TextForegroundStyle.$r8$lambda$E028q3rV8Q8FnWvK7I0PlKQTwyo(TextForegroundStyle.this);
                }
            }) : this : textForegroundStyle;
        }
        BrushStyle brushStyle = (BrushStyle) textForegroundStyle;
        brushStyle.getValue();
        takeOrElse = TextDrawStyleKt.takeOrElse(brushStyle.getAlpha(), new Function0() { // from class: androidx.compose.ui.text.style.TextForegroundStyle$$ExternalSyntheticLambda0
            @Override // kotlin.jvm.functions.Function0
            public final Object invoke() {
                float alpha;
                alpha = ((BrushStyle) TextForegroundStyle.this).getAlpha();
                return Float.valueOf(alpha);
            }
        });
        return new BrushStyle(null, takeOrElse);
    }

    default TextForegroundStyle takeOrElse(Function0 function0) {
        return !Intrinsics.areEqual(this, Unspecified.INSTANCE) ? this : (TextForegroundStyle) function0.invoke();
    }

    public static final class Unspecified implements TextForegroundStyle {
        public static final Unspecified INSTANCE = new Unspecified();

        @Override // androidx.compose.ui.text.style.TextForegroundStyle
        public float getAlpha() {
            return Float.NaN;
        }

        @Override // androidx.compose.ui.text.style.TextForegroundStyle
        public Brush getBrush() {
            return null;
        }

        @Override // androidx.compose.ui.text.style.TextForegroundStyle
        /* renamed from: getColor-0d7_KjU */
        public long mo378getColor0d7_KjU() {
            return Color.Companion.m317getUnspecified0d7_KjU();
        }
    }

    public static final class Companion {
        public static final /* synthetic */ Companion $$INSTANCE = new Companion();

        /* renamed from: from-8_81llA, reason: not valid java name */
        public final TextForegroundStyle m436from8_81llA(long j) {
            return j != 16 ? new ColorStyle(j, null) : Unspecified.INSTANCE;
        }
    }
}
