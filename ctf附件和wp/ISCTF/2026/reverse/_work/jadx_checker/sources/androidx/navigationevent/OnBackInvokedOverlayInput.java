package androidx.navigationevent;

import android.window.OnBackInvokedDispatcher;

/* loaded from: classes.dex */
public final class OnBackInvokedOverlayInput extends OnBackInvokedInput {
    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public OnBackInvokedOverlayInput(OnBackInvokedDispatcher onBackInvokedDispatcher) {
        super(onBackInvokedDispatcher, 1000000, null);
        onBackInvokedDispatcher.getClass();
    }
}
