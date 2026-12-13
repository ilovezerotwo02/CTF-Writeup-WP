package androidx.savedstate.internal;

import android.os.Bundle;
import androidx.core.os.BundleKt;
import androidx.lifecycle.Lifecycle;
import androidx.lifecycle.LifecycleEventObserver;
import androidx.lifecycle.LifecycleOwner;
import androidx.lifecycle.LifecycleRegistry$$ExternalSyntheticBUOutline0;
import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline1;
import androidx.savedstate.SavedStateReader;
import androidx.savedstate.SavedStateRegistry;
import androidx.savedstate.SavedStateRegistryOwner;
import androidx.savedstate.SavedStateWriter;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;
import kotlin.Pair;
import kotlin.TuplesKt;
import kotlin.Unit;
import kotlin.collections.MapsKt__MapsKt;
import kotlin.jvm.functions.Function0;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public final class SavedStateRegistryImpl {
    public static final Companion Companion = new Companion(null);
    public boolean attached;
    public boolean isAllowingSavingState;
    public boolean isRestored;
    public final Map keyToProviders;
    public final SynchronizedObject lock;
    public final Function0 onAttach;
    public final SavedStateRegistryOwner owner;
    public Bundle restoredState;

    public SavedStateRegistryImpl(SavedStateRegistryOwner savedStateRegistryOwner, Function0 function0) {
        savedStateRegistryOwner.getClass();
        function0.getClass();
        this.owner = savedStateRegistryOwner;
        this.onAttach = function0;
        this.lock = new SynchronizedObject();
        this.keyToProviders = new LinkedHashMap();
        this.isAllowingSavingState = true;
    }

    public final boolean isAllowingSavingState$savedstate() {
        return this.isAllowingSavingState;
    }

    public final void performSave$savedstate(Bundle bundle) {
        Pair[] pairArr;
        bundle.getClass();
        Map emptyMap = MapsKt__MapsKt.emptyMap();
        if (emptyMap.isEmpty()) {
            pairArr = new Pair[0];
        } else {
            ArrayList arrayList = new ArrayList(emptyMap.size());
            for (Map.Entry entry : emptyMap.entrySet()) {
                arrayList.add(TuplesKt.to((String) entry.getKey(), entry.getValue()));
            }
            pairArr = (Pair[]) arrayList.toArray(new Pair[0]);
        }
        Bundle bundleOf = BundleKt.bundleOf((Pair[]) Arrays.copyOf(pairArr, pairArr.length));
        Bundle m474constructorimpl = SavedStateWriter.m474constructorimpl(bundleOf);
        Bundle bundle2 = this.restoredState;
        if (bundle2 != null) {
            SavedStateWriter.m475putAllimpl(m474constructorimpl, bundle2);
        }
        synchronized (this.lock) {
            try {
                for (Map.Entry entry2 : this.keyToProviders.entrySet()) {
                    SavedStateWriter.m476putSavedStateimpl(m474constructorimpl, (String) entry2.getKey(), ((SavedStateRegistry.SavedStateProvider) entry2.getValue()).saveState());
                }
                Unit unit = Unit.INSTANCE;
            } catch (Throwable th) {
                throw th;
            }
        }
        if (SavedStateReader.m472isEmptyimpl(SavedStateReader.m467constructorimpl(bundleOf))) {
            return;
        }
        SavedStateWriter.m476putSavedStateimpl(SavedStateWriter.m474constructorimpl(bundle), "androidx.lifecycle.BundlableSavedStateRegistry.key", bundleOf);
    }

    public final Bundle consumeRestoredStateForKey(String str) {
        str.getClass();
        if (!this.isRestored) {
            Recreator$$ExternalSyntheticBUOutline1.m("You can 'consumeRestoredStateForKey' only after the corresponding component has moved to the 'CREATED' state");
            return null;
        }
        Bundle bundle = this.restoredState;
        if (bundle == null) {
            return null;
        }
        Bundle m467constructorimpl = SavedStateReader.m467constructorimpl(bundle);
        Bundle m469getSavedStateimpl = SavedStateReader.m468containsimpl(m467constructorimpl, str) ? SavedStateReader.m469getSavedStateimpl(m467constructorimpl, str) : null;
        SavedStateWriter.m478removeimpl(SavedStateWriter.m474constructorimpl(bundle), str);
        if (SavedStateReader.m472isEmptyimpl(SavedStateReader.m467constructorimpl(bundle))) {
            this.restoredState = null;
        }
        return m469getSavedStateimpl;
    }

    public final void registerSavedStateProvider(String str, SavedStateRegistry.SavedStateProvider savedStateProvider) {
        str.getClass();
        savedStateProvider.getClass();
        synchronized (this.lock) {
            if (!this.keyToProviders.containsKey(str)) {
                this.keyToProviders.put(str, savedStateProvider);
                Unit unit = Unit.INSTANCE;
            } else {
                throw new IllegalArgumentException("SavedStateProvider with the given key is already registered");
            }
        }
    }

    public final SavedStateRegistry.SavedStateProvider getSavedStateProvider(String str) {
        SavedStateRegistry.SavedStateProvider savedStateProvider;
        str.getClass();
        synchronized (this.lock) {
            Iterator it = this.keyToProviders.entrySet().iterator();
            do {
                savedStateProvider = null;
                if (!it.hasNext()) {
                    break;
                }
                Map.Entry entry = (Map.Entry) it.next();
                String str2 = (String) entry.getKey();
                SavedStateRegistry.SavedStateProvider savedStateProvider2 = (SavedStateRegistry.SavedStateProvider) entry.getValue();
                if (Intrinsics.areEqual(str2, str)) {
                    savedStateProvider = savedStateProvider2;
                }
            } while (savedStateProvider == null);
        }
        return savedStateProvider;
    }

    public final void performAttach() {
        if (this.owner.getLifecycle().getCurrentState() != Lifecycle.State.INITIALIZED) {
            Recreator$$ExternalSyntheticBUOutline1.m("Restarter must be created only during owner's initialization stage");
        } else {
            if (this.attached) {
                Recreator$$ExternalSyntheticBUOutline1.m("SavedStateRegistry was already attached.");
                return;
            }
            this.onAttach.invoke();
            this.owner.getLifecycle().addObserver(new LifecycleEventObserver() { // from class: androidx.savedstate.internal.SavedStateRegistryImpl$$ExternalSyntheticLambda0
                @Override // androidx.lifecycle.LifecycleEventObserver
                public final void onStateChanged(LifecycleOwner lifecycleOwner, Lifecycle.Event event) {
                    SavedStateRegistryImpl.m479$r8$lambda$6xnOyEL_uTccN7fW0CY8JkIxHI(SavedStateRegistryImpl.this, lifecycleOwner, event);
                }
            });
            this.attached = true;
        }
    }

    /* renamed from: $r8$lambda$6xnOyEL_uTccN7fW0CY8JkIx-HI, reason: not valid java name */
    public static void m479$r8$lambda$6xnOyEL_uTccN7fW0CY8JkIxHI(SavedStateRegistryImpl savedStateRegistryImpl, LifecycleOwner lifecycleOwner, Lifecycle.Event event) {
        lifecycleOwner.getClass();
        event.getClass();
        if (event == Lifecycle.Event.ON_START) {
            savedStateRegistryImpl.isAllowingSavingState = true;
        } else if (event == Lifecycle.Event.ON_STOP) {
            savedStateRegistryImpl.isAllowingSavingState = false;
        }
    }

    public final void performRestore$savedstate(Bundle bundle) {
        if (!this.attached) {
            performAttach();
        }
        if (this.owner.getLifecycle().getCurrentState().isAtLeast(Lifecycle.State.STARTED)) {
            LifecycleRegistry$$ExternalSyntheticBUOutline0.m("performRestore cannot be called when owner is ", this.owner.getLifecycle().getCurrentState());
            return;
        }
        if (this.isRestored) {
            Recreator$$ExternalSyntheticBUOutline1.m("SavedStateRegistry was already restored.");
            return;
        }
        Bundle bundle2 = null;
        if (bundle != null) {
            Bundle m467constructorimpl = SavedStateReader.m467constructorimpl(bundle);
            if (SavedStateReader.m468containsimpl(m467constructorimpl, "androidx.lifecycle.BundlableSavedStateRegistry.key")) {
                bundle2 = SavedStateReader.m469getSavedStateimpl(m467constructorimpl, "androidx.lifecycle.BundlableSavedStateRegistry.key");
            }
        }
        this.restoredState = bundle2;
        this.isRestored = true;
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }
    }
}
