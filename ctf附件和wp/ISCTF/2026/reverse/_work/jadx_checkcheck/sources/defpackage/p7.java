package defpackage;

import android.content.Context;
import android.graphics.Region;
import android.util.Log;
import android.view.Surface;
import android.view.SurfaceView;
import android.view.View;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.embedding.engine.renderer.e;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class p7 extends SurfaceView implements zd {
    public boolean a;
    public boolean b;
    public e c;
    public final boolean d;
    public final hg e;

    public p7(Context context, boolean z) {
        super(context, null);
        this.a = false;
        this.b = false;
        this.d = false;
        hg hgVar = new hg(new o7(this), this, this.c);
        this.e = hgVar;
        if (z) {
            getHolder().setFormat(-2);
            setZOrderOnTop(true);
        }
        this.d = dh.i(getContext());
        getHolder().addCallback(hgVar);
    }

    @Override // defpackage.zd
    public final void a(e eVar) {
        e eVar2 = this.c;
        if (eVar2 != null) {
            eVar2.e();
        }
        this.c = eVar;
        gg ggVar = this.e.e;
        switch (ggVar.a) {
            case 0:
                ggVar.b.b = eVar;
                break;
            default:
                hg hgVar = ggVar.b;
                e eVar3 = hgVar.b;
                if (eVar3 != null) {
                    eVar3.c(hgVar.d);
                }
                hgVar.b = eVar;
                break;
        }
        d();
    }

    @Override // defpackage.zd
    public final void b() {
        if (this.c == null) {
            Log.w("FlutterSurfaceView", "pause() invoked when no FlutterRenderer was attached.");
        } else {
            this.b = true;
        }
    }

    @Override // defpackage.zd
    public final void c() {
        if (this.c == null) {
            Log.w("FlutterSurfaceView", "detachFromRenderer() invoked when no FlutterRenderer was attached.");
            return;
        }
        if (getWindowToken() != null) {
            e eVar = this.c;
            if (eVar == null) {
                o.b("disconnectSurfaceFromRenderer() should only be called when flutterRenderer is non-null.");
                return;
            }
            eVar.e();
        }
        gg ggVar = this.e.e;
        switch (ggVar.a) {
            case 0:
                ggVar.b.b = null;
                break;
            default:
                hg hgVar = ggVar.b;
                hgVar.a.setAlpha(0.0f);
                e eVar2 = hgVar.b;
                if (eVar2 != null) {
                    eVar2.c(hgVar.d);
                }
                hgVar.b = null;
                break;
        }
        this.c = null;
    }

    @Override // defpackage.zd
    public final void d() {
        if (this.c == null) {
            Log.w("FlutterSurfaceView", "resume() invoked when no FlutterRenderer was attached.");
            return;
        }
        gg ggVar = this.e.e;
        switch (ggVar.a) {
            case 0:
                break;
            default:
                hg hgVar = ggVar.b;
                e eVar = hgVar.b;
                if (eVar != null) {
                    eVar.a(hgVar.d);
                    break;
                }
                break;
        }
        if (this.a) {
            e();
        }
        this.b = false;
    }

    public final void e() {
        if (this.c == null || getHolder() == null) {
            o.b("connectSurfaceToRenderer() should only be called when flutterRenderer and getHolder() are non-null.");
            return;
        }
        e eVar = this.c;
        Surface surface = getHolder().getSurface();
        boolean z = this.b;
        if (!z) {
            eVar.e();
        }
        eVar.b = surface;
        FlutterJNI flutterJNI = eVar.a;
        if (z) {
            flutterJNI.onSurfaceWindowChanged(surface);
        } else {
            flutterJNI.onSurfaceCreated(surface);
        }
    }

    @Override // android.view.SurfaceView, android.view.View
    public final boolean gatherTransparentRegion(Region region) {
        if (getAlpha() < 1.0f) {
            return false;
        }
        int[] iArr = new int[2];
        getLocationInWindow(iArr);
        int i = iArr[0];
        region.op(i, iArr[1], (getRight() + i) - getLeft(), (getBottom() + iArr[1]) - getTop(), Region.Op.DIFFERENCE);
        return true;
    }

    @Override // defpackage.zd
    public e getAttachedRenderer() {
        return this.c;
    }

    @Override // android.view.SurfaceView, android.view.View
    public final void onMeasure(int i, int i2) {
        if (!this.d) {
            super.onMeasure(i, i2);
            return;
        }
        int mode = View.MeasureSpec.getMode(i);
        setMeasuredDimension(Math.max(View.MeasureSpec.getSize(i), mode == 0 ? 1 : 0), Math.max(View.MeasureSpec.getSize(i2), View.MeasureSpec.getMode(i2) == 0 ? 1 : 0));
    }
}
