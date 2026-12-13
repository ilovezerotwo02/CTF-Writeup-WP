package io.flutter.plugin.editing;

import android.graphics.Rect;
import android.os.Build;
import android.util.SparseArray;
import android.view.View;
import android.view.autofill.AutofillManager;
import android.view.autofill.AutofillValue;
import android.view.inputmethod.InputMethodManager;
import defpackage.ad;
import defpackage.b0;
import defpackage.bd;
import defpackage.g0;
import defpackage.gb;
import defpackage.h0;
import defpackage.hb;
import defpackage.n9;
import defpackage.p0;
import defpackage.pg;
import defpackage.q0;
import defpackage.rg;
import defpackage.sg;
import defpackage.ug;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class b implements gb {
    public final View a;
    public final InputMethodManager b;
    public final AutofillManager c;
    public final p0 d;
    public ug e = new ug(1, 0);
    public pg f;
    public SparseArray g;
    public hb h;
    public boolean i;
    public n9 j;
    public final bd k;
    public final ad l;
    public Rect m;
    public final ImeSyncDeferringInsetsCallback n;
    public rg o;
    public boolean p;

    public b(View view, p0 p0Var, b0 b0Var, bd bdVar, ad adVar) {
        this.a = view;
        this.h = new hb(null, view);
        this.b = (InputMethodManager) view.getContext().getSystemService("input_method");
        int i = Build.VERSION.SDK_INT;
        if (i >= 26) {
            this.c = h0.d(view.getContext().getSystemService(h0.j()));
        } else {
            this.c = null;
        }
        if (i >= 30) {
            ImeSyncDeferringInsetsCallback imeSyncDeferringInsetsCallback = new ImeSyncDeferringInsetsCallback(view);
            this.n = imeSyncDeferringInsetsCallback;
            imeSyncDeferringInsetsCallback.install();
            imeSyncDeferringInsetsCallback.setImeVisibilityListener(new sg(this));
        }
        this.d = p0Var;
        p0Var.e = new sg(this);
        ((q0) p0Var.d).g("TextInputClient.requestExistingInputState", null, null);
        this.k = bdVar;
        bdVar.h = this;
        this.l = adVar;
        adVar.getClass();
    }

    /* JADX WARN: Code restructure failed: missing block: B:21:0x0084, code lost:
    
        if (r7 == r0.e) goto L38;
     */
    @Override // defpackage.gb
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void a(boolean r19) {
        /*
            Method dump skipped, instructions count: 396
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: io.flutter.plugin.editing.b.a(boolean):void");
    }

    public final void b() {
        this.k.h = null;
        this.l.getClass();
        this.d.e = null;
        c();
        this.h.e(this);
        ImeSyncDeferringInsetsCallback imeSyncDeferringInsetsCallback = this.n;
        if (imeSyncDeferringInsetsCallback != null) {
            imeSyncDeferringInsetsCallback.remove();
        }
    }

    public final void c() {
        AutofillManager autofillManager;
        pg pgVar;
        g0 g0Var;
        if (Build.VERSION.SDK_INT < 26 || (autofillManager = this.c) == null || (pgVar = this.f) == null || (g0Var = pgVar.j) == null || this.g == null) {
            return;
        }
        autofillManager.notifyViewExited(this.a, ((String) g0Var.a).hashCode());
    }

    public final void d(pg pgVar) {
        g0 g0Var;
        AutofillValue forText;
        if (Build.VERSION.SDK_INT < 26) {
            return;
        }
        if (pgVar == null || (g0Var = pgVar.j) == null) {
            this.g = null;
            return;
        }
        pg[] pgVarArr = pgVar.l;
        SparseArray sparseArray = new SparseArray();
        this.g = sparseArray;
        if (pgVarArr == null) {
            sparseArray.put(((String) g0Var.a).hashCode(), pgVar);
            return;
        }
        for (pg pgVar2 : pgVarArr) {
            g0 g0Var2 = pgVar2.j;
            if (g0Var2 != null) {
                String str = (String) g0Var2.a;
                this.g.put(str.hashCode(), pgVar2);
                AutofillManager autofillManager = this.c;
                int hashCode = str.hashCode();
                forText = AutofillValue.forText(((rg) g0Var2.d).a);
                autofillManager.notifyValueChanged(this.a, hashCode, forText);
            }
        }
    }
}
