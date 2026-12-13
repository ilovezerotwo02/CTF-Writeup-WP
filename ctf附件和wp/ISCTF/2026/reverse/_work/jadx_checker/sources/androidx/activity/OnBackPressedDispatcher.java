package androidx.activity;

import android.window.OnBackInvokedDispatcher;
import androidx.activity.OnBackPressedDispatcher;
import androidx.core.util.Consumer;
import androidx.navigationevent.NavigationEventDispatcher;
import androidx.navigationevent.NavigationEventInput;
import androidx.navigationevent.OnBackCompletedFallback;
import androidx.navigationevent.OnBackInvokedDefaultInput;
import androidx.navigationevent.OnBackInvokedOverlayInput;
import kotlin.Lazy;
import kotlin.LazyKt__LazyJVMKt;
import kotlin.jvm.functions.Function0;

/* loaded from: classes.dex */
public final class OnBackPressedDispatcher {
    public final Lazy eventInput$delegate;
    public final Runnable fallbackOnBackPressed;
    public boolean hasEnabledCallbacks;
    public final Consumer onHasEnabledCallbacksChanged;

    public OnBackPressedDispatcher(Runnable runnable, Consumer consumer) {
        this.fallbackOnBackPressed = runnable;
        this.onHasEnabledCallbacksChanged = consumer;
        this.eventInput$delegate = LazyKt__LazyJVMKt.lazy(new Function0() { // from class: androidx.activity.OnBackPressedDispatcher$$ExternalSyntheticLambda0
            @Override // kotlin.jvm.functions.Function0
            public final Object invoke() {
                return OnBackPressedDispatcher.$r8$lambda$Ce6hmwzpZeR4nJ6cSxwnPFSCXfY(OnBackPressedDispatcher.this);
            }
        });
    }

    public static OnBackPressedEventInput $r8$lambda$Ce6hmwzpZeR4nJ6cSxwnPFSCXfY(OnBackPressedDispatcher onBackPressedDispatcher) {
        return onBackPressedDispatcher.new OnBackPressedEventInput();
    }

    public final OnBackPressedEventInput getEventInput() {
        return (OnBackPressedEventInput) this.eventInput$delegate.getValue();
    }

    public final NavigationEventDispatcher getEventDispatcher$activity() {
        return getEventInput().getDispatcher();
    }

    public OnBackPressedDispatcher(Runnable runnable) {
        this(runnable, null);
    }

    public final void setOnBackInvokedDispatcher(OnBackInvokedDispatcher onBackInvokedDispatcher) {
        onBackInvokedDispatcher.getClass();
        getEventDispatcher$activity().addInput(new OnBackInvokedDefaultInput(onBackInvokedDispatcher), 1);
        getEventDispatcher$activity().addInput(new OnBackInvokedOverlayInput(onBackInvokedDispatcher), 0);
    }

    public final class OnBackPressedEventInput extends NavigationEventInput {
        public final NavigationEventDispatcher dispatcher;

        public OnBackPressedEventInput() {
            NavigationEventDispatcher navigationEventDispatcher = new NavigationEventDispatcher(new OnBackCompletedFallback() { // from class: androidx.activity.OnBackPressedDispatcher$OnBackPressedEventInput$$ExternalSyntheticLambda0
                @Override // androidx.navigationevent.OnBackCompletedFallback
                public final void onBackCompletedFallback() {
                    OnBackPressedDispatcher.OnBackPressedEventInput.m4$r8$lambda$dPEOltVNxwFUffOSXiaKZsPUiI(OnBackPressedDispatcher.this);
                }
            });
            navigationEventDispatcher.addInput(this);
            this.dispatcher = navigationEventDispatcher;
        }

        public final NavigationEventDispatcher getDispatcher() {
            return this.dispatcher;
        }

        /* renamed from: $r8$lambda$dPEOltV-NxwFUffOSXiaKZsPUiI, reason: not valid java name */
        public static void m4$r8$lambda$dPEOltVNxwFUffOSXiaKZsPUiI(OnBackPressedDispatcher onBackPressedDispatcher) {
            Runnable runnable = onBackPressedDispatcher.fallbackOnBackPressed;
            if (runnable != null) {
                runnable.run();
            }
        }

        @Override // androidx.navigationevent.NavigationEventInput
        public void onHasEnabledHandlersChanged(boolean z) {
            OnBackPressedDispatcher.this.hasEnabledCallbacks = z;
            Consumer consumer = OnBackPressedDispatcher.this.onHasEnabledCallbacksChanged;
            if (consumer != null) {
                consumer.accept(Boolean.valueOf(z));
            }
        }
    }
}
