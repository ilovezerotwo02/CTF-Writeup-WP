package defpackage;

import android.view.SurfaceHolder;
import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class o7 implements SurfaceHolder.Callback {
    public final /* synthetic */ p7 a;

    public o7(p7 p7Var) {
        this.a = p7Var;
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceChanged(SurfaceHolder surfaceHolder, int i, int i2, int i3) {
        p7 p7Var = this.a;
        e eVar = p7Var.c;
        if (eVar == null || p7Var.b) {
            return;
        }
        if (eVar != null) {
            eVar.a.onSurfaceChanged(i2, i3);
        } else {
            o.b("changeSurfaceSize() should only be called when flutterRenderer is non-null.");
        }
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceCreated(SurfaceHolder surfaceHolder) {
        p7 p7Var = this.a;
        p7Var.a = true;
        if (p7Var.c == null || p7Var.b) {
            return;
        }
        p7Var.e();
    }

    @Override // android.view.SurfaceHolder.Callback
    public final void surfaceDestroyed(SurfaceHolder surfaceHolder) {
        p7 p7Var = this.a;
        p7Var.a = false;
        e eVar = p7Var.c;
        if (eVar == null || p7Var.b) {
            return;
        }
        if (eVar != null) {
            eVar.e();
        } else {
            o.b("disconnectSurfaceFromRenderer() should only be called when flutterRenderer is non-null.");
        }
    }
}
