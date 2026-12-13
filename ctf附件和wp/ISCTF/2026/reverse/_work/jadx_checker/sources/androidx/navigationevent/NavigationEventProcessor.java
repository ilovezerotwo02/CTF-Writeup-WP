package androidx.navigationevent;

import androidx.compose.runtime.internal.ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0;
import androidx.navigationevent.NavigationEventTransitionState;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.Set;
import kotlin.collections.ArrayDeque;
import kotlin.jvm.internal.Intrinsics;
import kotlinx.coroutines.flow.FlowKt;
import kotlinx.coroutines.flow.MutableStateFlow;
import kotlinx.coroutines.flow.StateFlow;
import kotlinx.coroutines.flow.StateFlowKt;

/* loaded from: classes.dex */
public final class NavigationEventProcessor {
    public final MutableStateFlow _history;
    public final MutableStateFlow _transitionState;
    public final ArrayDeque defaultHandlers;
    public final Set defaultInputs;
    public boolean hasEnabledAnyHandlers;
    public boolean hasEnabledDefaultHandlers;
    public boolean hasEnabledOverlayHandlers;
    public final StateFlow history;
    public int inProgressDirection;
    public NavigationEventInput inProgressInput;
    public final ArrayDeque overlayHandlers;
    public final Set overlayInputs;
    public final StateFlow transitionState;
    public final Set unspecifiedInputs;

    public NavigationEventProcessor() {
        MutableStateFlow MutableStateFlow = StateFlowKt.MutableStateFlow(NavigationEventTransitionState.Idle.INSTANCE);
        this._transitionState = MutableStateFlow;
        this.transitionState = FlowKt.asStateFlow(MutableStateFlow);
        MutableStateFlow MutableStateFlow2 = StateFlowKt.MutableStateFlow(new NavigationEventHistory());
        this._history = MutableStateFlow2;
        this.history = FlowKt.asStateFlow(MutableStateFlow2);
        this.overlayHandlers = new ArrayDeque();
        this.defaultHandlers = new ArrayDeque();
        this.unspecifiedInputs = new LinkedHashSet();
        this.defaultInputs = new LinkedHashSet();
        this.overlayInputs = new LinkedHashSet();
    }

    public final void addInput(NavigationEventDispatcher navigationEventDispatcher, NavigationEventInput navigationEventInput, int i) {
        Set set;
        boolean z;
        navigationEventDispatcher.getClass();
        navigationEventInput.getClass();
        if (navigationEventInput.getDispatcher$navigationevent() != null) {
            StringBuilder sb = new StringBuilder("Input '");
            sb.append(navigationEventInput);
            NavigationEventDispatcher dispatcher$navigationevent = navigationEventInput.getDispatcher$navigationevent();
            sb.append("' is already added to dispatcher ");
            sb.append(dispatcher$navigationevent);
            sb.append('.');
            throw new IllegalArgumentException(sb.toString().toString());
        }
        if (i == 0) {
            set = this.overlayInputs;
        } else if (i == 1) {
            set = this.defaultInputs;
        } else {
            set = this.unspecifiedInputs;
        }
        set.add(navigationEventInput);
        navigationEventInput.setDispatcher$navigationevent(navigationEventDispatcher);
        navigationEventInput.doOnAdded$navigationevent(navigationEventDispatcher);
        navigationEventInput.doOnHistoryChanged$navigationevent((NavigationEventHistory) this.history.getValue());
        if (i == 0) {
            z = this.hasEnabledOverlayHandlers;
        } else if (i == 1) {
            z = this.hasEnabledDefaultHandlers;
        } else {
            z = this.hasEnabledAnyHandlers;
        }
        navigationEventInput.doOnHasEnabledHandlersChanged$navigationevent(z);
    }

    public final void dispatchOnStarted(NavigationEventInput navigationEventInput, int i, NavigationEvent navigationEvent) {
        navigationEventInput.getClass();
        if (this.inProgressDirection != 0) {
            return;
        }
        resolveEnabledHandler(i);
        this.inProgressDirection = i;
        this.inProgressInput = navigationEventInput;
        if (navigationEvent != null) {
            this._transitionState.setValue(new NavigationEventTransitionState.InProgress(navigationEvent, i));
        }
    }

    public final void dispatchOnProgressed(NavigationEventInput navigationEventInput, int i, NavigationEvent navigationEvent) {
        navigationEventInput.getClass();
        navigationEvent.getClass();
        if (Intrinsics.areEqual(navigationEventInput, this.inProgressInput) && i == this.inProgressDirection) {
            resolveEnabledHandler(i);
            this._transitionState.setValue(new NavigationEventTransitionState.InProgress(navigationEvent, i));
        }
    }

    public final void dispatchOnCompleted(NavigationEventInput navigationEventInput, int i, OnBackCompletedFallback onBackCompletedFallback) {
        navigationEventInput.getClass();
        if (Intrinsics.areEqual(navigationEventInput, this.inProgressInput) && i == this.inProgressDirection) {
            resolveEnabledHandler(i);
            this.inProgressDirection = 0;
            this.inProgressInput = null;
            if (i == -1 && onBackCompletedFallback != null) {
                onBackCompletedFallback.onBackCompletedFallback();
            }
            this._transitionState.setValue(NavigationEventTransitionState.Idle.INSTANCE);
        }
    }

    public final void dispatchOnCancelled(NavigationEventInput navigationEventInput, int i) {
        navigationEventInput.getClass();
        if (Intrinsics.areEqual(navigationEventInput, this.inProgressInput) && i == this.inProgressDirection) {
            resolveEnabledHandler(i);
            this.inProgressDirection = 0;
            this.inProgressInput = null;
            this._transitionState.setValue(NavigationEventTransitionState.Idle.INSTANCE);
        }
    }

    public final NavigationEventHandler resolveEnabledHandler(int i) {
        if (i == -1) {
            Iterator<E> it = this.overlayHandlers.iterator();
            if (it.hasNext()) {
                ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it.next());
                throw null;
            }
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
            Iterator<E> it2 = this.defaultHandlers.iterator();
            if (it2.hasNext()) {
                ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it2.next());
                throw null;
            }
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
            return null;
        }
        if (i == 0) {
            Iterator<E> it3 = this.overlayHandlers.iterator();
            if (it3.hasNext()) {
                ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it3.next());
                throw null;
            }
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
            Iterator<E> it4 = this.defaultHandlers.iterator();
            if (it4.hasNext()) {
                ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it4.next());
                throw null;
            }
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
            return null;
        }
        if (i != 1) {
            throw new IllegalStateException(("Unsupported direction: '" + i + "'.").toString());
        }
        Iterator<E> it5 = this.overlayHandlers.iterator();
        if (it5.hasNext()) {
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it5.next());
            throw null;
        }
        ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
        Iterator<E> it6 = this.defaultHandlers.iterator();
        if (it6.hasNext()) {
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(it6.next());
            throw null;
        }
        ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(null);
        return null;
    }
}
