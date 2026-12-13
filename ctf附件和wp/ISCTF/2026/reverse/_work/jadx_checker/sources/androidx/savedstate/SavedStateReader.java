package androidx.savedstate;

import android.os.Bundle;
import java.util.List;
import java.util.Map;
import kotlin.KotlinNothingValueException;
import kotlin.collections.MapsKt__MapsJVMKt;

/* loaded from: classes.dex */
public abstract class SavedStateReader {
    /* renamed from: constructor-impl, reason: not valid java name */
    public static Bundle m467constructorimpl(Bundle bundle) {
        bundle.getClass();
        return bundle;
    }

    /* renamed from: getStringListOrNull-impl, reason: not valid java name */
    public static final List m471getStringListOrNullimpl(Bundle bundle, String str) {
        str.getClass();
        return bundle.getStringArrayList(str);
    }

    /* renamed from: getSavedState-impl, reason: not valid java name */
    public static final Bundle m469getSavedStateimpl(Bundle bundle, String str) {
        str.getClass();
        Bundle bundle2 = bundle.getBundle(str);
        if (bundle2 != null) {
            return bundle2;
        }
        SavedStateReaderKt.keyOrValueNotFoundError(str);
        throw new KotlinNothingValueException();
    }

    /* renamed from: getSavedStateOrNull-impl, reason: not valid java name */
    public static final Bundle m470getSavedStateOrNullimpl(Bundle bundle, String str) {
        str.getClass();
        return bundle.getBundle(str);
    }

    /* renamed from: isEmpty-impl, reason: not valid java name */
    public static final boolean m472isEmptyimpl(Bundle bundle) {
        return bundle.isEmpty();
    }

    /* renamed from: contains-impl, reason: not valid java name */
    public static final boolean m468containsimpl(Bundle bundle, String str) {
        str.getClass();
        return bundle.containsKey(str);
    }

    /* renamed from: toMap-impl, reason: not valid java name */
    public static final Map m473toMapimpl(Bundle bundle) {
        Map createMapBuilder = MapsKt__MapsJVMKt.createMapBuilder(bundle.size());
        for (String str : bundle.keySet()) {
            str.getClass();
            createMapBuilder.put(str, bundle.get(str));
        }
        return MapsKt__MapsJVMKt.build(createMapBuilder);
    }
}
