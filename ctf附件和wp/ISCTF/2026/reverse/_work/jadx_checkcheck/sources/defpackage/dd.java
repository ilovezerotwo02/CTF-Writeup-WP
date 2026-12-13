package defpackage;

import android.app.Activity;
import android.app.Fragment;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class dd extends a5 {
    final /* synthetic */ ed this$0;

    /* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
    public static final class a extends a5 {
        final /* synthetic */ ed this$0;

        public a(ed edVar) {
            this.this$0 = edVar;
        }

        @Override // android.app.Application.ActivityLifecycleCallbacks
        public void onActivityPostResumed(Activity activity) {
            activity.getClass();
            this.this$0.b();
        }

        @Override // android.app.Application.ActivityLifecycleCallbacks
        public void onActivityPostStarted(Activity activity) {
            activity.getClass();
            ed edVar = this.this$0;
            int i = edVar.a + 1;
            edVar.a = i;
            if (i == 1 && edVar.d) {
                edVar.f.a(va.ON_START);
                edVar.d = false;
            }
        }
    }

    public dd(ed edVar) {
        this.this$0 = edVar;
    }

    @Override // defpackage.a5, android.app.Application.ActivityLifecycleCallbacks
    public void onActivityCreated(Activity activity, Bundle bundle) {
        activity.getClass();
        if (Build.VERSION.SDK_INT < 29) {
            int i = ce.b;
            Fragment findFragmentByTag = activity.getFragmentManager().findFragmentByTag("androidx.lifecycle.LifecycleDispatcher.report_fragment_tag");
            findFragmentByTag.getClass();
            ((ce) findFragmentByTag).a = this.this$0.h;
        }
    }

    @Override // defpackage.a5, android.app.Application.ActivityLifecycleCallbacks
    public void onActivityPaused(Activity activity) {
        activity.getClass();
        ed edVar = this.this$0;
        int i = edVar.b - 1;
        edVar.b = i;
        if (i == 0) {
            Handler handler = edVar.e;
            handler.getClass();
            handler.postDelayed(edVar.g, 700L);
        }
    }

    @Override // android.app.Application.ActivityLifecycleCallbacks
    public void onActivityPreCreated(Activity activity, Bundle bundle) {
        activity.getClass();
        cd.a(activity, new a(this.this$0));
    }

    @Override // defpackage.a5, android.app.Application.ActivityLifecycleCallbacks
    public void onActivityStopped(Activity activity) {
        activity.getClass();
        ed edVar = this.this$0;
        int i = edVar.a - 1;
        edVar.a = i;
        if (i == 0 && edVar.c) {
            edVar.f.a(va.ON_STOP);
            edVar.d = true;
        }
    }
}
