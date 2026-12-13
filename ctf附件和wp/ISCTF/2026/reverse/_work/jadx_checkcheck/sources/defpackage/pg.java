package defpackage;

import java.util.Locale;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class pg {
    public final boolean a;
    public final boolean b;
    public final boolean c;
    public final boolean d;
    public final boolean e;
    public final int f;
    public final qg g;
    public final Integer h;
    public final String i;
    public final g0 j;
    public final String[] k;
    public final pg[] l;
    public final Locale[] m;

    public pg(boolean z, boolean z2, boolean z3, boolean z4, boolean z5, int i, qg qgVar, Integer num, String str, g0 g0Var, String[] strArr, pg[] pgVarArr, Locale[] localeArr) {
        this.a = z;
        this.b = z2;
        this.c = z3;
        this.d = z4;
        this.e = z5;
        this.f = i;
        this.g = qgVar;
        this.h = num;
        this.i = str;
        this.j = g0Var;
        this.k = strArr;
        this.l = pgVarArr;
        this.m = localeArr;
    }

    /*  JADX ERROR: JadxRuntimeException in pass: ModVisitor
        jadx.core.utils.exceptions.JadxRuntimeException: Can't remove SSA var: r8v1 pg, still in use, count: 2, list:
          (r8v1 pg) from 0x021e: PHI (r8v2 pg) = (r8v1 pg), (r8v4 pg) binds: [B:68:0x0211, B:75:0x04fc] A[DONT_GENERATE, DONT_INLINE]
          (r8v1 pg) from 0x01e8: MOVE (r30v5 pg) = (r8v1 pg) (LINE:489)
        	at jadx.core.utils.InsnRemover.removeSsaVar(InsnRemover.java:162)
        	at jadx.core.utils.InsnRemover.unbindResult(InsnRemover.java:127)
        	at jadx.core.utils.InsnRemover.unbindInsn(InsnRemover.java:91)
        	at jadx.core.utils.InsnRemover.addAndUnbind(InsnRemover.java:57)
        	at jadx.core.dex.visitors.ModVisitor.removeStep(ModVisitor.java:447)
        	at jadx.core.dex.visitors.ModVisitor.visit(ModVisitor.java:96)
        */
    public static defpackage.pg a(org.json.JSONObject r35) {
        /*
            Method dump skipped, instructions count: 1736
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.pg.a(org.json.JSONObject):pg");
    }
}
