package defpackage;

import android.content.Context;
import android.util.Log;
import android.view.Surface;
import android.view.TextureView;
import android.view.View;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r7 extends TextureView implements zd {
    public boolean a;
    public boolean b;
    public e c;
    public Surface d;
    public final boolean e;

    public r7(Context context) {
        super(context, null);
        this.a = false;
        this.b = false;
        this.e = false;
        setSurfaceTextureListener(new q7(this));
        this.e = dh.i(getContext());
    }

    @Override // defpackage.zd
    public final void a(e eVar) {
        e eVar2 = this.c;
        if (eVar2 != null) {
            eVar2.e();
        }
        this.c = eVar;
        d();
    }

    @Override // defpackage.zd
    public final void b() {
        if (this.c == null) {
            Log.w("FlutterTextureView", "pause() invoked when no FlutterRenderer was attached.");
        } else {
            this.b = true;
        }
    }

    @Override // defpackage.zd
    public final void c() {
        if (this.c == null) {
            Log.w("FlutterTextureView", "detachFromRenderer() invoked when no FlutterRenderer was attached.");
            return;
        }
        if (getWindowToken() != null) {
            e eVar = this.c;
            if (eVar == null) {
                o.b("disconnectSurfaceFromRenderer() should only be called when flutterRenderer is non-null.");
                return;
            }
            eVar.e();
            Surface surface = this.d;
            if (surface != null) {
                surface.release();
                this.d = null;
            }
        }
        this.c = null;
    }

    @Override // defpackage.zd
    public final void d() {
        if (this.c == null) {
            Log.w("FlutterTextureView", "resume() invoked when no FlutterRenderer was attached.");
            return;
        }
        if (this.a) {
            e();
        }
        this.b = false;
    }

    public final void e() {
        if (this.c == null || getSurfaceTexture() == null) {
            o.b("connectSurfaceToRenderer() should only be called when flutterRenderer and getSurfaceTexture() are non-null.");
            return;
        }
        Surface surface = this.d;
        if (surface != null) {
            surface.release();
            this.d = null;
        }
        Surface surface2 = new Surface(getSurfaceTexture());
        this.d = surface2;
        e eVar = this.c;
        boolean z = this.b;
        if (!z) {
            eVar.e();
        }
        eVar.b = surface2;
        FlutterJNI flutterJNI = eVar.a;
        if (z) {
            flutterJNI.onSurfaceWindowChanged(surface2);
        } else {
            flutterJNI.onSurfaceCreated(surface2);
        }
    }

    @Override // defpackage.zd
    public e getAttachedRenderer() {
        return this.c;
    }

    @Override // android.view.View
    public final void onMeasure(int i, int i2) {
        if (!this.e) {
            super.onMeasure(i, i2);
            return;
        }
        int mode = View.MeasureSpec.getMode(i);
        setMeasuredDimension(Math.max(View.MeasureSpec.getSize(i), mode == 0 ? 1 : 0), Math.max(View.MeasureSpec.getSize(i2), View.MeasureSpec.getMode(i2) == 0 ? 1 : 0));
    }

    public void setRenderSurface(Surface surface) {
        this.d = surface;
    }
}
