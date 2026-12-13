package androidx.lifecycle;

import androidx.lifecycle.Lifecycle;
import com.Byte.flag_checker.BuildConfig;
import kotlin.NoWhenBranchMatchedException;
import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;

/* loaded from: classes.dex */
public final class DefaultLifecycleObserverAdapter implements LifecycleEventObserver {
    public final DefaultLifecycleObserver defaultLifecycleObserver;
    public final LifecycleEventObserver lifecycleEventObserver;

    public static final /* synthetic */ class WhenMappings {
        public static final /* synthetic */ int[] $EnumSwitchMapping$0;

        static {
            int[] iArr = new int[Lifecycle.Event.values().length];
            try {
                iArr[Lifecycle.Event.ON_CREATE.ordinal()] = 1;
            } catch (NoSuchFieldError unused) {
            }
            try {
                iArr[Lifecycle.Event.ON_START.ordinal()] = 2;
            } catch (NoSuchFieldError unused2) {
            }
            try {
                iArr[Lifecycle.Event.ON_RESUME.ordinal()] = 3;
            } catch (NoSuchFieldError unused3) {
            }
            try {
                iArr[Lifecycle.Event.ON_PAUSE.ordinal()] = 4;
            } catch (NoSuchFieldError unused4) {
            }
            try {
                iArr[Lifecycle.Event.ON_STOP.ordinal()] = 5;
            } catch (NoSuchFieldError unused5) {
            }
            try {
                iArr[Lifecycle.Event.ON_DESTROY.ordinal()] = 6;
            } catch (NoSuchFieldError unused6) {
            }
            try {
                iArr[Lifecycle.Event.ON_ANY.ordinal()] = 7;
            } catch (NoSuchFieldError unused7) {
            }
            $EnumSwitchMapping$0 = iArr;
        }
    }

    public DefaultLifecycleObserverAdapter(DefaultLifecycleObserver defaultLifecycleObserver, LifecycleEventObserver lifecycleEventObserver) {
        defaultLifecycleObserver.getClass();
        this.defaultLifecycleObserver = defaultLifecycleObserver;
        this.lifecycleEventObserver = lifecycleEventObserver;
    }

    @Override // androidx.lifecycle.LifecycleEventObserver
    public void onStateChanged(LifecycleOwner lifecycleOwner, Lifecycle.Event event) {
        lifecycleOwner.getClass();
        event.getClass();
        switch (WhenMappings.$EnumSwitchMapping$0[event.ordinal()]) {
            case BuildConfig.VERSION_CODE /* 1 */:
                this.defaultLifecycleObserver.onCreate(lifecycleOwner);
                break;
            case 2:
                this.defaultLifecycleObserver.onStart(lifecycleOwner);
                break;
            case 3:
                this.defaultLifecycleObserver.onResume(lifecycleOwner);
                break;
            case 4:
                this.defaultLifecycleObserver.onPause(lifecycleOwner);
                break;
            case 5:
                this.defaultLifecycleObserver.onStop(lifecycleOwner);
                break;
            case 6:
                this.defaultLifecycleObserver.onDestroy(lifecycleOwner);
                break;
            case 7:
                IntProgression$$ExternalSyntheticBUOutline0.m("ON_ANY must not been send by anybody");
                return;
            default:
                throw new NoWhenBranchMatchedException();
        }
        LifecycleEventObserver lifecycleEventObserver = this.lifecycleEventObserver;
        if (lifecycleEventObserver != null) {
            lifecycleEventObserver.onStateChanged(lifecycleOwner, event);
        }
    }
}
