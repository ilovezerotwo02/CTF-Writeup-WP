package defpackage;

import android.text.Selection;
import android.text.SpannableStringBuilder;
import android.util.Log;
import android.view.View;
import android.view.inputmethod.BaseInputConnection;
import java.util.ArrayList;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class hb extends SpannableStringBuilder {
    public int c = 0;
    public int d = 0;
    public final ArrayList e = new ArrayList();
    public final ArrayList f = new ArrayList();
    public final ArrayList g = new ArrayList();
    public String h;
    public String i;
    public int j;
    public int k;
    public int l;
    public int m;
    public final fb n;

    public hb(rg rgVar, View view) {
        this.n = new fb(view, this);
        if (rgVar != null) {
            f(rgVar);
        }
    }

    public final void a(gb gbVar) {
        if (this.d > 0) {
            Log.e("ListenableEditingState", "adding a listener " + gbVar.toString() + " in a listener callback");
        }
        if (this.c <= 0) {
            this.e.add(gbVar);
        } else {
            Log.w("ListenableEditingState", "a listener was added to EditingState while a batch edit was in progress");
            this.f.add(gbVar);
        }
    }

    public final void b() {
        this.c++;
        if (this.d > 0) {
            Log.e("ListenableEditingState", "editing state should not be changed in a listener callback");
        }
        if (this.c != 1 || this.e.isEmpty()) {
            return;
        }
        this.i = toString();
        this.j = Selection.getSelectionStart(this);
        this.k = Selection.getSelectionEnd(this);
        this.l = BaseInputConnection.getComposingSpanStart(this);
        this.m = BaseInputConnection.getComposingSpanEnd(this);
    }

    public final void c() {
        int i = this.c;
        if (i == 0) {
            Log.e("ListenableEditingState", "endBatchEdit called without a matching beginBatchEdit");
            return;
        }
        ArrayList arrayList = this.e;
        ArrayList arrayList2 = this.f;
        if (i == 1) {
            int size = arrayList2.size();
            int i2 = 0;
            while (i2 < size) {
                Object obj = arrayList2.get(i2);
                i2++;
                this.d++;
                ((gb) obj).a(true);
                this.d--;
            }
            if (!arrayList.isEmpty()) {
                arrayList.size();
                d(!toString().equals(this.i), (this.j == Selection.getSelectionStart(this) && this.k == Selection.getSelectionEnd(this)) ? false : true, (this.l == BaseInputConnection.getComposingSpanStart(this) && this.m == BaseInputConnection.getComposingSpanEnd(this)) ? false : true);
            }
        }
        arrayList.addAll(arrayList2);
        arrayList2.clear();
        this.c--;
    }

    public final void d(boolean z, boolean z2, boolean z3) {
        if (z || z2 || z3) {
            ArrayList arrayList = this.e;
            int size = arrayList.size();
            int i = 0;
            while (i < size) {
                Object obj = arrayList.get(i);
                i++;
                this.d++;
                ((gb) obj).a(z);
                this.d--;
            }
        }
    }

    public final void e(gb gbVar) {
        if (this.d > 0) {
            Log.e("ListenableEditingState", "removing a listener " + gbVar.toString() + " in a listener callback");
        }
        this.e.remove(gbVar);
        if (this.c > 0) {
            this.f.remove(gbVar);
        }
    }

    public final void f(rg rgVar) {
        b();
        replace(0, length(), (CharSequence) rgVar.a);
        int i = rgVar.b;
        if (i >= 0) {
            Selection.setSelection(this, i, rgVar.c);
        } else {
            Selection.removeSelection(this);
        }
        int i2 = rgVar.d;
        int i3 = rgVar.e;
        if (i2 < 0 || i2 >= i3) {
            BaseInputConnection.removeComposingSpans(this);
        } else {
            this.n.setComposingRegion(i2, i3);
        }
        this.g.clear();
        c();
    }

    @Override // android.text.SpannableStringBuilder, android.text.Editable
    public final SpannableStringBuilder replace(int i, int i2, CharSequence charSequence, int i3, int i4) {
        if (this.d > 0) {
            Log.e("ListenableEditingState", "editing state should not be changed in a listener callback");
        }
        String hbVar = toString();
        int i5 = i2 - i;
        boolean z = i5 != i4 - i3;
        for (int i6 = 0; i6 < i5 && !z; i6++) {
            z |= charAt(i + i6) != charSequence.charAt(i3 + i6);
        }
        if (z) {
            this.h = null;
        }
        int selectionStart = Selection.getSelectionStart(this);
        int selectionEnd = Selection.getSelectionEnd(this);
        int composingSpanStart = BaseInputConnection.getComposingSpanStart(this);
        int composingSpanEnd = BaseInputConnection.getComposingSpanEnd(this);
        SpannableStringBuilder replace = super.replace(i, i2, charSequence, i3, i4);
        int selectionStart2 = Selection.getSelectionStart(this);
        int selectionEnd2 = Selection.getSelectionEnd(this);
        int composingSpanStart2 = BaseInputConnection.getComposingSpanStart(this);
        int composingSpanEnd2 = BaseInputConnection.getComposingSpanEnd(this);
        og ogVar = new og();
        ogVar.e = selectionStart2;
        ogVar.f = selectionEnd2;
        ogVar.g = composingSpanStart2;
        ogVar.h = composingSpanEnd2;
        String charSequence2 = charSequence.toString();
        ogVar.a = hbVar;
        ogVar.b = charSequence2;
        ogVar.c = i;
        ogVar.d = i2;
        this.g.add(ogVar);
        if (this.c > 0) {
            return replace;
        }
        d(z, (Selection.getSelectionStart(this) == selectionStart && Selection.getSelectionEnd(this) == selectionEnd) ? false : true, (BaseInputConnection.getComposingSpanStart(this) == composingSpanStart && BaseInputConnection.getComposingSpanEnd(this) == composingSpanEnd) ? false : true);
        return replace;
    }

    @Override // android.text.SpannableStringBuilder, android.text.Spannable
    public final void setSpan(Object obj, int i, int i2, int i3) {
        super.setSpan(obj, i, i2, i3);
        String hbVar = toString();
        int selectionStart = Selection.getSelectionStart(this);
        int selectionEnd = Selection.getSelectionEnd(this);
        int composingSpanStart = BaseInputConnection.getComposingSpanStart(this);
        int composingSpanEnd = BaseInputConnection.getComposingSpanEnd(this);
        og ogVar = new og();
        ogVar.e = selectionStart;
        ogVar.f = selectionEnd;
        ogVar.g = composingSpanStart;
        ogVar.h = composingSpanEnd;
        ogVar.a = hbVar;
        ogVar.b = "";
        ogVar.c = -1;
        ogVar.d = -1;
        this.g.add(ogVar);
    }

    @Override // android.text.SpannableStringBuilder, java.lang.CharSequence
    public final String toString() {
        String str = this.h;
        if (str != null) {
            return str;
        }
        String spannableStringBuilder = super.toString();
        this.h = spannableStringBuilder;
        return spannableStringBuilder;
    }
}
