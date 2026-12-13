package defpackage;

import android.content.Context;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import androidx.profileinstaller.ProfileInstallerInitializer;
import java.util.Random;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class ld implements Runnable {
    public final /* synthetic */ int c;
    public final /* synthetic */ Context d;

    public /* synthetic */ ld(ProfileInstallerInitializer profileInstallerInitializer, Context context) {
        this.c = 0;
        this.d = context;
    }

    @Override // java.lang.Runnable
    public final void run() {
        int i = this.c;
        Context context = this.d;
        switch (i) {
            case 0:
                (Build.VERSION.SDK_INT >= 28 ? od.a(Looper.getMainLooper()) : new Handler(Looper.getMainLooper())).postDelayed(new ld(context, 1), new Random().nextInt(Math.max(1000, 1)) + 5000);
                break;
            case 1:
                new ThreadPoolExecutor(0, 1, 0L, TimeUnit.MILLISECONDS, new LinkedBlockingQueue()).execute(new ld(context, 2));
                break;
            default:
                g4.n(context, new jd(), g4.l, false);
                break;
        }
    }

    public /* synthetic */ ld(Context context, int i) {
        this.c = i;
        this.d = context;
    }
}
