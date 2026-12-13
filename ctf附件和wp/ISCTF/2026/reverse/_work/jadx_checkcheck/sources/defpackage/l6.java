package defpackage;

import android.os.Build;
import io.flutter.embedding.engine.renderer.e;
import java.util.Iterator;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class l6 implements s7 {
    public final /* synthetic */ int a;
    public final /* synthetic */ Object b;

    public /* synthetic */ l6(int i, Object obj) {
        this.a = i;
        this.b = obj;
    }

    @Override // defpackage.s7
    public final void a() {
        int i = this.a;
        Object obj = this.b;
        switch (i) {
            case 0:
                n6 n6Var = (n6) obj;
                n6Var.a.getClass();
                n6Var.h = false;
                break;
            case 1:
                ((e) obj).c = false;
                break;
            case 2:
                y7 y7Var = (y7) obj;
                y7Var.h = false;
                Iterator it = y7Var.g.iterator();
                while (it.hasNext()) {
                    ((s7) it.next()).a();
                }
                break;
        }
    }

    @Override // defpackage.s7
    public final void b() {
        int i = this.a;
        Object obj = this.b;
        switch (i) {
            case 0:
                n6 n6Var = (n6) obj;
                k6 k6Var = n6Var.a;
                if (Build.VERSION.SDK_INT >= 29) {
                    k6Var.reportFullyDrawn();
                } else {
                    k6Var.getClass();
                }
                n6Var.h = true;
                n6Var.i = true;
                break;
            case 1:
                ((e) obj).c = true;
                break;
            case 2:
                y7 y7Var = (y7) obj;
                y7Var.h = true;
                Iterator it = y7Var.g.iterator();
                while (it.hasNext()) {
                    ((s7) it.next()).b();
                }
                break;
            default:
                hg hgVar = (hg) obj;
                hgVar.a.setAlpha(1.0f);
                e eVar = hgVar.b;
                if (eVar != null) {
                    eVar.c(this);
                    break;
                }
                break;
        }
    }

    private final void c() {
    }
}
