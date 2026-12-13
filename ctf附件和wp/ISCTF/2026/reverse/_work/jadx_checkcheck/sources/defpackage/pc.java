package defpackage;

import android.view.View;
import java.util.Arrays;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class pc implements View.OnSystemUiVisibilityChangeListener {
    public final /* synthetic */ View a;
    public final /* synthetic */ qc b;

    public pc(qc qcVar, View view) {
        this.b = qcVar;
        this.a = view;
    }

    @Override // android.view.View.OnSystemUiVisibilityChangeListener
    public final void onSystemUiVisibilityChange(final int i) {
        this.a.post(new Runnable() { // from class: oc
            @Override // java.lang.Runnable
            public final void run() {
                int i2 = i & 4;
                p0 p0Var = pc.this.b.b;
                if (i2 == 0) {
                    ((q0) p0Var.d).g("SystemChrome.systemUIChange", Arrays.asList(Boolean.TRUE), null);
                } else {
                    ((q0) p0Var.d).g("SystemChrome.systemUIChange", Arrays.asList(Boolean.FALSE), null);
                }
            }
        });
    }
}
