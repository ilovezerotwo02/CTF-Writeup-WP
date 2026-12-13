package defpackage;

import android.provider.Settings;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class y extends s {
    public final String c;
    public final float d;
    public final /* synthetic */ b e;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public y(b bVar) {
        super(bVar, 3);
        this.e = bVar;
        this.c = "transition_animation_scale";
        this.d = 1.0f;
    }

    @Override // defpackage.s
    public final boolean a() {
        return Settings.Global.getFloat(this.e.f, this.c, this.d) == 0.0f;
    }
}
