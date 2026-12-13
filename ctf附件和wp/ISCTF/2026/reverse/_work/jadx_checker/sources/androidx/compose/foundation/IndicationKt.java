package androidx.compose.foundation;

import androidx.compose.runtime.CompositionLocalKt;
import androidx.compose.runtime.ProvidableCompositionLocal;
import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class IndicationKt {
    public static final ProvidableCompositionLocal LocalIndication = CompositionLocalKt.compositionLocalOf$default(null, new Function0() { // from class: androidx.compose.foundation.IndicationKt$$ExternalSyntheticLambda0
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            Indication indication;
            indication = DefaultDebugIndication.INSTANCE;
            return indication;
        }
    }, 1, null);

    public static final ProvidableCompositionLocal getLocalIndication() {
        return LocalIndication;
    }
}
