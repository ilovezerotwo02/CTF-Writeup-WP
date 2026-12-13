package defpackage;

import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class fg implements s7 {
    public final /* synthetic */ Runnable a;
    public final /* synthetic */ hg b;

    public fg(hg hgVar, Runnable runnable) {
        this.b = hgVar;
        this.a = runnable;
    }

    @Override // defpackage.s7
    public final void b() {
        this.a.run();
        e eVar = this.b.b;
        if (eVar != null) {
            eVar.c(this);
        }
    }

    @Override // defpackage.s7
    public final void a() {
    }
}
