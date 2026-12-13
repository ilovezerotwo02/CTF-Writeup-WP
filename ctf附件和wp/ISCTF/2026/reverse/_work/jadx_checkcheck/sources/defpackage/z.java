package defpackage;

import android.provider.Settings;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z extends s {
    public final String c;
    public final /* synthetic */ b d;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public z(b bVar) {
        super(bVar, 2);
        this.d = bVar;
        this.c = "accessibility_display_inversion_enabled";
    }

    @Override // defpackage.s
    public final boolean a() {
        return Settings.Secure.getInt(this.d.f, this.c) == 1;
    }
}
