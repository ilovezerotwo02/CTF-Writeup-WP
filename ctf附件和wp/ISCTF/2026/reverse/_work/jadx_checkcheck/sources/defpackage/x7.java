package defpackage;

import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class x7 implements s7 {
    public final /* synthetic */ e a;
    public final /* synthetic */ h7 b;
    public final /* synthetic */ y7 c;

    public x7(y7 y7Var, e eVar, h7 h7Var) {
        this.c = y7Var;
        this.a = eVar;
        this.b = h7Var;
    }

    @Override // defpackage.s7
    public final void b() {
        c7 c7Var;
        this.a.c(this);
        this.b.run();
        y7 y7Var = this.c;
        if ((y7Var.e instanceof c7) || (c7Var = y7Var.d) == null) {
            return;
        }
        c7Var.c();
        c7 c7Var2 = y7Var.d;
        if (c7Var2 != null) {
            c7Var2.a.close();
            y7Var.removeView(y7Var.d);
            y7Var.d = null;
        }
    }

    @Override // defpackage.s7
    public final void a() {
    }
}
