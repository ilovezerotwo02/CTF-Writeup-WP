package defpackage;

import android.app.ActivityManager;
import android.view.DisplayCutout;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract /* synthetic */ class m {
    public static /* synthetic */ ActivityManager.TaskDescription b(String str, int i) {
        return new ActivityManager.TaskDescription(str, 0, i);
    }

    public static /* bridge */ /* synthetic */ DisplayCutout i(Object obj) {
        return (DisplayCutout) obj;
    }

    public static /* bridge */ /* synthetic */ boolean s(Object obj) {
        return obj instanceof DisplayCutout;
    }
}
