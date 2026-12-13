package androidx.core.app;

import android.app.PictureInPictureParams;
import android.app.RemoteAction;
import android.graphics.Rect;
import android.os.Build;
import android.util.Rational;
import java.util.List;

/* loaded from: classes.dex */
public final class PictureInPictureParamsCompat {
    public final List actions;
    public final Rational aspectRatio;
    public final RemoteAction closeAction;
    public final Rational expandedAspectRatio;
    public final boolean isEnabled;
    public final boolean isSeamlessResizeEnabled;
    public final Rect sourceRectHint;
    public final CharSequence subTitle;
    public final CharSequence title;

    public final boolean isEnabled() {
        return this.isEnabled;
    }

    public final PictureInPictureParams toPictureInPictureParams() {
        int i = Build.VERSION.SDK_INT;
        if (i >= 33) {
            return Api33Impl.create(this.aspectRatio, this.actions, this.sourceRectHint, this.isEnabled, this.isSeamlessResizeEnabled, this.expandedAspectRatio, this.closeAction, this.title, this.subTitle);
        }
        Rational rational = this.aspectRatio;
        if (i >= 31) {
            return Api31Impl.create(rational, this.actions, this.sourceRectHint, this.isEnabled, this.isSeamlessResizeEnabled);
        }
        return Api26Impl.create(rational, this.actions, this.sourceRectHint);
    }

    public static final class Api26Impl {
        public static final Api26Impl INSTANCE = new Api26Impl();

        public static final PictureInPictureParams create(Rational rational, List list, Rect rect) {
            list.getClass();
            PictureInPictureParams build = new PictureInPictureParams.Builder().setAspectRatio(rational).setActions(list).setSourceRectHint(rect).build();
            build.getClass();
            return build;
        }
    }

    public static final class Api31Impl {
        public static final Api31Impl INSTANCE = new Api31Impl();

        public static final PictureInPictureParams create(Rational rational, List list, Rect rect, boolean z, boolean z2) {
            list.getClass();
            PictureInPictureParams build = new PictureInPictureParams.Builder().setAspectRatio(rational).setActions(list).setSourceRectHint(rect).setAutoEnterEnabled(z).setSeamlessResizeEnabled(z2).build();
            build.getClass();
            return build;
        }
    }

    public static final class Api33Impl {
        public static final Api33Impl INSTANCE = new Api33Impl();

        public static final PictureInPictureParams create(Rational rational, List list, Rect rect, boolean z, boolean z2, Rational rational2, RemoteAction remoteAction, CharSequence charSequence, CharSequence charSequence2) {
            list.getClass();
            PictureInPictureParams build = new PictureInPictureParams.Builder().setAspectRatio(rational).setActions(list).setSourceRectHint(rect).setAutoEnterEnabled(z).setSeamlessResizeEnabled(z2).setExpandedAspectRatio(rational2).setCloseAction(remoteAction).setTitle(charSequence).setSubtitle(charSequence2).build();
            build.getClass();
            return build;
        }
    }
}
