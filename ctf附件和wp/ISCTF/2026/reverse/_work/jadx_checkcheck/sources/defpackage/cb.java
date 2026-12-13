package defpackage;

import android.os.Looper;
import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.concurrent.atomic.AtomicReference;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class cb extends xa {
    public final boolean a;
    public c6 b;
    public wa c;
    public final WeakReference d;
    public boolean e;
    public final vf f;

    public cb(bb bbVar) {
        new AtomicReference();
        this.a = true;
        this.b = new c6();
        wa waVar = wa.d;
        this.c = waVar;
        new ArrayList();
        this.d = new WeakReference(bbVar);
        this.f = new vf(waVar);
    }

    public final void a(va vaVar) {
        wa waVar;
        vaVar.getClass();
        if (this.a) {
            ((r0) r0.n().m).getClass();
            if (Looper.getMainLooper().getThread() != Thread.currentThread()) {
                o.b("Method handleLifecycleEvent must be called on the main thread");
                return;
            }
        }
        int i = ua.a[vaVar.ordinal()];
        wa waVar2 = wa.c;
        switch (i) {
            case 1:
            case 2:
                waVar = wa.e;
                break;
            case 3:
            case 4:
                waVar = wa.f;
                break;
            case 5:
                waVar = wa.g;
                break;
            case 6:
                waVar = waVar2;
                break;
            default:
                throw new IllegalArgumentException(vaVar + " has no target state");
        }
        wa waVar3 = this.c;
        if (waVar3 == waVar) {
            return;
        }
        wa waVar4 = wa.d;
        WeakReference weakReference = this.d;
        if (waVar3 == waVar4 && waVar == waVar2) {
            StringBuilder sb = new StringBuilder("no event down from ");
            sb.append(this.c);
            Object obj = weakReference.get();
            sb.append(" in component ");
            sb.append(obj);
            throw new IllegalStateException(sb.toString().toString());
        }
        this.c = waVar;
        if (this.e) {
            return;
        }
        this.e = true;
        if (((bb) weakReference.get()) == null) {
            o.b("LifecycleOwner of this LifecycleRegistry is already garbage collected. It is too late to change lifecycle state.");
            return;
        }
        this.b.getClass();
        this.f.b(this.c);
        this.e = false;
        if (this.c == waVar2) {
            this.b = new c6();
        }
    }
}
