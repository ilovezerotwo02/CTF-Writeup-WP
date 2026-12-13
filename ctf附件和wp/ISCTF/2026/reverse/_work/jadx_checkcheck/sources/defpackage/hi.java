package defpackage;

import android.view.DisplayCutout;
import android.view.WindowInsets;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class hi extends gi {
    public hi(mi miVar, WindowInsets windowInsets) {
        super(miVar, windowInsets);
    }

    @Override // defpackage.ki
    public mi a() {
        WindowInsets consumeDisplayCutout;
        consumeDisplayCutout = this.c.consumeDisplayCutout();
        return mi.a(consumeDisplayCutout);
    }

    @Override // defpackage.ki
    public w4 e() {
        DisplayCutout displayCutout;
        displayCutout = this.c.getDisplayCutout();
        if (displayCutout == null) {
            return null;
        }
        return new w4(displayCutout);
    }

    @Override // defpackage.fi, defpackage.ki
    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof hi)) {
            return false;
        }
        hi hiVar = (hi) obj;
        return Objects.equals(this.c, hiVar.c) && Objects.equals(this.g, hiVar.g);
    }

    @Override // defpackage.ki
    public int hashCode() {
        return this.c.hashCode();
    }
}
