package androidx.compose.ui.text.style;

import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class TextDrawStyleKt {
    public static final float takeOrElse(float f, Function0 function0) {
        return Float.isNaN(f) ? ((Number) function0.invoke()).floatValue() : f;
    }
}
