package defpackage;

import android.view.Choreographer;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class rh implements Choreographer.FrameCallback {
    public long a;
    public final /* synthetic */ sh b;

    public rh(sh shVar, long j) {
        this.b = shVar;
        this.a = j;
    }

    @Override // android.view.Choreographer.FrameCallback
    public final void doFrame(long j) {
        long nanoTime = System.nanoTime() - j;
        long j2 = nanoTime < 0 ? 0L : nanoTime;
        sh shVar = this.b;
        shVar.b.onVsync(j2, shVar.a, this.a);
        shVar.c = this;
    }
}
