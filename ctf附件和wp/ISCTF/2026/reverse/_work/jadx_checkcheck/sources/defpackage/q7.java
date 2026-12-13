package defpackage;

import android.graphics.SurfaceTexture;
import android.view.Surface;
import android.view.TextureView;
import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q7 implements TextureView.SurfaceTextureListener {
    public final /* synthetic */ r7 a;

    public q7(r7 r7Var) {
        this.a = r7Var;
    }

    @Override // android.view.TextureView.SurfaceTextureListener
    public final void onSurfaceTextureAvailable(SurfaceTexture surfaceTexture, int i, int i2) {
        r7 r7Var = this.a;
        r7Var.a = true;
        if (r7Var.c == null || r7Var.b) {
            return;
        }
        r7Var.e();
    }

    @Override // android.view.TextureView.SurfaceTextureListener
    public final boolean onSurfaceTextureDestroyed(SurfaceTexture surfaceTexture) {
        r7 r7Var = this.a;
        r7Var.a = false;
        e eVar = r7Var.c;
        if (eVar != null && !r7Var.b) {
            if (eVar == null) {
                o.b("disconnectSurfaceFromRenderer() should only be called when flutterRenderer is non-null.");
                return false;
            }
            eVar.e();
            Surface surface = r7Var.d;
            if (surface != null) {
                surface.release();
                r7Var.d = null;
            }
        }
        Surface surface2 = r7Var.d;
        if (surface2 == null) {
            return true;
        }
        surface2.release();
        r7Var.d = null;
        return true;
    }

    @Override // android.view.TextureView.SurfaceTextureListener
    public final void onSurfaceTextureSizeChanged(SurfaceTexture surfaceTexture, int i, int i2) {
        r7 r7Var = this.a;
        e eVar = r7Var.c;
        if (eVar == null || r7Var.b) {
            return;
        }
        if (eVar != null) {
            eVar.a.onSurfaceChanged(i, i2);
        } else {
            o.b("changeSurfaceSize() should only be called when flutterRenderer is non-null.");
        }
    }

    @Override // android.view.TextureView.SurfaceTextureListener
    public final void onSurfaceTextureUpdated(SurfaceTexture surfaceTexture) {
    }
}
