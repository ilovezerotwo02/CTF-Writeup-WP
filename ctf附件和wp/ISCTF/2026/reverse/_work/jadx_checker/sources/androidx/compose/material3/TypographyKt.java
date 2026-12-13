package androidx.compose.material3;

import androidx.compose.runtime.CompositionLocalKt;
import androidx.compose.runtime.ProvidableCompositionLocal;
import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class TypographyKt {
    public static final ProvidableCompositionLocal LocalTypography = CompositionLocalKt.staticCompositionLocalOf(new Function0() { // from class: androidx.compose.material3.TypographyKt$$ExternalSyntheticLambda0
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            return TypographyKt.$r8$lambda$8mpOFH9czLLBXUsu4Dr4skTts1k();
        }
    });

    public static Typography $r8$lambda$8mpOFH9czLLBXUsu4Dr4skTts1k() {
        return new Typography(null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, 32767, null);
    }

    public static final ProvidableCompositionLocal getLocalTypography() {
        return LocalTypography;
    }
}
