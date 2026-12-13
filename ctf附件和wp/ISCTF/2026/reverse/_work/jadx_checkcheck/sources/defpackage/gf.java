package defpackage;

import android.app.Activity;
import android.content.Context;
import android.os.IBinder;
import android.view.Window;
import android.view.WindowManager;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class gf implements vh {
    public static volatile gf c;
    public static final ReentrantLock d = new ReentrantLock();
    public final s5 a;
    public final CopyOnWriteArrayList b = new CopyOnWriteArrayList();

    public gf(ef efVar) {
        this.a = efVar;
        if (efVar != null) {
            efVar.d(new b0(29, this));
        }
    }

    @Override // defpackage.vh
    public final void a(u7 u7Var) {
        synchronized (d) {
            try {
                if (this.a == null) {
                    return;
                }
                ArrayList arrayList = new ArrayList();
                Iterator it = this.b.iterator();
                while (it.hasNext()) {
                    ff ffVar = (ff) it.next();
                    if (ffVar.b == u7Var) {
                        arrayList.add(ffVar);
                    }
                }
                this.b.removeAll(arrayList);
                int size = arrayList.size();
                int i = 0;
                while (i < size) {
                    Object obj = arrayList.get(i);
                    i++;
                    Activity activity = ((ff) obj).a;
                    CopyOnWriteArrayList copyOnWriteArrayList = this.b;
                    if (copyOnWriteArrayList == null || !copyOnWriteArrayList.isEmpty()) {
                        Iterator it2 = copyOnWriteArrayList.iterator();
                        while (it2.hasNext()) {
                            if (((ff) it2.next()).a.equals(activity)) {
                                break;
                            }
                        }
                    }
                    s5 s5Var = this.a;
                    if (s5Var != null) {
                        ((ef) s5Var).b(activity);
                    }
                }
            } catch (Throwable th) {
                throw th;
            }
        }
    }

    @Override // defpackage.vh
    public final void b(Context context, jd jdVar, u7 u7Var) {
        Object obj;
        WindowManager.LayoutParams attributes;
        gh ghVar = null;
        r1 = null;
        IBinder iBinder = null;
        Activity activity = context instanceof Activity ? (Activity) context : null;
        d5 d5Var = d5.c;
        if (activity != null) {
            ReentrantLock reentrantLock = d;
            reentrantLock.lock();
            try {
                s5 s5Var = this.a;
                if (s5Var == null) {
                    u7Var.accept(new ri(d5Var));
                    return;
                }
                CopyOnWriteArrayList copyOnWriteArrayList = this.b;
                boolean z = false;
                if (copyOnWriteArrayList == null || !copyOnWriteArrayList.isEmpty()) {
                    Iterator it = copyOnWriteArrayList.iterator();
                    while (true) {
                        if (!it.hasNext()) {
                            break;
                        } else if (((ff) it.next()).a.equals(activity)) {
                            z = true;
                            break;
                        }
                    }
                }
                ff ffVar = new ff(activity, jdVar, u7Var);
                copyOnWriteArrayList.add(ffVar);
                if (z) {
                    Iterator it2 = copyOnWriteArrayList.iterator();
                    while (true) {
                        if (!it2.hasNext()) {
                            obj = null;
                            break;
                        } else {
                            obj = it2.next();
                            if (activity.equals(((ff) obj).a)) {
                                break;
                            }
                        }
                    }
                    ff ffVar2 = (ff) obj;
                    ri riVar = ffVar2 != null ? ffVar2.c : null;
                    if (riVar != null) {
                        ffVar.c = riVar;
                        ffVar.b.accept(riVar);
                    }
                } else {
                    ef efVar = (ef) s5Var;
                    Window window = activity.getWindow();
                    if (window != null && (attributes = window.getAttributes()) != null) {
                        iBinder = attributes.token;
                    }
                    if (iBinder != null) {
                        efVar.c(iBinder, activity);
                    } else {
                        activity.getWindow().getDecorView().addOnAttachStateChangeListener(new df(efVar, activity));
                    }
                }
                reentrantLock.unlock();
                ghVar = gh.a;
            } finally {
                reentrantLock.unlock();
            }
        }
        if (ghVar == null) {
            u7Var.accept(new ri(d5Var));
        }
    }
}
