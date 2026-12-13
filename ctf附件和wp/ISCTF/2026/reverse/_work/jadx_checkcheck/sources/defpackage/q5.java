package defpackage;

import java.io.InputStream;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q5 extends m5 {
    public q5(InputStream inputStream) {
        super(inputStream);
        if (!inputStream.markSupported()) {
            throw new IllegalArgumentException("Cannot create SeekableByteOrderedDataInputStream with stream that does not support mark/reset");
        }
        this.c.mark(Integer.MAX_VALUE);
    }

    public final void b(long j) {
        int i = this.d;
        if (i > j) {
            this.d = 0;
            this.c.reset();
        } else {
            j -= i;
        }
        a((int) j);
    }

    public q5(byte[] bArr) {
        super(bArr);
        this.c.mark(Integer.MAX_VALUE);
    }
}
