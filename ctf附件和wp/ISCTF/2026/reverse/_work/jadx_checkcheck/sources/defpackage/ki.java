package defpackage;

import android.os.Build;
import android.view.View;
import java.util.Objects;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class ki {
    public static final /* synthetic */ int b = 0;
    public final mi a;

    static {
        int i = Build.VERSION.SDK_INT;
        (i >= 30 ? new di() : i >= 29 ? new ci() : new bi()).b().a.a().a.b().a.c();
    }

    public ki(mi miVar) {
        this.a = miVar;
    }

    public mi a() {
        return this.a;
    }

    public mi b() {
        return this.a;
    }

    public mi c() {
        return this.a;
    }

    public w4 e() {
        return null;
    }

    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof ki)) {
            return false;
        }
        ki kiVar = (ki) obj;
        return l() == kiVar.l() && k() == kiVar.k() && Objects.equals(i(), kiVar.i()) && Objects.equals(g(), kiVar.g()) && Objects.equals(e(), kiVar.e());
    }

    public o9 f() {
        return i();
    }

    public o9 g() {
        return o9.e;
    }

    public o9 h() {
        return i();
    }

    public int hashCode() {
        return Objects.hash(Boolean.valueOf(l()), Boolean.valueOf(k()), i(), g(), e());
    }

    public o9 i() {
        return o9.e;
    }

    public o9 j() {
        return i();
    }

    public boolean k() {
        return false;
    }

    public boolean l() {
        return false;
    }

    public boolean m(int i) {
        return true;
    }

    public void d(View view) {
    }

    public void n(o9[] o9VarArr) {
    }

    public void o(mi miVar) {
    }

    public void p(o9 o9Var) {
    }
}
