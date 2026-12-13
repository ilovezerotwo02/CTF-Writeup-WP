package defpackage;

import android.content.res.Configuration;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class v {
    public static boolean a(Configuration configuration) {
        int i;
        i = configuration.fontWeightAdjustment;
        return i != Integer.MAX_VALUE && i >= 300;
    }
}
