package defpackage;

import android.media.MediaDataSource;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class sb extends MediaDataSource {
    public final /* synthetic */ byte[] c;

    public sb(byte[] bArr) {
        this.c = bArr;
    }

    @Override // android.media.MediaDataSource
    public final long getSize() {
        return this.c.length;
    }

    @Override // android.media.MediaDataSource
    public final int readAt(long j, byte[] bArr, int i, int i2) {
        byte[] bArr2 = this.c;
        if (j >= bArr2.length) {
            return -1;
        }
        if (i2 + j > bArr2.length) {
            i2 = (int) (bArr2.length - j);
        }
        System.arraycopy(bArr2, (int) j, bArr, i, i2);
        return i2;
    }

    @Override // java.io.Closeable, java.lang.AutoCloseable
    public final void close() {
    }
}
