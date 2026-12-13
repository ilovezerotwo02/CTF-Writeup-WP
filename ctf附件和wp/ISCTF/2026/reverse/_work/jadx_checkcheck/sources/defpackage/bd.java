package defpackage;

import android.util.SparseArray;
import android.view.View;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.embedding.engine.renderer.e;
import io.flutter.plugin.editing.b;
import java.util.HashMap;
import java.util.HashSet;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class bd implements wc {
    public k6 d;
    public y7 e;
    public e g;
    public b h;
    public b0 i;
    public final p0 v;
    public FlutterJNI f = null;
    public int q = 0;
    public boolean r = false;
    public boolean s = true;
    public final b0 w = new b0(19, this);
    public final z6 c = new z6(2);
    public final HashMap k = new HashMap();
    public final c0 j = new c0();
    public final HashMap l = new HashMap();
    public final SparseArray o = new SparseArray();
    public final HashSet t = new HashSet();
    public final HashSet u = new HashSet();
    public final SparseArray p = new SparseArray();
    public final SparseArray m = new SparseArray();
    public final SparseArray n = new SparseArray();

    public bd() {
        if (p0.g == null) {
            p0.g = new p0(10);
        }
        this.v = p0.g;
    }

    public static void a(bd bdVar, tc tcVar) {
        int i = tcVar.c;
        if (i == 0 || i == 1) {
            return;
        }
        throw new IllegalStateException("Trying to create a view with unknown direction value: " + i + "(view id: " + tcVar.a + ")");
    }

    public final void b() {
        int i = 0;
        while (true) {
            SparseArray sparseArray = this.o;
            if (i >= sparseArray.size()) {
                return;
            }
            nc ncVar = (nc) sparseArray.valueAt(i);
            ncVar.c();
            ncVar.a.close();
            i++;
        }
    }

    @Override // defpackage.wc
    public final void c() {
        this.j.a = null;
    }

    public final void d(boolean z) {
        int i = 0;
        while (true) {
            SparseArray sparseArray = this.o;
            if (i >= sparseArray.size()) {
                break;
            }
            int keyAt = sparseArray.keyAt(i);
            nc ncVar = (nc) sparseArray.valueAt(i);
            if (this.t.contains(Integer.valueOf(keyAt))) {
                q6 q6Var = this.e.i;
                if (q6Var != null) {
                    ncVar.a(q6Var.b);
                }
                z &= ncVar.e();
            } else {
                if (!this.r) {
                    ncVar.c();
                }
                ncVar.setVisibility(8);
                this.e.removeView(ncVar);
            }
            i++;
        }
        int i2 = 0;
        while (true) {
            SparseArray sparseArray2 = this.n;
            if (i2 >= sparseArray2.size()) {
                return;
            }
            int keyAt2 = sparseArray2.keyAt(i2);
            View view = (View) sparseArray2.get(keyAt2);
            if (!this.u.contains(Integer.valueOf(keyAt2)) || (!z && this.s)) {
                view.setVisibility(8);
            } else {
                view.setVisibility(0);
            }
            i2++;
        }
    }

    public final void e() {
        if (!this.s || this.r) {
            return;
        }
        y7 y7Var = this.e;
        y7Var.e.b();
        c7 c7Var = y7Var.d;
        if (c7Var == null) {
            c7 c7Var2 = new c7(y7Var.getContext(), y7Var.getWidth(), y7Var.getHeight(), 1);
            y7Var.d = c7Var2;
            y7Var.addView(c7Var2);
        } else {
            c7Var.g(y7Var.getWidth(), y7Var.getHeight());
        }
        y7Var.f = y7Var.e;
        c7 c7Var3 = y7Var.d;
        y7Var.e = c7Var3;
        q6 q6Var = y7Var.i;
        if (q6Var != null) {
            c7Var3.a(q6Var.b);
        }
        this.r = true;
    }

    public final int f(double d) {
        return (int) Math.round(d * this.d.getResources().getDisplayMetrics().density);
    }

    @Override // defpackage.wc
    public final void g(io.flutter.view.b bVar) {
        this.j.a = bVar;
    }

    @Override // defpackage.wc
    public final boolean k(int i) {
        return this.k.containsKey(Integer.valueOf(i));
    }

    @Override // defpackage.wc
    public final void q(int i) {
        if (k(i)) {
            ((ph) this.k.get(Integer.valueOf(i))).getClass();
        } else {
            if (this.m.get(i) == null) {
                return;
            }
            o.a();
        }
    }
}
