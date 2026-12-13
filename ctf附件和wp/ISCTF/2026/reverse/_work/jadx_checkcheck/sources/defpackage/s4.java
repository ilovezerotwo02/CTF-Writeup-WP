package defpackage;

import java.util.concurrent.CancellationException;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class s4 extends t4 implements w3, h3 {
    public static final AtomicReferenceFieldUpdater j = AtomicReferenceFieldUpdater.newUpdater(s4.class, Object.class, "_reusableCancellableContinuation");
    private volatile Object _reusableCancellableContinuation;
    public final q3 f;
    public final i3 g;
    public Object h;
    public final Object i;

    public s4(q3 q3Var, i3 i3Var) {
        super(-1);
        this.f = q3Var;
        this.g = i3Var;
        this.h = dh.b;
        m3 m3Var = i3Var.d;
        m3Var.getClass();
        this.i = p9.y(m3Var);
    }

    @Override // defpackage.w3
    public final w3 b() {
        i3 i3Var = this.g;
        if (i3Var != null) {
            return i3Var;
        }
        return null;
    }

    @Override // defpackage.t4
    public final void c(Object obj, CancellationException cancellationException) {
        if (obj instanceof u2) {
            throw null;
        }
    }

    @Override // defpackage.h3
    public final m3 d() {
        m3 m3Var = this.g.d;
        m3Var.getClass();
        return m3Var;
    }

    @Override // defpackage.h3
    public final void f(Object obj) {
        i3 i3Var = this.g;
        m3 m3Var = i3Var.d;
        m3Var.getClass();
        Throwable a = he.a(obj);
        Object t2Var = a == null ? obj : new t2(a, false);
        q3 q3Var = this.f;
        if (q3Var.c()) {
            this.h = t2Var;
            this.e = 0;
            q3Var.b(m3Var, this);
            return;
        }
        h5 a2 = yg.a();
        if (a2.e >= 4294967296L) {
            this.h = t2Var;
            this.e = 0;
            t0 t0Var = a2.g;
            if (t0Var == null) {
                t0Var = new t0();
                a2.g = t0Var;
            }
            t0Var.addLast(this);
            return;
        }
        a2.g(true);
        try {
            m3 m3Var2 = i3Var.d;
            m3Var2.getClass();
            Object A = p9.A(m3Var2, this.i);
            try {
                i3Var.f(obj);
                while (a2.m()) {
                }
            } finally {
                p9.u(m3Var2, A);
            }
        } finally {
            try {
            } finally {
            }
        }
    }

    @Override // defpackage.t4
    public final Object j() {
        Object obj = this.h;
        this.h = dh.b;
        return obj;
    }

    public final String toString() {
        return "DispatchedContinuation[" + this.f + ", " + g4.m(this.g) + ']';
    }

    @Override // defpackage.t4
    public final h3 e() {
        return this;
    }
}
