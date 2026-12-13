package defpackage;

import android.util.Log;
import java.nio.ByteBuffer;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class b1 implements e1 {
    public final /* synthetic */ int a;
    public final Object b;
    public final /* synthetic */ Object c;

    public /* synthetic */ b1(int i, Object obj, Object obj2) {
        this.a = i;
        this.c = obj;
        this.b = obj2;
    }

    @Override // defpackage.e1
    public final void a(ByteBuffer byteBuffer) {
        int i = this.a;
        Object obj = this.b;
        Object obj2 = this.c;
        switch (i) {
            case 0:
                q0 q0Var = (q0) obj2;
                try {
                    ((c1) obj).o(((tb) q0Var.c).a(byteBuffer));
                    break;
                } catch (RuntimeException e) {
                    Log.e("BasicMessageChannel#".concat((String) q0Var.b), "Failed to handle message reply", e);
                    return;
                }
            default:
                q0 q0Var2 = (q0) obj2;
                vb vbVar = (vb) obj;
                try {
                    if (byteBuffer == null) {
                        vbVar.b();
                    } else {
                        try {
                            vbVar.d(((xb) q0Var2.c).g(byteBuffer));
                        } catch (a7 e2) {
                            vbVar.a(e2.c, e2.getMessage(), e2.d);
                        }
                    }
                    break;
                } catch (RuntimeException e3) {
                    Log.e("MethodChannel#".concat((String) q0Var2.b), "Failed to handle method call result", e3);
                    return;
                }
        }
    }
}
