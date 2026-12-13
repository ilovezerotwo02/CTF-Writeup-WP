package defpackage;

import android.util.Log;
import com.blueshark.blueshark_checkcheck.MainActivity;
import org.json.JSONException;
import org.json.JSONObject;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final /* synthetic */ class da implements c1, wb {
    public final /* synthetic */ Object c;

    public /* synthetic */ da(Object obj) {
        this.c = obj;
    }

    @Override // defpackage.c1
    public void o(Object obj) {
        da daVar = (da) this.c;
        boolean z = false;
        if (obj != null) {
            try {
                z = ((JSONObject) obj).getBoolean("handled");
            } catch (JSONException e) {
                Log.e("KeyEventChannel", "Unable to unpack JSON message: " + e);
            }
        }
        ((ka) daVar.c).a(z);
    }

    @Override // defpackage.wb
    public void s(p0 p0Var, vb vbVar) {
        MainActivity.l((MainActivity) this.c, p0Var, vbVar);
    }
}
