package androidx.compose.runtime;

import kotlin.KotlinNothingValueException;
import kotlin.jvm.functions.Function0;
import kotlin.jvm.functions.Function1;

/* loaded from: classes.dex */
public final class ComputedProvidableCompositionLocal extends ProvidableCompositionLocal {
    public final ComputedValueHolder defaultValueHolder;

    public ComputedProvidableCompositionLocal(Function1 function1) {
        super(new Function0() { // from class: androidx.compose.runtime.ComputedProvidableCompositionLocal$$ExternalSyntheticLambda0
            @Override // kotlin.jvm.functions.Function0
            public final Object invoke() {
                return ComputedProvidableCompositionLocal.m300$r8$lambda$uWu9_wwZaM3cr4PlGlPiY2eJU();
            }
        });
        this.defaultValueHolder = new ComputedValueHolder(function1);
    }

    /* renamed from: $r8$lambda$-uWu9_wwZaM3cr4PlGlPiY2-eJU, reason: not valid java name */
    public static Object m300$r8$lambda$uWu9_wwZaM3cr4PlGlPiY2eJU() {
        ComposerKt.composeRuntimeError("Unexpected call to default provider");
        throw new KotlinNothingValueException();
    }

    @Override // androidx.compose.runtime.ProvidableCompositionLocal
    public ProvidedValue defaultProvidedValue$runtime(Object obj) {
        return new ProvidedValue(this, obj, obj == null, null, null, null, true);
    }
}
