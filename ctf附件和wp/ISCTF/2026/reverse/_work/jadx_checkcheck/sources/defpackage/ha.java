package defpackage;

import android.util.Log;
import java.io.UnsupportedEncodingException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.HashMap;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ha implements ma {
    public final f1 c;
    public final HashMap d = new HashMap();
    public final HashMap e;
    public final ja f;

    public ha(f1 f1Var) {
        HashMap hashMap = new HashMap();
        this.e = hashMap;
        this.f = new ja();
        this.c = f1Var;
        t6 t6Var = ra.a;
        qa qaVar = new qa();
        qaVar.a = false;
        qa qaVar2 = new qa[]{qaVar}[0];
        qaVar2.getClass();
        hashMap.put(4294967556L, qaVar2);
    }

    public final void a(ea eaVar, final ka kaVar) {
        long j;
        long j2;
        e1 e1Var = kaVar == null ? null : new e1() { // from class: fa
            @Override // defpackage.e1
            public final void a(ByteBuffer byteBuffer) {
                Boolean bool = Boolean.FALSE;
                if (byteBuffer != null) {
                    byteBuffer.rewind();
                    if (byteBuffer.capacity() != 0) {
                        bool = Boolean.valueOf(byteBuffer.get() != 0);
                    }
                } else {
                    Log.w("KeyEmbedderResponder", "A null reply was received when sending a key event to the framework.");
                }
                ka.this.a(bool.booleanValue());
            }
        };
        try {
            String str = eaVar.g;
            byte[] bytes = str == null ? null : str.getBytes("UTF-8");
            int length = bytes == null ? 0 : bytes.length;
            ByteBuffer allocateDirect = ByteBuffer.allocateDirect(length + 56);
            allocateDirect.order(ByteOrder.LITTLE_ENDIAN);
            allocateDirect.putLong(length);
            allocateDirect.putLong(eaVar.a);
            int i = eaVar.b;
            if (i == 1) {
                j = 0;
            } else if (i == 2) {
                j = 1;
            } else {
                if (i != 3) {
                    throw null;
                }
                j = 2;
            }
            allocateDirect.putLong(j);
            allocateDirect.putLong(eaVar.c);
            allocateDirect.putLong(eaVar.d);
            allocateDirect.putLong(eaVar.e ? 1L : 0L);
            int i2 = eaVar.f;
            if (i2 == 1) {
                j2 = 0;
            } else if (i2 == 2) {
                j2 = 1;
            } else if (i2 == 3) {
                j2 = 2;
            } else if (i2 == 4) {
                j2 = 3;
            } else {
                if (i2 != 5) {
                    throw null;
                }
                j2 = 4;
            }
            allocateDirect.putLong(j2);
            if (bytes != null) {
                allocateDirect.put(bytes);
            }
            this.c.b("flutter/keydata", allocateDirect, e1Var);
        } catch (UnsupportedEncodingException unused) {
            throw new AssertionError("UTF-8 not supported");
        }
    }

    /* JADX WARN: Removed duplicated region for block: B:148:0x02f5  */
    /* JADX WARN: Removed duplicated region for block: B:178:0x0304  */
    @Override // defpackage.ma
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void b(final android.view.KeyEvent r31, defpackage.ka r32) {
        /*
            Method dump skipped, instructions count: 917
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.ha.b(android.view.KeyEvent, ka):void");
    }

    public final void c(boolean z, Long l, Long l2, long j) {
        ea eaVar = new ea();
        eaVar.a = j;
        eaVar.b = z ? 1 : 2;
        eaVar.d = l.longValue();
        eaVar.c = l2.longValue();
        eaVar.g = null;
        eaVar.e = true;
        eaVar.f = 1;
        if (l2.longValue() != 0 && l.longValue() != 0) {
            if (!z) {
                l = null;
            }
            d(l2, l);
        }
        a(eaVar, null);
    }

    public final void d(Long l, Long l2) {
        HashMap hashMap = this.d;
        if (l2 != null) {
            if (((Long) hashMap.put(l, l2)) != null) {
                throw new AssertionError("The key was not empty");
            }
        } else if (((Long) hashMap.remove(l)) == null) {
            throw new AssertionError("The key was empty");
        }
    }
}
