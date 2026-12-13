package defpackage;

import android.content.Context;
import java.util.ArrayList;
import java.util.List;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class y6 {
    public final ArrayList a = new ArrayList();

    public y6(k6 k6Var, String[] strArr) {
        k7 k7Var = (k7) p0.z().d;
        if (k7Var.b) {
            return;
        }
        k7Var.d(k6Var.getApplicationContext());
        k7Var.a(k6Var.getApplicationContext(), strArr);
    }

    public final q6 a(x6 x6Var) {
        q6 q6Var;
        Context context = x6Var.a;
        y3 y3Var = x6Var.b;
        String str = x6Var.c;
        List<String> list = x6Var.d;
        bd bdVar = new bd();
        boolean z = x6Var.e;
        boolean z2 = x6Var.f;
        if (y3Var == null) {
            k7 k7Var = (k7) p0.z().d;
            if (!k7Var.b) {
                throw new AssertionError("DartEntrypoints can only be created once a FlutterEngine is created.");
            }
            y3Var = new y3((String) k7Var.e.b, "main");
        }
        y3 y3Var2 = y3Var;
        ArrayList arrayList = this.a;
        if (arrayList.size() == 0) {
            q6Var = new q6(context, null, bdVar, z, z2);
            if (str != null) {
                q6Var.i.a.g("setInitialRoute", str, null);
            }
            q6Var.c.a(y3Var2, list);
        } else {
            q6 q6Var2 = (q6) arrayList.get(0);
            if (!q6Var2.a.isAttached()) {
                o.b("Spawn can only be called on a fully constructed FlutterEngine");
                return null;
            }
            q6Var = new q6(context, q6Var2.a.spawn(y3Var2.c, y3Var2.b, str, list, q6.y), bdVar, z, z2);
        }
        arrayList.add(q6Var);
        q6Var.v.add(new w6(this, q6Var));
        return q6Var;
    }
}
