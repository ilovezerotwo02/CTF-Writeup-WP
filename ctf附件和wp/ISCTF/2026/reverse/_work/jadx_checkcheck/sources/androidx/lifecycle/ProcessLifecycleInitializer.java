package androidx.lifecycle;

import android.app.Application;
import android.content.Context;
import android.os.Handler;
import defpackage.ab;
import defpackage.d5;
import defpackage.dd;
import defpackage.ed;
import defpackage.m9;
import defpackage.o;
import defpackage.q0;
import defpackage.va;
import defpackage.za;
import java.util.HashSet;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ProcessLifecycleInitializer implements m9 {
    @Override // defpackage.m9
    public final List a() {
        return d5.c;
    }

    @Override // defpackage.m9
    public final Object b(Context context) {
        context.getClass();
        q0 e = q0.e(context);
        e.getClass();
        if (!((HashSet) e.b).contains(ProcessLifecycleInitializer.class)) {
            o.b("ProcessLifecycleInitializer cannot be initialized lazily.\n               Please ensure that you have:\n               <meta-data\n                   android:name='androidx.lifecycle.ProcessLifecycleInitializer'\n                   android:value='androidx.startup' />\n               under InitializationProvider in your AndroidManifest.xml");
            return null;
        }
        if (!ab.a.getAndSet(true)) {
            Context applicationContext = context.getApplicationContext();
            applicationContext.getClass();
            ((Application) applicationContext).registerActivityLifecycleCallbacks(new za());
        }
        ed edVar = ed.i;
        edVar.getClass();
        edVar.e = new Handler();
        edVar.f.a(va.ON_CREATE);
        Context applicationContext2 = context.getApplicationContext();
        applicationContext2.getClass();
        ((Application) applicationContext2).registerActivityLifecycleCallbacks(new dd(edVar));
        return edVar;
    }
}
