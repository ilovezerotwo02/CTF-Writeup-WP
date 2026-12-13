package defpackage;

import android.util.SparseArray;
import android.view.Surface;
import android.view.SurfaceControl;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.view.b;
import java.util.ArrayList;
import java.util.HashSet;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ad implements wc {
    public z6 c;
    public k6 d;
    public y7 e;
    public b0 g;
    public FlutterJNI f = null;
    public Surface m = null;
    public SurfaceControl n = null;
    public final HashSet o = new HashSet();
    public final b0 p = new b0(20, this);
    public final c0 h = new c0();
    public final SparseArray i = new SparseArray();
    public final SparseArray j = new SparseArray();
    public final ArrayList k = new ArrayList();
    public final ArrayList l = new ArrayList();

    public ad() {
        if (p0.g == null) {
            p0.g = new p0(10);
        }
    }

    @Override // defpackage.wc
    public final void c() {
        this.h.a = null;
    }

    @Override // defpackage.wc
    public final void g(b bVar) {
        this.h.a = bVar;
    }

    @Override // defpackage.wc
    public final boolean k(int i) {
        return false;
    }

    @Override // defpackage.wc
    public final void q(int i) {
        if (this.i.get(i) == null) {
            return;
        }
        o.a();
    }
}
