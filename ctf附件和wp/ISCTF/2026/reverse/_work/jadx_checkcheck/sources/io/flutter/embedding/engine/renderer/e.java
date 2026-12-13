package io.flutter.embedding.engine.renderer;

import android.os.Handler;
import android.view.Surface;
import defpackage.l6;
import defpackage.s7;
import defpackage.wg;
import io.flutter.embedding.engine.FlutterJNI;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.concurrent.atomic.AtomicLong;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class e {
    public final FlutterJNI a;
    public Surface b;
    public boolean c;
    public final Handler d;
    public final HashSet e;
    public final ArrayList f;
    public final l6 g;

    public e(FlutterJNI flutterJNI) {
        new AtomicLong(0L);
        this.c = false;
        this.d = new Handler();
        this.e = new HashSet();
        this.f = new ArrayList();
        l6 l6Var = new l6(1, this);
        this.g = l6Var;
        this.a = flutterJNI;
        flutterJNI.addIsDisplayingFlutterUiListener(l6Var);
    }

    public final void a(s7 s7Var) {
        this.a.addIsDisplayingFlutterUiListener(s7Var);
        if (this.c) {
            s7Var.b();
        }
    }

    public final void b(int i) {
        Iterator it = this.e.iterator();
        while (it.hasNext()) {
            wg wgVar = (wg) ((WeakReference) it.next()).get();
            if (wgVar != null) {
                wgVar.onTrimMemory(i);
            } else {
                it.remove();
            }
        }
    }

    public final void c(s7 s7Var) {
        this.a.removeIsDisplayingFlutterUiListener(s7Var);
    }

    public final void d() {
        ArrayList arrayList = this.f;
        int size = arrayList.size();
        int i = 0;
        while (i < size) {
            Object obj = arrayList.get(i);
            i++;
            ((FlutterRenderer$ImageReaderSurfaceProducer) obj).getClass();
        }
    }

    public final void e() {
        if (this.b != null) {
            this.a.onSurfaceDestroyed();
            if (this.c) {
                this.g.a();
            }
            this.c = false;
            this.b = null;
        }
    }
}
