package androidx.navigationevent;

import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Intrinsics;

/* loaded from: classes.dex */
public abstract class NavigationEventTransitionState {
    public static final Companion Companion = new Companion(null);

    public /* synthetic */ NavigationEventTransitionState(DefaultConstructorMarker defaultConstructorMarker) {
        this();
    }

    public NavigationEventTransitionState() {
    }

    public static final class Idle extends NavigationEventTransitionState {
        public static final Idle INSTANCE = new Idle();

        public Idle() {
            super(null);
        }

        public String toString() {
            return "Idle()";
        }
    }

    public static final class InProgress extends NavigationEventTransitionState {
        public final int direction;
        public final NavigationEvent latestEvent;

        /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
        public InProgress(NavigationEvent navigationEvent, int i) {
            super(null);
            navigationEvent.getClass();
            this.latestEvent = navigationEvent;
            this.direction = i;
        }

        public boolean equals(Object obj) {
            if (this == obj) {
                return true;
            }
            if (obj == null || InProgress.class != obj.getClass()) {
                return false;
            }
            InProgress inProgress = (InProgress) obj;
            return this.direction == inProgress.direction && Intrinsics.areEqual(this.latestEvent, inProgress.latestEvent);
        }

        public int hashCode() {
            return (this.direction * 31) + this.latestEvent.hashCode();
        }

        public String toString() {
            return "InProgress(latestEvent=" + this.latestEvent + ", direction=" + this.direction + ')';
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
