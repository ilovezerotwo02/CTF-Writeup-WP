package defpackage;

import android.content.Context;
import androidx.window.extensions.layout.WindowLayoutComponent;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class w5 implements vh {
    public final WindowLayoutComponent a;
    public final ReentrantLock b = new ReentrantLock();
    public final LinkedHashMap c = new LinkedHashMap();
    public final LinkedHashMap d = new LinkedHashMap();

    public w5(WindowLayoutComponent windowLayoutComponent) {
        this.a = windowLayoutComponent;
    }

    @Override // defpackage.vh
    public final void a(u7 u7Var) {
        LinkedHashMap linkedHashMap = this.c;
        LinkedHashMap linkedHashMap2 = this.d;
        ReentrantLock reentrantLock = this.b;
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
                    this.a.removeWindowLayoutInfoListener(acVar);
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
        LinkedHashMap linkedHashMap = this.c;
        ReentrantLock reentrantLock = this.b;
        reentrantLock.lock();
        try {
            ac acVar = (ac) linkedHashMap.get(context);
            LinkedHashMap linkedHashMap2 = this.d;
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
                this.a.addWindowLayoutInfoListener(context, acVar2);
            }
            reentrantLock.unlock();
        } catch (Throwable th) {
            reentrantLock.unlock();
            throw th;
        }
    }
}
