package defpackage;

import android.app.Activity;
import android.content.Context;
import android.os.Build;
import android.os.Bundle;
import android.os.Trace;
import android.text.Selection;
import android.util.Log;
import android.view.KeyEvent;
import android.view.inputmethod.EditorInfo;
import com.blueshark.blueshark_checkcheck.R;
import io.flutter.embedding.engine.FlutterJNI;
import io.flutter.plugin.editing.b;
import java.io.Serializable;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.WeakHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.locks.ReentrantLock;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class q0 {
    public static volatile q0 d;
    public static final Object e = new Object();
    public final Object a;
    public Object b;
    public Object c;

    public q0(na naVar) {
        this.b = new HashSet();
        this.c = naVar;
        y7 y7Var = (y7) naVar;
        this.a = new ma[]{new ha(y7Var.getBinaryMessenger()), new p0(new ia(y7Var.getBinaryMessenger()))};
        new b0(y7Var.getBinaryMessenger()).d = this;
    }

    public static q0 e(Context context) {
        if (d == null) {
            synchronized (e) {
                try {
                    if (d == null) {
                        d = new q0(context);
                    }
                } finally {
                }
            }
        }
        return d;
    }

    public void a(Bundle bundle) {
        HashSet hashSet = (HashSet) this.b;
        String string = ((Context) this.c).getString(R.string.androidx_startup);
        if (bundle != null) {
            try {
                HashSet hashSet2 = new HashSet();
                for (String str : bundle.keySet()) {
                    if (string.equals(bundle.getString(str, null))) {
                        Class<?> cls = Class.forName(str);
                        if (m9.class.isAssignableFrom(cls)) {
                            hashSet.add(cls);
                        }
                    }
                }
                Iterator it = hashSet.iterator();
                while (it.hasNext()) {
                    d((Class) it.next(), hashSet2);
                }
            } catch (ClassNotFoundException e2) {
                throw new v2(e2);
            }
        }
    }

    public void b(int i, t tVar) {
        ((FlutterJNI) this.b).dispatchSemanticsAction(i, tVar);
    }

    public void c(int i, t tVar, Serializable serializable) {
        ((FlutterJNI) this.b).dispatchSemanticsAction(i, tVar, serializable);
    }

    public void d(Class cls, HashSet hashSet) {
        boolean z;
        HashMap hashMap = (HashMap) this.a;
        if (Build.VERSION.SDK_INT >= 29) {
            z = bh.c();
        } else {
            try {
                if (zi.l == null) {
                    zi.k = Trace.class.getField("TRACE_TAG_APP").getLong(null);
                    zi.l = Trace.class.getMethod("isTagEnabled", Long.TYPE);
                }
                z = ((Boolean) zi.l.invoke(null, Long.valueOf(zi.k))).booleanValue();
            } catch (Exception e2) {
                zi.i("isTagEnabled", e2);
                z = false;
            }
        }
        if (z) {
            try {
                Trace.beginSection(zi.u(cls.getSimpleName()));
            } finally {
                Trace.endSection();
            }
        }
        if (hashSet.contains(cls)) {
            throw new IllegalStateException("Cannot initialize " + cls.getName() + ". Cycle detected.");
        }
        if (hashMap.containsKey(cls)) {
            hashMap.get(cls);
        } else {
            hashSet.add(cls);
            try {
                m9 m9Var = (m9) cls.getDeclaredConstructor(null).newInstance(null);
                List<Class> a = m9Var.a();
                if (!a.isEmpty()) {
                    for (Class cls2 : a) {
                        if (!hashMap.containsKey(cls2)) {
                            d(cls2, hashSet);
                        }
                    }
                }
                Object b = m9Var.b((Context) this.c);
                hashSet.remove(cls);
                hashMap.put(cls, b);
            } catch (Throwable th) {
                throw new v2(th);
            }
        }
    }

    public boolean f(KeyEvent keyEvent) {
        ma[] maVarArr = (ma[]) this.a;
        if (((HashSet) this.b).remove(keyEvent)) {
            return false;
        }
        if (maVarArr.length <= 0) {
            h(keyEvent);
            return true;
        }
        la laVar = new la(this, keyEvent);
        for (ma maVar : maVarArr) {
            maVar.b(keyEvent, new ka(laVar));
        }
        return true;
    }

    public void g(String str, Object obj, vb vbVar) {
        ((f1) this.a).b((String) this.b, ((xb) this.c).d(new p0(str, obj)), vbVar == null ? null : new b1(1, this, vbVar));
    }

    public void h(KeyEvent keyEvent) {
        n9 n9Var;
        HashSet hashSet = (HashSet) this.b;
        na naVar = (na) this.c;
        if (naVar != null) {
            y7 y7Var = (y7) naVar;
            b bVar = y7Var.l;
            boolean z = false;
            if (bVar.b.isAcceptingText() && (n9Var = bVar.j) != null) {
                hb hbVar = n9Var.d;
                if (keyEvent.getAction() == 0) {
                    if (keyEvent.getKeyCode() == 21) {
                        z = n9Var.d(true, keyEvent.isShiftPressed());
                    } else if (keyEvent.getKeyCode() == 22) {
                        z = n9Var.d(false, keyEvent.isShiftPressed());
                    } else if (keyEvent.getKeyCode() == 19) {
                        z = n9Var.e(true, keyEvent.isShiftPressed());
                    } else if (keyEvent.getKeyCode() == 20) {
                        z = n9Var.e(false, keyEvent.isShiftPressed());
                    } else {
                        if (keyEvent.getKeyCode() == 66 || keyEvent.getKeyCode() == 160) {
                            EditorInfo editorInfo = n9Var.e;
                            if ((editorInfo.inputType & 131072) == 0) {
                                n9Var.performEditorAction(editorInfo.imeOptions & 255);
                                z = true;
                            }
                        }
                        int selectionStart = Selection.getSelectionStart(hbVar);
                        int selectionEnd = Selection.getSelectionEnd(hbVar);
                        int unicodeChar = keyEvent.getUnicodeChar();
                        if (selectionStart >= 0 && selectionEnd >= 0 && unicodeChar != 0) {
                            int min = Math.min(selectionStart, selectionEnd);
                            int max = Math.max(selectionStart, selectionEnd);
                            n9Var.beginBatchEdit();
                            if (min != max) {
                                hbVar.delete(min, max);
                            }
                            hbVar.insert(min, (CharSequence) String.valueOf((char) unicodeChar));
                            int i = min + 1;
                            n9Var.setSelection(i, i);
                            n9Var.endBatchEdit();
                            z = true;
                        }
                    }
                }
            }
            if (z) {
                return;
            }
            hashSet.add(keyEvent);
            y7Var.getRootView().dispatchKeyEvent(keyEvent);
            if (hashSet.remove(keyEvent)) {
                Log.w("KeyboardManager", "A redispatched key event was consumed before reaching KeyboardManager");
            }
        }
    }

    public void i(Activity activity, ri riVar) {
        WeakHashMap weakHashMap = (WeakHashMap) this.c;
        activity.getClass();
        riVar.getClass();
        ReentrantLock reentrantLock = (ReentrantLock) this.b;
        reentrantLock.lock();
        try {
            if (riVar.equals((ri) weakHashMap.get(activity))) {
                return;
            }
            reentrantLock.unlock();
            Iterator it = ((gf) ((b0) this.a).d).b.iterator();
            while (it.hasNext()) {
                ff ffVar = (ff) it.next();
                if (ffVar.a.equals(activity)) {
                    ffVar.c = riVar;
                    ffVar.b.accept(riVar);
                }
            }
        } finally {
            reentrantLock.unlock();
        }
    }

    public void j(Serializable serializable, c1 c1Var) {
        ((f1) this.a).b((String) this.b, ((tb) this.c).b(serializable), c1Var == null ? null : new b1(0, this, c1Var));
    }

    public void k(wb wbVar) {
        ((f1) this.a).h((String) this.b, new p0(9, this, wbVar));
    }

    public q0(String str, String str2, String str3) {
        this.a = str == null ? "libapp.so" : str;
        this.b = str2 == null ? "flutter_assets" : str2;
        this.c = str3;
    }

    public q0(Context context) {
        this.c = context.getApplicationContext();
        this.b = new HashSet();
        this.a = new HashMap();
    }

    public q0(z3 z3Var, FlutterJNI flutterJNI) {
        b0 b0Var = new b0(0, this);
        q0 q0Var = new q0(z3Var, "flutter/accessibility", sf.c);
        this.a = q0Var;
        z3Var.h("flutter/accessibility", new p0(2, q0Var, b0Var));
        this.b = flutterJNI;
    }

    public /* synthetic */ q0(Object obj, Object obj2, Object obj3) {
        this.a = obj;
        this.b = obj2;
        this.c = obj3;
    }

    public q0() {
        this.a = new ConcurrentLinkedQueue();
    }

    public q0(b0 b0Var) {
        this.a = b0Var;
        this.b = new ReentrantLock();
        this.c = new WeakHashMap();
    }
}
