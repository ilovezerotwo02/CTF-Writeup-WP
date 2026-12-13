package androidx.navigationevent;

import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline1;
import java.util.LinkedHashSet;
import java.util.Set;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public final class NavigationEventDispatcher {
    public static final Companion Companion = new Companion(null);
    public final Set childDispatchers;
    public final Set handlers;
    public final Set inputs;
    public boolean isDisposed;
    public boolean isEnabled;
    public final OnBackCompletedFallback onBackCompletedFallback;
    public NavigationEventDispatcher parent;
    public final NavigationEventProcessor sharedProcessor;

    public NavigationEventDispatcher(NavigationEventDispatcher navigationEventDispatcher, OnBackCompletedFallback onBackCompletedFallback) {
        NavigationEventProcessor navigationEventProcessor;
        this.parent = navigationEventDispatcher;
        this.onBackCompletedFallback = onBackCompletedFallback;
        this.isEnabled = true;
        this.sharedProcessor = (navigationEventDispatcher == null || (navigationEventProcessor = navigationEventDispatcher.sharedProcessor) == null) ? new NavigationEventProcessor() : navigationEventProcessor;
        this.childDispatchers = new LinkedHashSet();
        this.handlers = new LinkedHashSet();
        this.inputs = new LinkedHashSet();
        NavigationEventDispatcher navigationEventDispatcher2 = this.parent;
        if (navigationEventDispatcher2 != null) {
            navigationEventDispatcher2.childDispatchers.add(this);
        }
    }

    /* JADX WARN: 'this' call moved to the top of the method (can break code semantics) */
    public NavigationEventDispatcher(OnBackCompletedFallback onBackCompletedFallback) {
        this(null, onBackCompletedFallback);
        onBackCompletedFallback.getClass();
    }

    public final boolean isDisposed() {
        NavigationEventDispatcher navigationEventDispatcher = this.parent;
        if (navigationEventDispatcher == null || !navigationEventDispatcher.isDisposed()) {
            return this.isDisposed;
        }
        return true;
    }

    public final boolean isEnabled() {
        NavigationEventDispatcher navigationEventDispatcher = this.parent;
        if (navigationEventDispatcher == null || navigationEventDispatcher.isEnabled()) {
            return this.isEnabled;
        }
        return false;
    }

    public final void addInput(NavigationEventInput navigationEventInput) {
        navigationEventInput.getClass();
        checkInvariants();
        if (this.inputs.add(navigationEventInput)) {
            this.sharedProcessor.addInput(this, navigationEventInput, -1);
        }
    }

    public final void addInput(NavigationEventInput navigationEventInput, int i) {
        navigationEventInput.getClass();
        checkInvariants();
        if (i != 1 && i != 0) {
            throw new IllegalArgumentException(("Unsupported priority value: " + i).toString());
        }
        if (this.inputs.add(navigationEventInput)) {
            this.sharedProcessor.addInput(this, navigationEventInput, i);
        }
    }

    public final void dispatchOnStarted$navigationevent(NavigationEventInput navigationEventInput, int i, NavigationEvent navigationEvent) {
        navigationEventInput.getClass();
        checkInvariants();
        if (isEnabled()) {
            this.sharedProcessor.dispatchOnStarted(navigationEventInput, i, navigationEvent);
        }
    }

    public final void dispatchOnProgressed$navigationevent(NavigationEventInput navigationEventInput, int i, NavigationEvent navigationEvent) {
        navigationEventInput.getClass();
        navigationEvent.getClass();
        checkInvariants();
        if (isEnabled()) {
            this.sharedProcessor.dispatchOnProgressed(navigationEventInput, i, navigationEvent);
        }
    }

    public final void dispatchOnCompleted$navigationevent(NavigationEventInput navigationEventInput, int i) {
        navigationEventInput.getClass();
        checkInvariants();
        if (isEnabled()) {
            this.sharedProcessor.dispatchOnCompleted(navigationEventInput, i, this.onBackCompletedFallback);
        }
    }

    public final void dispatchOnCancelled$navigationevent(NavigationEventInput navigationEventInput, int i) {
        navigationEventInput.getClass();
        checkInvariants();
        if (isEnabled()) {
            this.sharedProcessor.dispatchOnCancelled(navigationEventInput, i);
        }
    }

    public final void checkInvariants() {
        if (isDisposed()) {
            Recreator$$ExternalSyntheticBUOutline1.m("This NavigationEventDispatcher has already been disposed and cannot be used.");
        }
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }
    }
}
