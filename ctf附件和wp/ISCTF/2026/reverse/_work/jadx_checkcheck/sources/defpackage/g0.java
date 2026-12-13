package defpackage;

import android.content.Context;
import android.text.SpannableString;
import android.text.style.LocaleSpan;
import android.text.style.TtsSpan;
import android.text.style.URLSpan;
import io.flutter.embedding.engine.FlutterJNI;
import java.io.File;
import java.lang.reflect.Array;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class g0 {
    public Object a;
    public Object b;
    public Object c;
    public Object d;

    public g0(v0 v0Var) {
        this.d = v0Var;
    }

    public static boolean d(Set set, Object obj) {
        if (set == obj) {
            return true;
        }
        if (!(obj instanceof Set)) {
            return false;
        }
        Set set2 = (Set) obj;
        try {
            if (set.size() == set2.size()) {
                return set.containsAll(set2);
            }
            return false;
        } catch (ClassCastException | NullPointerException unused) {
            return false;
        }
    }

    public SpannableString a() {
        if (((String) this.a) == null) {
            return null;
        }
        SpannableString spannableString = new SpannableString((String) this.a);
        List<f0> list = (List) this.d;
        if (list != null) {
            for (f0 f0Var : list) {
                int f = d6.f(f0Var.c);
                if (f == 0) {
                    spannableString.setSpan(new TtsSpan.Builder("android.type.verbatim").build(), f0Var.a, f0Var.b, 0);
                } else if (f == 1) {
                    spannableString.setSpan(new LocaleSpan(Locale.forLanguageTag(((d0) f0Var).d)), f0Var.a, f0Var.b, 0);
                }
            }
        }
        String str = (String) this.c;
        if (str != null && !str.isEmpty()) {
            spannableString.setSpan(new URLSpan((String) this.c), 0, ((String) this.a).length(), 0);
        }
        String str2 = (String) this.b;
        if (str2 != null && !str2.isEmpty()) {
            spannableString.setSpan(new LocaleSpan(Locale.forLanguageTag((String) this.b)), 0, ((String) this.a).length(), 0);
        }
        return spannableString;
    }

    public Object b(int i, int i2) {
        return ((v0) this.d).d[(i << 1) + i2];
    }

    public void c(int i) {
        ((v0) this.d).h(i);
    }

    public File e(Context context) {
        ((n0) this.b).getClass();
        return new File(context.getDir("lib", 0), System.mapLibraryName("flutter"));
    }

    public void f(String str, Object... objArr) {
        String format = String.format(Locale.US, str, objArr);
        if (((o) this.d) != null) {
            FlutterJNI.lambda$loadLibrary$0(format);
        }
    }

    public Object[] g(Object[] objArr, int i) {
        int i2 = ((v0) this.d).e;
        if (objArr.length < i2) {
            objArr = (Object[]) Array.newInstance(objArr.getClass().getComponentType(), i2);
        }
        for (int i3 = 0; i3 < i2; i3++) {
            objArr[i3] = b(i3, i);
        }
        if (objArr.length > i2) {
            objArr[i2] = null;
        }
        return objArr;
    }
}
