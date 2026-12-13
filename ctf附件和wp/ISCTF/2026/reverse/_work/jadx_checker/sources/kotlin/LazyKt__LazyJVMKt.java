package kotlin;

import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public abstract class LazyKt__LazyJVMKt {
    public static Lazy lazy(Function0 function0) {
        function0.getClass();
        return new SynchronizedLazyImpl(function0, null, 2, null);
    }
}
