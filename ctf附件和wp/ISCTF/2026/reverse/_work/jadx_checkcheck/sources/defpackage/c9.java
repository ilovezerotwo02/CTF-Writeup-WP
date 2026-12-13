package defpackage;

import android.os.Handler;
import android.os.Looper;
import java.util.concurrent.CancellationException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class c9 extends q3 implements n4 {
    private volatile c9 _immediate;
    public final Handler e;
    public final boolean f;
    public final c9 g;

    public c9(Handler handler, boolean z) {
        this.e = handler;
        this.f = z;
        this._immediate = z ? this : null;
        c9 c9Var = this._immediate;
        if (c9Var == null) {
            c9Var = new c9(handler, true);
            this._immediate = c9Var;
        }
        this.g = c9Var;
    }

    @Override // defpackage.q3
    public final void b(m3 m3Var, Runnable runnable) {
        if (this.e.post(runnable)) {
            return;
        }
        CancellationException cancellationException = new CancellationException("The task was rejected, the handler underlying the dispatcher '" + this + "' was closed");
        aa aaVar = (aa) m3Var.a(n0.j);
        if (aaVar != null) {
            aaVar.g(cancellationException);
        }
        u4.b.b(m3Var, runnable);
    }

    @Override // defpackage.q3
    public final boolean c() {
        return (this.f && p9.a(Looper.myLooper(), this.e.getLooper())) ? false : true;
    }

    public final boolean equals(Object obj) {
        return (obj instanceof c9) && ((c9) obj).e == this.e;
    }

    public final int hashCode() {
        return System.identityHashCode(this.e);
    }

    @Override // defpackage.q3
    public final String toString() {
        c9 c9Var;
        String str;
        k4 k4Var = u4.a;
        c9 c9Var2 = ob.a;
        if (this == c9Var2) {
            str = "Dispatchers.Main";
        } else {
            try {
                c9Var = c9Var2.g;
            } catch (UnsupportedOperationException unused) {
                c9Var = null;
            }
            str = this == c9Var ? "Dispatchers.Main.immediate" : null;
        }
        if (str != null) {
            return str;
        }
        String handler = this.e.toString();
        if (!this.f) {
            return handler;
        }
        return handler + ".immediate";
    }
}
