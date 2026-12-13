package defpackage;

import android.content.res.AssetManager;
import android.os.Trace;
import android.util.Log;
import io.flutter.embedding.engine.FlutterJNI;
import java.nio.ByteBuffer;
import java.util.List;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class z3 implements f1 {
    public final FlutterJNI c;
    public final AssetManager d;
    public final long e;
    public final e4 f;
    public final b0 g;
    public boolean h;

    public z3(FlutterJNI flutterJNI, AssetManager assetManager, long j) {
        this.h = false;
        n0 n0Var = new n0(13, this);
        this.c = flutterJNI;
        this.d = assetManager;
        this.e = j;
        e4 e4Var = new e4(flutterJNI);
        this.f = e4Var;
        e4Var.c("flutter/isolate", n0Var);
        this.g = new b0(2, e4Var);
        if (flutterJNI.isAttached()) {
            this.h = true;
        }
    }

    public final void a(y3 y3Var, List list) {
        if (this.h) {
            Log.w("DartExecutor", "Attempted to run a DartExecutor that is already running.");
            return;
        }
        ch.b("DartExecutor#executeDartEntrypoint");
        try {
            Objects.toString(y3Var);
            this.c.runBundleAndSnapshotFromLibrary(y3Var.a, y3Var.c, y3Var.b, this.d, list, this.e);
            this.h = true;
            Trace.endSection();
        } finally {
        }
    }

    @Override // defpackage.f1
    public final void b(String str, ByteBuffer byteBuffer, e1 e1Var) {
        this.g.b(str, byteBuffer, e1Var);
    }

    @Override // defpackage.f1
    public final void h(String str, d1 d1Var) {
        this.g.h(str, d1Var);
    }
}
