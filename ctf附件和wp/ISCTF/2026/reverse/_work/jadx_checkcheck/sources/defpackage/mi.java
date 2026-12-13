package defpackage;

import android.os.Build;
import android.view.WindowInsets;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class mi {
    public final ki a;

    static {
        if (Build.VERSION.SDK_INT >= 30) {
            int i = ji.q;
        } else {
            int i2 = ki.b;
        }
    }

    public mi(WindowInsets windowInsets) {
        int i = Build.VERSION.SDK_INT;
        if (i >= 30) {
            this.a = new ji(this, windowInsets);
            return;
        }
        if (i >= 29) {
            this.a = new ii(this, windowInsets);
        } else if (i >= 28) {
            this.a = new hi(this, windowInsets);
        } else {
            this.a = new gi(this, windowInsets);
        }
    }

    public static mi a(WindowInsets windowInsets) {
        windowInsets.getClass();
        return new mi(windowInsets);
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (obj instanceof mi) {
            return Objects.equals(this.a, ((mi) obj).a);
        }
        return false;
    }

    public final int hashCode() {
        ki kiVar = this.a;
        if (kiVar == null) {
            return 0;
        }
        return kiVar.hashCode();
    }

    public mi() {
        this.a = new ki(this);
    }
}
