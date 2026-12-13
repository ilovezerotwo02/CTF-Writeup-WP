package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class m1 {
    public static final z1 a = new z1(-1, null, null, 0);
    public static final int b = p9.x("kotlinx.coroutines.bufferedChannel.segmentSize", 32, 12);
    public static final int c = p9.x("kotlinx.coroutines.bufferedChannel.expandBufferCompletionWaitIterations", 10000, 12);
    public static final b8 d = new b8("BUFFERED", 3);
    public static final b8 e = new b8("SHOULD_BUFFER", 3);
    public static final b8 f = new b8("S_RESUMING_BY_RCV", 3);
    public static final b8 g = new b8("RESUMING_BY_EB", 3);
    public static final b8 h = new b8("POISONED", 3);
    public static final b8 i = new b8("DONE_RCV", 3);
    public static final b8 j = new b8("INTERRUPTED_SEND", 3);
    public static final b8 k = new b8("INTERRUPTED_RCV", 3);
    public static final b8 l = new b8("CHANNEL_CLOSED", 3);
    public static final b8 m = new b8("SUSPEND", 3);
    public static final b8 n = new b8("SUSPEND_NO_WAITER", 3);
    public static final b8 o = new b8("FAILED", 3);
    public static final b8 p = new b8("NO_RECEIVE_RESULT", 3);
    public static final b8 q = new b8("CLOSE_HANDLER_CLOSED", 3);
    public static final b8 r = new b8("CLOSE_HANDLER_INVOKED", 3);
    public static final b8 s = new b8("NO_CLOSE_CAUSE", 3);

    public static final boolean a(s1 s1Var, Object obj, ec ecVar) {
        s1Var.getClass();
        b8 b8Var = p9.a;
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = s1.i;
        while (true) {
            Object obj2 = atomicReferenceFieldUpdater.get(s1Var);
            if (!(obj2 instanceof dc)) {
                b8Var = null;
                break;
            }
            int i2 = s1Var.e;
            if (!(obj instanceof t2) && i2 != 1) {
            }
            while (!atomicReferenceFieldUpdater.compareAndSet(s1Var, obj2, obj)) {
                if (atomicReferenceFieldUpdater.get(s1Var) != obj2) {
                    break;
                }
            }
            if (!s1Var.s()) {
                s1Var.n();
            }
        }
        if (b8Var == null) {
            return false;
        }
        s1Var.o(s1Var.e);
        return true;
    }
}
