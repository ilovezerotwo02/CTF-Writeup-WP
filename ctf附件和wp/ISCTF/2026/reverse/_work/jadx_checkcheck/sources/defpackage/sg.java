package defpackage;

import android.graphics.Rect;
import android.view.View;
import io.flutter.plugin.editing.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class sg implements i9 {
    public final /* synthetic */ b a;

    public /* synthetic */ sg(b bVar) {
        this.a = bVar;
    }

    public void a(int i, pg pgVar) {
        b bVar = this.a;
        bVar.c();
        bVar.f = pgVar;
        bVar.e = new ug(2, i);
        bVar.h.e(bVar);
        g0 g0Var = pgVar.j;
        bVar.h = new hb(g0Var != null ? (rg) g0Var.d : null, bVar.a);
        bVar.d(pgVar);
        bVar.i = true;
        if (bVar.e.a == 3) {
            bVar.p = false;
        }
        bVar.m = null;
        bVar.h.a(bVar);
    }

    public void b(double d, double d2, double[] dArr) {
        double[] dArr2 = new double[4];
        boolean z = dArr[3] == 0.0d && dArr[7] == 0.0d && dArr[15] == 1.0d;
        double d3 = dArr[12];
        double d4 = dArr[15];
        double d5 = d3 / d4;
        dArr2[1] = d5;
        dArr2[0] = d5;
        double d6 = dArr[13] / d4;
        dArr2[3] = d6;
        dArr2[2] = d6;
        tg tgVar = new tg(z, dArr, dArr2);
        tgVar.a(d, 0.0d);
        tgVar.a(d, d2);
        tgVar.a(0.0d, d2);
        b bVar = this.a;
        double d7 = bVar.a.getContext().getResources().getDisplayMetrics().density;
        bVar.m = new Rect((int) (dArr2[0] * d7), (int) (dArr2[2] * d7), (int) Math.ceil(dArr2[1] * d7), (int) Math.ceil(dArr2[3] * d7));
    }

    public void c(rg rgVar) {
        rg rgVar2;
        int i;
        int i2;
        b bVar = this.a;
        View view = bVar.a;
        if (!bVar.i && (rgVar2 = bVar.o) != null && (i = rgVar2.d) >= 0 && (i2 = rgVar2.e) > i) {
            int i3 = i2 - i;
            int i4 = rgVar.e;
            int i5 = rgVar.d;
            boolean z = true;
            if (i3 == i4 - i5) {
                int i6 = 0;
                while (true) {
                    if (i6 >= i3) {
                        z = false;
                        break;
                    } else if (rgVar2.a.charAt(i6 + i) != rgVar.a.charAt(i6 + i5)) {
                        break;
                    } else {
                        i6++;
                    }
                }
            }
            bVar.i = z;
        }
        bVar.o = rgVar;
        bVar.h.f(rgVar);
        if (bVar.i) {
            bVar.b.restartInput(view);
            bVar.i = false;
        }
    }
}
