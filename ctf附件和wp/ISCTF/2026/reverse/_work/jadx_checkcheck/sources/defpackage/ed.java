package defpackage;

import android.os.Handler;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ed implements bb {
    public static final ed i = new ed();
    public int a;
    public int b;
    public Handler e;
    public boolean c = true;
    public boolean d = true;
    public final cb f = new cb(this);
    public final h7 g = new h7(2, this);
    public final b0 h = new b0(21, this);

    @Override // defpackage.bb
    public final cb a() {
        return this.f;
    }

    public final void b() {
        int i2 = this.b + 1;
        this.b = i2;
        if (i2 == 1) {
            if (this.c) {
                this.f.a(va.ON_RESUME);
                this.c = false;
            } else {
                Handler handler = this.e;
                handler.getClass();
                handler.removeCallbacks(this.g);
            }
        }
    }
}
