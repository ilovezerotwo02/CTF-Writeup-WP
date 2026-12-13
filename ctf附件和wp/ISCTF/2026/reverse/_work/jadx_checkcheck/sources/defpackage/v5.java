package defpackage;

import android.app.Activity;
import android.content.Context;
import androidx.window.extensions.layout.WindowLayoutComponent;
import androidx.window.extensions.layout.WindowLayoutInfo;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class v5 implements vh {
    public final WindowLayoutComponent a;
    public final d3 b;
    public final ReentrantLock c = new ReentrantLock();
    public final LinkedHashMap d = new LinkedHashMap();
    public final LinkedHashMap e = new LinkedHashMap();
    public final LinkedHashMap f = new LinkedHashMap();

    public v5(WindowLayoutComponent windowLayoutComponent, d3 d3Var) {
        this.a = windowLayoutComponent;
        this.b = d3Var;
    }

    @Override // defpackage.vh
    public final void a(u7 u7Var) {
        LinkedHashMap linkedHashMap = this.d;
        LinkedHashMap linkedHashMap2 = this.e;
        ReentrantLock reentrantLock = this.c;
        reentrantLock.lock();
        try {
            Context context = (Context) linkedHashMap2.get(u7Var);
            if (context == null) {
                return;
            }
            ac acVar = (ac) linkedHashMap.get(context);
            if (acVar == null) {
                return;
            }
            LinkedHashSet linkedHashSet = acVar.d;
            ReentrantLock reentrantLock2 = acVar.b;
            reentrantLock2.lock();
            try {
                linkedHashSet.remove(u7Var);
                reentrantLock2.unlock();
                linkedHashMap2.remove(u7Var);
                if (linkedHashSet.isEmpty()) {
                    linkedHashMap.remove(context);
                    c3 c3Var = (c3) this.f.remove(acVar);
                    if (c3Var != null) {
                        c3Var.a.invoke(c3Var.b, c3Var.c);
                    }
                }
            } catch (Throwable th) {
                reentrantLock2.unlock();
                throw th;
            }
        } finally {
            reentrantLock.unlock();
        }
    }

    @Override // defpackage.vh
    public final void b(Context context, jd jdVar, u7 u7Var) {
        gh ghVar;
        LinkedHashMap linkedHashMap = this.d;
        ReentrantLock reentrantLock = this.c;
        reentrantLock.lock();
        try {
            ac acVar = (ac) linkedHashMap.get(context);
            LinkedHashMap linkedHashMap2 = this.e;
            if (acVar != null) {
                acVar.b(u7Var);
                linkedHashMap2.put(u7Var, context);
                ghVar = gh.a;
            } else {
                ghVar = null;
            }
            if (ghVar == null) {
                ac acVar2 = new ac(context);
                linkedHashMap.put(context, acVar2);
                linkedHashMap2.put(u7Var, context);
                acVar2.b(u7Var);
                if (!(context instanceof Activity)) {
                    acVar2.accept(new WindowLayoutInfo(d5.c));
                    reentrantLock.unlock();
                    return;
                } else {
                    this.f.put(acVar2, this.b.a(this.a, wd.a(WindowLayoutInfo.class), (Activity) context, new u5(1, acVar2, ac.class, "accept", "accept(Landroidx/window/extensions/layout/WindowLayoutInfo;)V", 0)));
                }
            }
            reentrantLock.unlock();
        } catch (Throwable th) {
            reentrantLock.unlock();
            throw th;
        }
    }
}
