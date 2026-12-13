package androidx.core.app;

import android.app.PictureInPictureUiState;
import android.os.Build;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public final class PictureInPictureUiStateCompat {
    public static final Companion Companion = new Companion(null);
    public final boolean isStashed;
    public final boolean isTransitioningToPip;

    public PictureInPictureUiStateCompat(boolean z, boolean z2) {
        this.isStashed = z;
        this.isTransitioningToPip = z2;
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        public final PictureInPictureUiStateCompat fromPictureInPictureUiState(PictureInPictureUiState pictureInPictureUiState) {
            boolean isStashed;
            boolean isStashed2;
            boolean isTransitioningToPip;
            pictureInPictureUiState.getClass();
            int i = Build.VERSION.SDK_INT;
            if (i >= 35) {
                isStashed2 = pictureInPictureUiState.isStashed();
                isTransitioningToPip = pictureInPictureUiState.isTransitioningToPip();
                return new PictureInPictureUiStateCompat(isStashed2, isTransitioningToPip);
            }
            if (i >= 31) {
                isStashed = pictureInPictureUiState.isStashed();
                return new PictureInPictureUiStateCompat(isStashed, false);
            }
            return new PictureInPictureUiStateCompat(false, false);
        }
    }
}
