package io.flutter.plugin.platform;

import android.app.Presentation;
import android.content.Context;
import android.graphics.drawable.ColorDrawable;
import android.os.Bundle;
import android.view.Display;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import defpackage.c0;
import defpackage.hf;
import defpackage.jf;
import defpackage.kf;
import defpackage.lf;
import defpackage.mf;
import defpackage.sc;
import defpackage.si;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
class SingleViewPresentation extends Presentation {
    private static final String TAG = "PlatformViewsController";
    private final c0 accessibilityEventsDelegate;
    private FrameLayout container;
    private final View.OnFocusChangeListener focusChangeListener;
    private final Context outerContext;
    private jf rootView;
    private boolean startFocused;
    private final mf state;
    private int viewId;

    public SingleViewPresentation(Context context, Display display, sc scVar, c0 c0Var, int i, View.OnFocusChangeListener onFocusChangeListener) {
        super(new kf(context, null), display);
        this.startFocused = false;
        this.accessibilityEventsDelegate = c0Var;
        this.viewId = i;
        this.focusChangeListener = onFocusChangeListener;
        this.outerContext = context;
        this.state = new mf();
        getWindow().setFlags(8, 8);
        getWindow().setType(2030);
    }

    public mf detachState() {
        FrameLayout frameLayout = this.container;
        if (frameLayout != null) {
            frameLayout.removeAllViews();
        }
        return this.state;
    }

    public sc getView() {
        this.state.getClass();
        return null;
    }

    @Override // android.app.Dialog
    public void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        getWindow().setBackgroundDrawable(new ColorDrawable(0));
        mf mfVar = this.state;
        if (mfVar.b == null) {
            mfVar.b = new hf(getContext());
        }
        if (this.state.a == null) {
            WindowManager windowManager = (WindowManager) getContext().getSystemService("window");
            mf mfVar2 = this.state;
            mfVar2.a = new si(windowManager, mfVar2.b);
        }
        this.container = new FrameLayout(getContext());
        new lf(getContext(), this.state.a, this.outerContext);
        this.state.getClass();
        throw null;
    }

    public SingleViewPresentation(Context context, Display display, c0 c0Var, mf mfVar, View.OnFocusChangeListener onFocusChangeListener, boolean z) {
        super(new kf(context, null), display);
        this.startFocused = false;
        this.accessibilityEventsDelegate = c0Var;
        this.state = mfVar;
        this.focusChangeListener = onFocusChangeListener;
        this.outerContext = context;
        getWindow().setFlags(8, 8);
        this.startFocused = z;
    }
}
