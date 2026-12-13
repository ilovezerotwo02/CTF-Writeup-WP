package defpackage;

import android.util.Log;
import java.io.Serializable;
import java.lang.reflect.Array;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.Iterator;
import java.util.concurrent.atomic.AtomicReferenceFieldUpdater;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class zi {
    public static final Object[] a = new Object[0];
    public static final b8 b = new b8("CLOSED_EMPTY", 3);
    public static final b8 c = new b8("NULL", 3);
    public static final q2 d = new q2(2);
    public static final q2 e = new q2(0);
    public static final q2 f = new q2(1);
    public static final e2 g = new e2("android.widget.ListView");
    public static final e2 h = new e2("android.widget.RadioGroup");
    public static final e2 i = new e2("android.view.MenuItem");
    public static final n0 j = new n0(12);
    public static long k;
    public static Method l;
    public static Method m;
    public static Method n;

    /* JADX WARN: Multi-variable type inference failed */
    public static long[] e(Serializable serializable) {
        if (!(serializable instanceof int[])) {
            if (serializable instanceof long[]) {
                return (long[]) serializable;
            }
            return null;
        }
        int[] iArr = (int[]) serializable;
        long[] jArr = new long[iArr.length];
        for (int i2 = 0; i2 < iArr.length; i2++) {
            jArr[i2] = iArr[i2];
        }
        return jArr;
    }

    /* JADX WARN: Can't fix incorrect switch cases order, some code will duplicate */
    /* JADX WARN: Failed to restore switch over string. Please report as a decompilation issue
    java.lang.NullPointerException: Cannot invoke "java.util.List.iterator()" because the return value of "jadx.core.dex.visitors.regions.SwitchOverStringVisitor$SwitchData.getNewCases()" is null
    	at jadx.core.dex.visitors.regions.SwitchOverStringVisitor.restoreSwitchOverString(SwitchOverStringVisitor.java:109)
    	at jadx.core.dex.visitors.regions.SwitchOverStringVisitor.visitRegion(SwitchOverStringVisitor.java:66)
    	at jadx.core.dex.visitors.regions.DepthRegionTraversal.traverseIterativeStepInternal(DepthRegionTraversal.java:77)
    	at jadx.core.dex.visitors.regions.DepthRegionTraversal.traverseIterativeStepInternal(DepthRegionTraversal.java:82)
     */
    public static final Class f(f2 f2Var) {
        f2Var.getClass();
        Class a2 = f2Var.a();
        if (a2.isPrimitive()) {
            String name = a2.getName();
            switch (name.hashCode()) {
                case -1325958191:
                    if (name.equals("double")) {
                        return Double.class;
                    }
                    break;
                case 104431:
                    if (name.equals("int")) {
                        return Integer.class;
                    }
                    break;
                case 3039496:
                    if (name.equals("byte")) {
                        return Byte.class;
                    }
                    break;
                case 3052374:
                    if (name.equals("char")) {
                        return Character.class;
                    }
                    break;
                case 3327612:
                    if (name.equals("long")) {
                        return Long.class;
                    }
                    break;
                case 3625364:
                    if (name.equals("void")) {
                        return Void.class;
                    }
                    break;
                case 64711720:
                    if (name.equals("boolean")) {
                        return Boolean.class;
                    }
                    break;
                case 97526364:
                    if (name.equals("float")) {
                        return Float.class;
                    }
                    break;
                case 109413500:
                    if (name.equals("short")) {
                        return Short.class;
                    }
                    break;
            }
        }
        return a2;
    }

    public static final s1 g(h3 h3Var) {
        s1 s1Var;
        s1 s1Var2;
        if (!(h3Var instanceof s4)) {
            return new s1(h3Var, 1);
        }
        s4 s4Var = (s4) h3Var;
        b8 b8Var = dh.c;
        AtomicReferenceFieldUpdater atomicReferenceFieldUpdater = s4.j;
        loop0: while (true) {
            Object obj = atomicReferenceFieldUpdater.get(s4Var);
            s1Var = null;
            if (obj == null) {
                atomicReferenceFieldUpdater.set(s4Var, b8Var);
                s1Var2 = null;
                break;
            }
            if (obj instanceof s1) {
                while (!atomicReferenceFieldUpdater.compareAndSet(s4Var, obj, b8Var)) {
                    if (atomicReferenceFieldUpdater.get(s4Var) != obj) {
                        break;
                    }
                }
                s1Var2 = (s1) obj;
                break loop0;
            }
            if (obj != b8Var && !(obj instanceof Throwable)) {
                o.i("Inconsistent state ", obj);
                return null;
            }
        }
        if (s1Var2 != null) {
            AtomicReferenceFieldUpdater atomicReferenceFieldUpdater2 = s1.i;
            Object obj2 = atomicReferenceFieldUpdater2.get(s1Var2);
            if (!(obj2 instanceof r2) || ((r2) obj2).c == null) {
                s1.h.set(s1Var2, 536870911);
                atomicReferenceFieldUpdater2.set(s1Var2, k0.a);
                s1Var = s1Var2;
            } else {
                s1Var2.n();
            }
            if (s1Var != null) {
                return s1Var;
            }
        }
        return new s1(h3Var, 2);
    }

    public static final void h(m3 m3Var, Throwable th) {
        try {
            m0 m0Var = (m0) m3Var.a(n0.f);
            if (m0Var != null) {
                m0Var.b(th);
            } else {
                dh.g(m3Var, th);
            }
        } catch (Throwable th2) {
            if (th != th2) {
                RuntimeException runtimeException = new RuntimeException("Exception while trying to handle coroutine exception", th2);
                dh.a(runtimeException, th);
                th = runtimeException;
            }
            dh.g(m3Var, th);
        }
    }

    public static void i(String str, Exception exc) {
        if (exc instanceof InvocationTargetException) {
            Throwable cause = exc.getCause();
            if (!(cause instanceof RuntimeException)) {
                throw new RuntimeException(cause);
            }
            throw ((RuntimeException) cause);
        }
        Log.v("Trace", "Unable to call " + str + " via reflection", exc);
    }

    public static m3 j(m3 m3Var, m3 m3Var2) {
        m3Var2.getClass();
        return m3Var2 == b5.c ? m3Var : (m3) m3Var2.i(m3Var, new o2(1));
    }

    public static final Object k(Object obj, Object obj2) {
        if (obj == null) {
            return obj2;
        }
        if (obj instanceof ArrayList) {
            ((ArrayList) obj).add(obj2);
            return obj;
        }
        ArrayList arrayList = new ArrayList(4);
        arrayList.add(obj);
        arrayList.add(obj2);
        return arrayList;
    }

    public static boolean q(byte[] bArr, byte[] bArr2) {
        if (bArr2 != null && bArr.length >= bArr2.length) {
            for (int i2 = 0; i2 < bArr2.length; i2++) {
                if (bArr[i2] == bArr2[i2]) {
                }
            }
            return true;
        }
        return false;
    }

    public static final void r(Object obj) {
        if (obj instanceof ge) {
            throw ((ge) obj).c;
        }
    }

    public static final Object[] s(Collection collection) {
        int size = collection.size();
        if (size != 0) {
            Iterator it = collection.iterator();
            if (it.hasNext()) {
                Object[] objArr = new Object[size];
                int i2 = 0;
                while (true) {
                    int i3 = i2 + 1;
                    objArr[i2] = it.next();
                    if (i3 >= objArr.length) {
                        if (!it.hasNext()) {
                            return objArr;
                        }
                        int i4 = ((i3 * 3) + 1) >>> 1;
                        if (i4 <= i3) {
                            i4 = 2147483645;
                            if (i3 >= 2147483645) {
                                throw new OutOfMemoryError();
                            }
                        }
                        objArr = Arrays.copyOf(objArr, i4);
                    } else if (!it.hasNext()) {
                        return Arrays.copyOf(objArr, i3);
                    }
                    i2 = i3;
                }
            }
        }
        return a;
    }

    public static final Object[] t(Collection collection, Object[] objArr) {
        Object[] objArr2;
        int size = collection.size();
        int i2 = 0;
        if (size != 0) {
            Iterator it = collection.iterator();
            if (it.hasNext()) {
                if (size <= objArr.length) {
                    objArr2 = objArr;
                } else {
                    Object newInstance = Array.newInstance(objArr.getClass().getComponentType(), size);
                    newInstance.getClass();
                    objArr2 = (Object[]) newInstance;
                }
                while (true) {
                    int i3 = i2 + 1;
                    objArr2[i2] = it.next();
                    if (i3 >= objArr2.length) {
                        if (!it.hasNext()) {
                            return objArr2;
                        }
                        int i4 = ((i3 * 3) + 1) >>> 1;
                        if (i4 <= i3) {
                            i4 = 2147483645;
                            if (i3 >= 2147483645) {
                                throw new OutOfMemoryError();
                            }
                        }
                        objArr2 = Arrays.copyOf(objArr2, i4);
                    } else if (!it.hasNext()) {
                        if (objArr2 != objArr) {
                            return Arrays.copyOf(objArr2, i3);
                        }
                        objArr[i3] = null;
                        return objArr;
                    }
                    i2 = i3;
                }
            } else if (objArr.length > 0) {
                objArr[0] = null;
            }
        } else if (objArr.length > 0) {
            objArr[0] = null;
            return objArr;
        }
        return objArr;
    }

    public static String u(String str) {
        return str.length() <= 127 ? str : str.substring(0, 127);
    }

    public abstract boolean a(k kVar, g gVar);

    public abstract boolean b(k kVar, Object obj, Object obj2);

    public abstract boolean c(k kVar, j jVar, j jVar2);

    public abstract Object d();

    public abstract void l(j jVar, j jVar2);

    public abstract void m(j jVar, Thread thread);

    public abstract zi n(String str, n8 n8Var);

    public abstract void p(boolean z);

    public void o(boolean z) {
    }
}
