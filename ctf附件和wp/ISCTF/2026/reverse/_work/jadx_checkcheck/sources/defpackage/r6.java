package defpackage;

import android.app.Activity;
import android.content.Intent;
import io.flutter.embedding.engine.plugins.lifecycle.HiddenLifecycleReference;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r6 {
    public final Activity a;
    public final HashSet b = new HashSet();
    public final HashSet c = new HashSet();
    public final HashSet d = new HashSet();
    public final HashSet e = new HashSet();
    public final HashSet f;

    public r6(Activity activity, xa xaVar) {
        new HashSet();
        this.f = new HashSet();
        this.a = activity;
        new HiddenLifecycleReference(xaVar);
    }

    public final boolean a(int i, int i2, Intent intent) {
        Iterator it = new HashSet(this.c).iterator();
        while (true) {
            boolean z = false;
            while (it.hasNext()) {
                HashMap hashMap = ((fd) it.next()).d;
                if (hashMap.containsKey(Integer.valueOf(i))) {
                    ((vb) hashMap.remove(Integer.valueOf(i))).d(i2 == -1 ? intent.getStringExtra("android.intent.extra.PROCESS_TEXT") : null);
                } else if (z) {
                }
                z = true;
            }
            return z;
        }
    }
}
