package defpackage;

import android.util.Log;
import java.io.Serializable;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class tf implements xb {
    public static final tf c;

    static {
        sf sfVar = sf.c;
        c = new tf();
    }

    @Override // defpackage.xb
    public final ByteBuffer d(p0 p0Var) {
        rf rfVar = new rf();
        sf sfVar = sf.c;
        sf.j(rfVar, (String) p0Var.d);
        sf.j(rfVar, p0Var.e);
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect(rfVar.size());
        allocateDirect.put(rfVar.a(), 0, rfVar.size());
        return allocateDirect;
    }

    @Override // defpackage.xb
    public final ByteBuffer e(Object obj) {
        rf rfVar = new rf();
        rfVar.write(0);
        sf sfVar = sf.c;
        sf.j(rfVar, obj);
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect(rfVar.size());
        allocateDirect.put(rfVar.a(), 0, rfVar.size());
        return allocateDirect;
    }

    @Override // defpackage.xb
    public final p0 f(ByteBuffer byteBuffer) {
        byteBuffer.order(ByteOrder.nativeOrder());
        sf sfVar = sf.c;
        Serializable e = sf.e(byteBuffer);
        Serializable e2 = sf.e(byteBuffer);
        if (!(e instanceof String) || byteBuffer.hasRemaining()) {
            throw new IllegalArgumentException("Method call corrupted");
        }
        return new p0((String) e, e2);
    }

    /* JADX WARN: Code restructure failed: missing block: B:4:0x000e, code lost:
    
        if (r3 == 1) goto L10;
     */
    @Override // defpackage.xb
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final java.lang.Object g(java.nio.ByteBuffer r4) {
        /*
            r3 = this;
            java.nio.ByteOrder r3 = java.nio.ByteOrder.nativeOrder()
            r4.order(r3)
            byte r3 = r4.get()
            if (r3 == 0) goto L11
            r0 = 1
            if (r3 != r0) goto L46
            goto L1e
        L11:
            sf r3 = defpackage.sf.c
            java.io.Serializable r3 = defpackage.sf.e(r4)
            boolean r0 = r4.hasRemaining()
            if (r0 != 0) goto L1e
            return r3
        L1e:
            sf r3 = defpackage.sf.c
            java.io.Serializable r3 = defpackage.sf.e(r4)
            java.io.Serializable r0 = defpackage.sf.e(r4)
            java.io.Serializable r1 = defpackage.sf.e(r4)
            boolean r2 = r3 instanceof java.lang.String
            if (r2 == 0) goto L46
            if (r0 == 0) goto L36
            boolean r2 = r0 instanceof java.lang.String
            if (r2 == 0) goto L46
        L36:
            boolean r4 = r4.hasRemaining()
            if (r4 != 0) goto L46
            a7 r4 = new a7
            java.lang.String r3 = (java.lang.String) r3
            java.lang.String r0 = (java.lang.String) r0
            r4.<init>(r3, r0, r1)
            throw r4
        L46:
            java.lang.IllegalArgumentException r3 = new java.lang.IllegalArgumentException
            java.lang.String r4 = "Envelope corrupted"
            r3.<init>(r4)
            throw r3
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.tf.g(java.nio.ByteBuffer):java.lang.Object");
    }

    @Override // defpackage.xb
    public final ByteBuffer i(String str, String str2) {
        rf rfVar = new rf();
        rfVar.write(1);
        sf sfVar = sf.c;
        sf.j(rfVar, "error");
        sf.j(rfVar, str);
        sf.j(rfVar, null);
        sf.j(rfVar, str2);
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect(rfVar.size());
        allocateDirect.put(rfVar.a(), 0, rfVar.size());
        return allocateDirect;
    }

    @Override // defpackage.xb
    public final ByteBuffer j(String str, String str2, Object obj) {
        rf rfVar = new rf();
        rfVar.write(1);
        sf sfVar = sf.c;
        sf.j(rfVar, str);
        sf.j(rfVar, str2);
        if (obj instanceof Throwable) {
            sf.j(rfVar, Log.getStackTraceString((Throwable) obj));
        } else {
            sf.j(rfVar, obj);
        }
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect(rfVar.size());
        allocateDirect.put(rfVar.a(), 0, rfVar.size());
        return allocateDirect;
    }
}
