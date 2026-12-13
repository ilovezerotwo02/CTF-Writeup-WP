package androidx.compose.material3;

import androidx.compose.runtime.CompositionLocalKt;
import androidx.compose.runtime.ProvidableCompositionLocal;
import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class ShapesKt {
    public static final ProvidableCompositionLocal LocalShapes = CompositionLocalKt.staticCompositionLocalOf(new Function0() { // from class: androidx.compose.material3.ShapesKt$$ExternalSyntheticLambda0
        @Override // kotlin.jvm.functions.Function0
        public final Object invoke() {
            return ShapesKt.$r8$lambda$4ZXtMEbGIsN4h6XRMj4al6ha3oo();
        }
    });

    public static Shapes $r8$lambda$4ZXtMEbGIsN4h6XRMj4al6ha3oo() {
        return new Shapes(null, null, null, null, null, 31, null);
    }

    public static final ProvidableCompositionLocal getLocalShapes() {
        return LocalShapes;
    }
}
