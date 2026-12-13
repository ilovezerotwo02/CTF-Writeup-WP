package androidx.savedstate;

import android.os.Bundle;
import java.util.List;

/* loaded from: classes.dex */
public abstract class SavedStateWriter {
    /* renamed from: constructor-impl, reason: not valid java name */
    public static Bundle m474constructorimpl(Bundle bundle) {
        bundle.getClass();
        return bundle;
    }

    /* renamed from: putStringList-impl, reason: not valid java name */
    public static final void m477putStringListimpl(Bundle bundle, String str, List list) {
        str.getClass();
        list.getClass();
        bundle.putStringArrayList(str, SavedStateWriterKt.toArrayListUnsafe(list));
    }

    /* renamed from: putSavedState-impl, reason: not valid java name */
    public static final void m476putSavedStateimpl(Bundle bundle, String str, Bundle bundle2) {
        str.getClass();
        bundle2.getClass();
        bundle.putBundle(str, bundle2);
    }

    /* renamed from: putAll-impl, reason: not valid java name */
    public static final void m475putAllimpl(Bundle bundle, Bundle bundle2) {
        bundle2.getClass();
        bundle.putAll(bundle2);
    }

    /* renamed from: remove-impl, reason: not valid java name */
    public static final void m478removeimpl(Bundle bundle, String str) {
        str.getClass();
        bundle.remove(str);
    }
}
