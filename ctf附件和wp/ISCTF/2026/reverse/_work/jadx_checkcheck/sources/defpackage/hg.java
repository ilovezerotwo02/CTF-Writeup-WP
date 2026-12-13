package defpackage;

import android.os.Build;
import android.view.SurfaceHolder;
import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class hg implements SurfaceHolder.Callback2 {
    public final p7 a;
    public e b;
    public final o7 c;
    public final l6 d = new l6(3, this);
    public final gg e;

    public hg(o7 o7Var, p7 p7Var, e eVar) {
        boolean z = Build.VERSION.SDK_INT < 26;
        this.e = z ? new gg(this, 1) : new gg(this, 0);
        this.c = o7Var;
        this.b = eVar;
        this.a = p7Var;
        if (z) {
            p7Var.setAlpha(0.0f);
        }
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceChanged(SurfaceHolder surfaceHolder, int i, int i2, int i3) {
        o7 o7Var = this.c;
        if (o7Var != null) {
            o7Var.surfaceChanged(surfaceHolder, i, i2, i3);
        }
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceCreated(SurfaceHolder surfaceHolder) {
        o7 o7Var = this.c;
        if (o7Var != null) {
            o7Var.surfaceCreated(surfaceHolder);
        }
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceDestroyed(SurfaceHolder surfaceHolder) {
        o7 o7Var = this.c;
        if (o7Var != null) {
            o7Var.surfaceDestroyed(surfaceHolder);
        }
    }

    @Override // android.view.SurfaceHolder.Callback2
    public final void surfaceRedrawNeededAsync(SurfaceHolder surfaceHolder, Runnable runnable) {
        e eVar = this.b;
        if (eVar == null) {
            return;
        }
        eVar.a(new fg(this, runnable));
    }

    @Override // android.view.SurfaceHolder.Callback2
    public final void surfaceRedrawNeeded(SurfaceHolder surfaceHolder) {
    }
}
