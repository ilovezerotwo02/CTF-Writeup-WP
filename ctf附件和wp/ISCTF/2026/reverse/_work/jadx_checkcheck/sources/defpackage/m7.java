package defpackage;

import io.flutter.embedding.engine.FlutterJNI;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class m7 implements Runnable {
    public final long c;
    public final FlutterJNI d;

    public m7(long j, FlutterJNI flutterJNI) {
        this.c = j;
        this.d = flutterJNI;
    }

    @Override // java.lang.Runnable
    public final void run() {
        FlutterJNI flutterJNI = this.d;
        if (flutterJNI.isAttached()) {
            flutterJNI.unregisterTexture(this.c);
        }
    }
}
