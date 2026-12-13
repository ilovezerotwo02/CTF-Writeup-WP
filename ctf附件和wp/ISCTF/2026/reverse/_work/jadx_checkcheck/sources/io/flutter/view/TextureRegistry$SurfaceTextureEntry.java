package io.flutter.view;

import android.graphics.SurfaceTexture;
import defpackage.vg;
import defpackage.wg;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public interface TextureRegistry$SurfaceTextureEntry {
    /* synthetic */ long id();

    /* synthetic */ void release();

    SurfaceTexture surfaceTexture();

    default void setOnFrameConsumedListener(vg vgVar) {
    }

    default void setOnTrimMemoryListener(wg wgVar) {
    }
}
