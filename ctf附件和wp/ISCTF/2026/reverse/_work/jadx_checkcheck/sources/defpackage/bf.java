package defpackage;

import androidx.window.sidecar.SidecarDeviceState;
import androidx.window.sidecar.SidecarDisplayFeature;
import androidx.window.sidecar.SidecarWindowLayoutInfo;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class bf {
    public static final /* synthetic */ int b = 0;
    public final int a = 3;

    public static boolean a(SidecarDisplayFeature sidecarDisplayFeature, SidecarDisplayFeature sidecarDisplayFeature2) {
        if (p9.a(sidecarDisplayFeature, sidecarDisplayFeature2)) {
            return true;
        }
        if (sidecarDisplayFeature == null || sidecarDisplayFeature2 == null || sidecarDisplayFeature.getType() != sidecarDisplayFeature2.getType()) {
            return false;
        }
        return p9.a(sidecarDisplayFeature.getRect(), sidecarDisplayFeature2.getRect());
    }

    public static boolean b(List list, List list2) {
        if (list == list2) {
            return true;
        }
        if (list.size() == list2.size()) {
            int size = list.size();
            for (int i = 0; i < size; i++) {
                if (a((SidecarDisplayFeature) list.get(i), (SidecarDisplayFeature) list2.get(i))) {
                }
            }
            return true;
        }
        return false;
    }

    public final ri c(SidecarWindowLayoutInfo sidecarWindowLayoutInfo, SidecarDeviceState sidecarDeviceState) {
        if (sidecarWindowLayoutInfo == null) {
            return new ri(d5.c);
        }
        SidecarDeviceState sidecarDeviceState2 = new SidecarDeviceState();
        we.d(sidecarDeviceState2, we.b(sidecarDeviceState));
        return new ri(d(we.c(sidecarWindowLayoutInfo), sidecarDeviceState2));
    }

    public final ArrayList d(List list, SidecarDeviceState sidecarDeviceState) {
        ArrayList arrayList = new ArrayList();
        Iterator it = list.iterator();
        while (it.hasNext()) {
            e9 e = e((SidecarDisplayFeature) it.next(), sidecarDeviceState);
            if (e != null) {
                arrayList.add(e);
            }
        }
        return arrayList;
    }

    /* JADX WARN: Code restructure failed: missing block: B:16:0x0058, code lost:
    
        if (r6 == 4) goto L25;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final defpackage.e9 e(androidx.window.sidecar.SidecarDisplayFeature r5, androidx.window.sidecar.SidecarDeviceState r6) {
        /*
            r4 = this;
            b8 r0 = defpackage.b8.e
            r5.getClass()
            n0 r1 = defpackage.n0.d
            r2 = 0
            int r4 = r4.a
            if (r4 == 0) goto L70
            ih r3 = new ih
            r3.<init>(r5, r4, r1)
            java.lang.String r4 = "Type must be either TYPE_FOLD or TYPE_HINGE"
            xe r1 = defpackage.xe.d
            zi r4 = r3.n(r4, r1)
            java.lang.String r1 = "Feature bounds must not be 0"
            ye r3 = defpackage.ye.d
            zi r4 = r4.n(r1, r3)
            java.lang.String r1 = "TYPE_FOLD must have 0 area"
            ze r3 = defpackage.ze.d
            zi r4 = r4.n(r1, r3)
            java.lang.String r1 = "Feature be pinned to either left or top"
            af r3 = defpackage.af.d
            zi r4 = r4.n(r1, r3)
            java.lang.Object r4 = r4.d()
            androidx.window.sidecar.SidecarDisplayFeature r4 = (androidx.window.sidecar.SidecarDisplayFeature) r4
            if (r4 != 0) goto L3a
            goto L6f
        L3a:
            int r4 = r4.getType()
            r1 = 2
            r3 = 1
            if (r4 == r3) goto L48
            if (r4 == r1) goto L45
            goto L6f
        L45:
            b8 r4 = defpackage.b8.h
            goto L4a
        L48:
            b8 r4 = defpackage.b8.g
        L4a:
            int r6 = defpackage.we.b(r6)
            if (r6 == 0) goto L6f
            if (r6 == r3) goto L6f
            if (r6 == r1) goto L5b
            r1 = 3
            if (r6 == r1) goto L5d
            r1 = 4
            if (r6 == r1) goto L6f
            goto L5d
        L5b:
            b8 r0 = defpackage.b8.f
        L5d:
            e9 r6 = new e9
            h1 r1 = new h1
            android.graphics.Rect r5 = r5.getRect()
            r5.getClass()
            r1.<init>(r5)
            r6.<init>(r1, r4, r0)
            return r6
        L6f:
            return r2
        L70:
            throw r2
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.bf.e(androidx.window.sidecar.SidecarDisplayFeature, androidx.window.sidecar.SidecarDeviceState):e9");
    }
}
