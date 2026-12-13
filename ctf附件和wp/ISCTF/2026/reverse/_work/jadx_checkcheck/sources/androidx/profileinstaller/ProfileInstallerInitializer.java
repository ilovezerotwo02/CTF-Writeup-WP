package androidx.profileinstaller;

import android.content.Context;
import defpackage.ld;
import defpackage.m9;
import defpackage.n0;
import defpackage.nd;
import java.util.Collections;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class ProfileInstallerInitializer implements m9 {
    @Override // defpackage.m9
    public final List a() {
        return Collections.EMPTY_LIST;
    }

    @Override // defpackage.m9
    public final Object b(Context context) {
        nd.a(new ld(this, context.getApplicationContext()));
        return new n0(22);
    }
}
