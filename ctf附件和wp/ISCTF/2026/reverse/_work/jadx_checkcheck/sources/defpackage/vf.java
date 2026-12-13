package defpackage;

import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class vf implements e6, f6 {
    public static final AtomicReferenceFieldUpdater g = AtomicReferenceFieldUpdater.newUpdater(vf.class, Object.class, "_state");
    private volatile Object _state;
    public wf[] c;
    public int d;
    public int e;
    public int f;

    public vf(Object obj) {
        this._state = obj;
    }

    /* JADX WARN: Can't wrap try/catch for region: R(8:0|1|(13:(2:3|(16:5|6|7|(1:(1:(1:(13:12|13|14|15|16|(2:21|22)|47|(1:49)(1:54)|50|(2:52|42)|53|28|(10:30|16|(3:18|21|22)|47|(0)(0)|50|(0)|53|28|(4:31|(2:32|(2:34|(2:36|37)(1:44))(2:45|46))|38|(1:40))(0))(0))(2:55|56))(5:57|58|53|28|(0)(0)))(4:59|60|61|62))(3:84|6c|103)|63|64|65|16|(0)|47|(0)(0)|50|(0)|53|28|(0)(0)))|63|64|65|16|(0)|47|(0)(0)|50|(0)|53|28|(0)(0))|112|6|7|(0)(0)|(1:(0))) */
    /* JADX WARN: Code restructure failed: missing block: B:111:0x0041, code lost:
    
        r0 = th;
     */
    /* JADX WARN: Code restructure failed: missing block: B:27:0x00e0, code lost:
    
        if (r0.equals(r1) != false) goto L71;
     */
    /* JADX WARN: Code restructure failed: missing block: B:41:0x0143, code lost:
    
        if (r1 == r3) goto L85;
     */
    /* JADX WARN: Code restructure failed: missing block: B:43:0x0146, code lost:
    
        if (r14 != r3) goto L86;
     */
    /* JADX WARN: Removed duplicated region for block: B:18:0x00ce A[Catch: all -> 0x0041, TryCatch #0 {all -> 0x0041, blocks: (B:13:0x003b, B:16:0x00c6, B:18:0x00ce, B:21:0x00d5, B:22:0x00d9, B:26:0x00dc, B:28:0x00fd, B:31:0x0110, B:32:0x012a, B:38:0x013a, B:34:0x0131, B:37:0x0137, B:47:0x00e2, B:50:0x00e9, B:58:0x0054), top: B:7:0x0029 }] */
    /* JADX WARN: Removed duplicated region for block: B:30:0x010f  */
    /* JADX WARN: Removed duplicated region for block: B:31:0x0110 A[Catch: all -> 0x0041, TryCatch #0 {all -> 0x0041, blocks: (B:13:0x003b, B:16:0x00c6, B:18:0x00ce, B:21:0x00d5, B:22:0x00d9, B:26:0x00dc, B:28:0x00fd, B:31:0x0110, B:32:0x012a, B:38:0x013a, B:34:0x0131, B:37:0x0137, B:47:0x00e2, B:50:0x00e9, B:58:0x0054), top: B:7:0x0029 }] */
    /* JADX WARN: Removed duplicated region for block: B:49:0x00e6  */
    /* JADX WARN: Removed duplicated region for block: B:52:0x00fb  */
    /* JADX WARN: Removed duplicated region for block: B:54:0x00e8  */
    /* JADX WARN: Removed duplicated region for block: B:70:0x014c A[EXC_TOP_SPLITTER, SYNTHETIC] */
    /* JADX WARN: Removed duplicated region for block: B:84:0x0069  */
    /* JADX WARN: Removed duplicated region for block: B:9:0x002b  */
    /* JADX WARN: Unsupported multi-entry loop pattern (BACK_EDGE: B:30:0x010f -> B:16:0x00c6). Please report as a decompilation issue!!! */
    @Override // defpackage.e6
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final java.lang.Object a(defpackage.f6 r17, defpackage.h3 r18) {
        /*
            Method dump skipped, instructions count: 359
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.vf.a(f6, h3):java.lang.Object");
    }

    public final void b(Object obj) {
        int i;
        wf[] wfVarArr;
        b8 b8Var;
        if (obj == null) {
            obj = zi.c;
        }
        synchronized (this) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = g;
            if (p9.a(atomicReferenceFieldUpdater.get(this), obj)) {
                return;
            }
            atomicReferenceFieldUpdater.set(this, obj);
            int i2 = this.f;
            if ((i2 & 1) != 0) {
                this.f = i2 + 2;
                return;
            }
            int i3 = i2 + 1;
            this.f = i3;
            wf[] wfVarArr2 = this.c;
            while (true) {
                if (wfVarArr2 != null) {
                    for (wf wfVar : wfVarArr2) {
                        if (wfVar != null) {
                            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = wf.a;
                            while (true) {
                                Object obj2 = atomicReferenceFieldUpdater2.get(wfVar);
                                if (obj2 != null && obj2 != (b8Var = g4.n)) {
                                    b8 b8Var2 = g4.m;
                                    if (obj2 != b8Var2) {
                                        while (!atomicReferenceFieldUpdater2.compareAndSet(wfVar, obj2, b8Var2)) {
                                            if (atomicReferenceFieldUpdater2.get(wfVar) != obj2) {
                                                break;
                                            }
                                        }
                                        ((s1) obj2).f(gh.a);
                                        break;
                                    }
                                    while (!atomicReferenceFieldUpdater2.compareAndSet(wfVar, obj2, b8Var)) {
                                        if (atomicReferenceFieldUpdater2.get(wfVar) != obj2) {
                                            break;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                synchronized (this) {
                    i = this.f;
                    if (i == i3) {
                        this.f = i3 + 1;
                        return;
                    }
                    wfVarArr = this.c;
                }
                wfVarArr2 = wfVarArr;
                i3 = i;
            }
        }
    }

    @Override // defpackage.f6
    public final Object g(Object obj, i3 i3Var) {
        b(obj);
        return gh.a;
    }
}
