package androidx.lifecycle;

import androidx.lifecycle.Lifecycle;
import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline1;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import kotlin.Unit;
import kotlin.collections.CollectionsKt__MutableCollectionsKt;
import kotlin.jvm.functions.Function1;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlinx.coroutines.flow.MutableStateFlow;
import kotlinx.coroutines.flow.StateFlowKt;

/* loaded from: classes.dex */
public class LifecycleRegistry extends Lifecycle {
    public static final Companion Companion = new Companion(null);
    public final MutableStateFlow _currentStateFlow;
    public int addingObserverCounter;
    public final boolean enforceMainThread;
    public boolean handlingEvent;
    public final WeakReference lifecycleOwner;
    public boolean newEventOccurred;
    public FastSafeIterableMap observerMap;
    public List parentStates;
    public Lifecycle.State state;

    public LifecycleRegistry(LifecycleOwner lifecycleOwner, boolean z) {
        this.enforceMainThread = z;
        this.observerMap = new FastSafeIterableMap();
        this.lifecycleOwner = new WeakReference(lifecycleOwner);
        this.parentStates = new ArrayList();
        Lifecycle.State state = Lifecycle.State.INITIALIZED;
        this.state = state;
        this._currentStateFlow = StateFlowKt.MutableStateFlow(state);
    }

    /* JADX WARN: 'this' call moved to the top of the method (can break code semantics) */
    public LifecycleRegistry(LifecycleOwner lifecycleOwner) {
        this(lifecycleOwner, true);
        lifecycleOwner.getClass();
    }

    @Override // androidx.lifecycle.Lifecycle
    public Lifecycle.State getCurrentState() {
        return this.state;
    }

    public void setCurrentState(Lifecycle.State state) {
        state.getClass();
        enforceMainThreadIfNeeded("setCurrentState");
        moveToState(state);
    }

    public void handleLifecycleEvent(Lifecycle.Event event) {
        event.getClass();
        enforceMainThreadIfNeeded("handleLifecycleEvent");
        moveToState(event.getTargetState());
    }

    public final void moveToState(Lifecycle.State state) {
        if (this.state == state) {
            return;
        }
        LifecycleRegistryKt.checkLifecycleStateTransition((LifecycleOwner) this.lifecycleOwner.get(), this.state, state);
        this.state = state;
        if (this.handlingEvent || this.addingObserverCounter != 0) {
            this.newEventOccurred = true;
            return;
        }
        this.handlingEvent = true;
        sync();
        this.handlingEvent = false;
        if (this.state == Lifecycle.State.DESTROYED) {
            this.observerMap = new FastSafeIterableMap();
        }
    }

    public final boolean isSynced() {
        if (this.observerMap.size() == 0) {
            return true;
        }
        Lifecycle.State state = ((ObserverWithState) this.observerMap.first().getValue()).getState();
        Lifecycle.State state2 = ((ObserverWithState) this.observerMap.last().getValue()).getState();
        return state == state2 && this.state == state2;
    }

    public final Lifecycle.State calculateTargetState(LifecycleObserver lifecycleObserver) {
        Lifecycle.State min;
        Lifecycle.State min2;
        ObserverWithState observerWithState;
        Map.Entry ceil = this.observerMap.ceil(lifecycleObserver);
        Lifecycle.State state = null;
        Lifecycle.State state2 = (ceil == null || (observerWithState = (ObserverWithState) ceil.getValue()) == null) ? null : observerWithState.getState();
        if (!this.parentStates.isEmpty()) {
            state = (Lifecycle.State) this.parentStates.get(r0.size() - 1);
        }
        min = LifecycleRegistryKt.min(this.state, state2);
        min2 = LifecycleRegistryKt.min(min, state);
        return min2;
    }

    @Override // androidx.lifecycle.Lifecycle
    public void addObserver(LifecycleObserver lifecycleObserver) {
        LifecycleOwner lifecycleOwner;
        lifecycleObserver.getClass();
        enforceMainThreadIfNeeded("addObserver");
        Lifecycle.State state = this.state;
        Lifecycle.State state2 = Lifecycle.State.DESTROYED;
        if (state != state2) {
            state2 = Lifecycle.State.INITIALIZED;
        }
        ObserverWithState observerWithState = new ObserverWithState(lifecycleObserver, state2);
        if (((ObserverWithState) this.observerMap.putIfAbsent(lifecycleObserver, observerWithState)) == null && (lifecycleOwner = (LifecycleOwner) this.lifecycleOwner.get()) != null) {
            boolean z = this.addingObserverCounter != 0 || this.handlingEvent;
            Lifecycle.State calculateTargetState = calculateTargetState(lifecycleObserver);
            this.addingObserverCounter++;
            while (observerWithState.getState().compareTo(calculateTargetState) < 0 && this.observerMap.contains(lifecycleObserver)) {
                this.parentStates.add(observerWithState.getState());
                Lifecycle.Event upFrom = Lifecycle.Event.Companion.upFrom(observerWithState.getState());
                if (upFrom == null) {
                    throw new IllegalStateException("no event up from " + observerWithState.getState());
                }
                observerWithState.dispatchEvent(lifecycleOwner, upFrom);
                CollectionsKt__MutableCollectionsKt.removeLastOrNull(this.parentStates);
                calculateTargetState = calculateTargetState(lifecycleObserver);
            }
            if (!z) {
                sync();
            }
            this.addingObserverCounter--;
        }
    }

    @Override // androidx.lifecycle.Lifecycle
    public void removeObserver(LifecycleObserver lifecycleObserver) {
        lifecycleObserver.getClass();
        enforceMainThreadIfNeeded("removeObserver");
        this.observerMap.remove(lifecycleObserver);
    }

    public final void forwardPass(final LifecycleOwner lifecycleOwner) {
        this.observerMap.forEachWithAdditions(new Function1() { // from class: androidx.lifecycle.LifecycleRegistry$$ExternalSyntheticLambda2
            @Override // kotlin.jvm.functions.Function1
            public final Object invoke(Object obj) {
                return LifecycleRegistry.m463$r8$lambda$sIRNHHyujojKOxRELgp4WNMal8(LifecycleRegistry.this, lifecycleOwner, (Map.Entry) obj);
            }
        });
    }

    /* renamed from: $r8$lambda$sIRNHHyujojK-OxRELgp4WNMal8, reason: not valid java name */
    public static Unit m463$r8$lambda$sIRNHHyujojKOxRELgp4WNMal8(LifecycleRegistry lifecycleRegistry, LifecycleOwner lifecycleOwner, Map.Entry entry) {
        entry.getClass();
        LifecycleObserver lifecycleObserver = (LifecycleObserver) entry.getKey();
        ObserverWithState observerWithState = (ObserverWithState) entry.getValue();
        while (observerWithState.getState().compareTo(lifecycleRegistry.state) < 0 && !lifecycleRegistry.newEventOccurred && lifecycleRegistry.observerMap.contains(lifecycleObserver)) {
            lifecycleRegistry.parentStates.add(observerWithState.getState());
            Lifecycle.Event upFrom = Lifecycle.Event.Companion.upFrom(observerWithState.getState());
            if (upFrom == null) {
                LifecycleRegistry$$ExternalSyntheticBUOutline0.m("no event up from ", observerWithState.getState());
                return null;
            }
            observerWithState.dispatchEvent(lifecycleOwner, upFrom);
            CollectionsKt__MutableCollectionsKt.removeLastOrNull(lifecycleRegistry.parentStates);
        }
        return Unit.INSTANCE;
    }

    public final void backwardPass(final LifecycleOwner lifecycleOwner) {
        this.observerMap.forEachReversed(new Function1() { // from class: androidx.lifecycle.LifecycleRegistry$$ExternalSyntheticLambda1
            @Override // kotlin.jvm.functions.Function1
            public final Object invoke(Object obj) {
                return LifecycleRegistry.m462$r8$lambda$0D5eFGnUA40HVp9uW0LVcCRwjE(LifecycleRegistry.this, lifecycleOwner, (Map.Entry) obj);
            }
        });
    }

    /* renamed from: $r8$lambda$0D5eFGnUA40HVp-9uW0LVcCRwjE, reason: not valid java name */
    public static Unit m462$r8$lambda$0D5eFGnUA40HVp9uW0LVcCRwjE(LifecycleRegistry lifecycleRegistry, LifecycleOwner lifecycleOwner, Map.Entry entry) {
        entry.getClass();
        LifecycleObserver lifecycleObserver = (LifecycleObserver) entry.getKey();
        ObserverWithState observerWithState = (ObserverWithState) entry.getValue();
        while (observerWithState.getState().compareTo(lifecycleRegistry.state) > 0 && !lifecycleRegistry.newEventOccurred && lifecycleRegistry.observerMap.contains(lifecycleObserver)) {
            Lifecycle.Event downFrom = Lifecycle.Event.Companion.downFrom(observerWithState.getState());
            if (downFrom == null) {
                LifecycleRegistry$$ExternalSyntheticBUOutline0.m("no event down from ", observerWithState.getState());
                return null;
            }
            lifecycleRegistry.parentStates.add(downFrom.getTargetState());
            observerWithState.dispatchEvent(lifecycleOwner, downFrom);
            CollectionsKt__MutableCollectionsKt.removeLastOrNull(lifecycleRegistry.parentStates);
        }
        return Unit.INSTANCE;
    }

    public final void sync() {
        Object obj = this.lifecycleOwner.get();
        if (obj == null) {
            Recreator$$ExternalSyntheticBUOutline1.m("LifecycleOwner of this LifecycleRegistry is already garbage collected. It is too late to change lifecycle state.");
            return;
        }
        LifecycleOwner lifecycleOwner = (LifecycleOwner) obj;
        while (!isSynced()) {
            this.newEventOccurred = false;
            if (this.state.compareTo(((ObserverWithState) this.observerMap.first().getValue()).getState()) < 0) {
                backwardPass(lifecycleOwner);
            }
            Map.Entry lastOrNull = this.observerMap.lastOrNull();
            if (!this.newEventOccurred && lastOrNull != null && this.state.compareTo(((ObserverWithState) lastOrNull.getValue()).getState()) > 0) {
                forwardPass(lifecycleOwner);
            }
        }
        this.newEventOccurred = false;
        this._currentStateFlow.setValue(getCurrentState());
    }

    public final void enforceMainThreadIfNeeded(String str) {
        if (!this.enforceMainThread || LifecycleRegistry_androidKt.isMainThread()) {
            return;
        }
        throw new IllegalStateException(("Method " + str + " must be called on the main thread").toString());
    }

    public static final class ObserverWithState {
        public LifecycleEventObserver lifecycleObserver;
        public Lifecycle.State state;

        public ObserverWithState(LifecycleObserver lifecycleObserver, Lifecycle.State state) {
            state.getClass();
            this.state = state;
            lifecycleObserver.getClass();
            this.lifecycleObserver = Lifecycling.lifecycleEventObserver(lifecycleObserver);
        }

        public final Lifecycle.State getState() {
            return this.state;
        }

        public final void dispatchEvent(LifecycleOwner lifecycleOwner, Lifecycle.Event event) {
            Lifecycle.State min;
            event.getClass();
            Lifecycle.State targetState = event.getTargetState();
            min = LifecycleRegistryKt.min(this.state, targetState);
            this.state = min;
            LifecycleEventObserver lifecycleEventObserver = this.lifecycleObserver;
            lifecycleOwner.getClass();
            lifecycleEventObserver.onStateChanged(lifecycleOwner, event);
            this.state = targetState;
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
