package defpackage;

import io.flutter.embedding.engine.FlutterJNI;
import java.nio.ByteBuffer;
import java.util.concurrent.atomic.AtomicBoolean;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class d4 implements e1 {
    public final FlutterJNI a;
    public final int b;
    public final AtomicBoolean c = new AtomicBoolean(false);

    public d4(FlutterJNI flutterJNI, int i) {
        this.a = flutterJNI;
        this.b = i;
    }

    @Override // defpackage.e1
    public final void a(ByteBuffer byteBuffer) {
        if (this.c.getAndSet(true)) {
            o.b("Reply already submitted");
            return;
        }
        int i = this.b;
        FlutterJNI flutterJNI = this.a;
        if (byteBuffer == null) {
            flutterJNI.invokePlatformMessageEmptyResponseCallback(i);
        } else {
            flutterJNI.invokePlatformMessageResponseCallback(i, byteBuffer, byteBuffer.position());
        }
    }
}
