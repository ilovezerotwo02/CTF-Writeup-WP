package androidx.navigationevent;

import android.os.Build;
import android.window.BackEvent;
import android.window.OnBackAnimationCallback;
import android.window.OnBackInvokedCallback;
import android.window.OnBackInvokedDispatcher;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class OnBackInvokedInput extends NavigationEventInput {
    public boolean backInvokedCallbackRegistered;
    public final OnBackInvokedCallback onBackInvokedCallback;
    public final int onBackInvokedCallbackPriority;
    public final OnBackInvokedDispatcher onBackInvokedDispatcher;

    public /* synthetic */ OnBackInvokedInput(OnBackInvokedDispatcher onBackInvokedDispatcher, int i, DefaultConstructorMarker defaultConstructorMarker) {
        this(onBackInvokedDispatcher, i);
    }

    public OnBackInvokedInput(OnBackInvokedDispatcher onBackInvokedDispatcher, int i) {
        OnBackInvokedCallback createOnBackAnimationCallback;
        this.onBackInvokedDispatcher = onBackInvokedDispatcher;
        this.onBackInvokedCallbackPriority = i;
        if (Build.VERSION.SDK_INT == 33) {
            createOnBackAnimationCallback = new OnBackInvokedCallback() { // from class: androidx.navigationevent.OnBackInvokedInput$$ExternalSyntheticLambda3
                public final void onBackInvoked() {
                    OnBackInvokedInput.this.dispatchOnBackCompleted();
                }
            };
        } else {
            createOnBackAnimationCallback = createOnBackAnimationCallback();
        }
        this.onBackInvokedCallback = createOnBackAnimationCallback;
    }

    @Override // androidx.navigationevent.NavigationEventInput
    public void onHasEnabledHandlersChanged(boolean z) {
        updateBackInvokedCallbackState(z);
    }

    public final void updateBackInvokedCallbackState(boolean z) {
        if (z && !this.backInvokedCallbackRegistered) {
            this.onBackInvokedDispatcher.registerOnBackInvokedCallback(this.onBackInvokedCallbackPriority, this.onBackInvokedCallback);
            this.backInvokedCallbackRegistered = true;
        } else {
            if (z || !this.backInvokedCallbackRegistered) {
                return;
            }
            this.onBackInvokedDispatcher.unregisterOnBackInvokedCallback(this.onBackInvokedCallback);
            this.backInvokedCallbackRegistered = false;
        }
    }

    public final OnBackInvokedCallback createOnBackAnimationCallback() {
        return OnBackInvokedInput$$ExternalSyntheticApiModelOutline2.m(new OnBackAnimationCallback() { // from class: androidx.navigationevent.OnBackInvokedInput$createOnBackAnimationCallback$1
            public void onBackStarted(BackEvent backEvent) {
                backEvent.getClass();
                OnBackInvokedInput.this.dispatchOnBackStarted(NavigationEvent_androidKt.NavigationEvent(backEvent));
            }

            public void onBackProgressed(BackEvent backEvent) {
                backEvent.getClass();
                OnBackInvokedInput.this.dispatchOnBackProgressed(NavigationEvent_androidKt.NavigationEvent(backEvent));
            }

            public void onBackInvoked() {
                OnBackInvokedInput.this.dispatchOnBackCompleted();
            }

            public void onBackCancelled() {
                OnBackInvokedInput.this.dispatchOnBackCancelled();
            }
        });
    }
}
