package androidx.compose.runtime;

import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class ProvidableCompositionLocal extends CompositionLocal {
    public abstract ProvidedValue defaultProvidedValue$runtime(Object obj);

    public ProvidableCompositionLocal(Function0 function0) {
        super(function0, null);
    }

    public final ProvidedValue provides(Object obj) {
        return defaultProvidedValue$runtime(obj);
    }
}
