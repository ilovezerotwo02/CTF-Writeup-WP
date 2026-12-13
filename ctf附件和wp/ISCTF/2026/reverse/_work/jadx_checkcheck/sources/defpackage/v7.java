package defpackage;

import android.database.ContentObserver;
import android.os.Handler;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class v7 extends ContentObserver {
    public final /* synthetic */ y7 a;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public v7(y7 y7Var, Handler handler) {
        super(handler);
        this.a = y7Var;
    }

    @Override // android.database.ContentObserver
    public final boolean deliverSelfNotifications() {
        return true;
    }

    @Override // android.database.ContentObserver
    public final void onChange(boolean z) {
        super.onChange(z);
        y7 y7Var = this.a;
        if (y7Var.i == null) {
            return;
        }
        y7Var.d();
    }
}
