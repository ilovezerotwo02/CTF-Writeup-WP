package defpackage;

import android.text.Editable;
import android.view.View;
import android.view.inputmethod.BaseInputConnection;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class fb extends BaseInputConnection {
    public final /* synthetic */ hb a;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public fb(View view, hb hbVar) {
        super(view, true);
        this.a = hbVar;
    }

    @Override // android.view.inputmethod.BaseInputConnection
    public final Editable getEditable() {
        return this.a;
    }
}
