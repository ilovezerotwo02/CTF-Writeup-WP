package kotlin.collections;

import java.util.Collections;
import java.util.Set;

/* loaded from: classes.dex */
public abstract class SetsKt__SetsJVMKt {
    public static final Set setOf(Object obj) {
        Set singleton = Collections.singleton(obj);
        singleton.getClass();
        return singleton;
    }
}
