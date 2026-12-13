package defpackage;

import android.graphics.Rect;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.autofill.AutofillManager;
import android.view.inputmethod.InputMethodManager;
import io.flutter.plugin.editing.b;
import java.util.ArrayList;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class nf implements wb, g7, zh {
    public final /* synthetic */ int c;
    public Object d;

    public nf(z3 z3Var) {
        this.c = 1;
        new q0(z3Var, "flutter/spellcheck", tf.c).k(new nf(0, this));
    }

    @Override // defpackage.wb
    public void s(p0 p0Var, vb vbVar) {
        Object obj;
        Bundle bundle;
        switch (this.c) {
            case 0:
                nf nfVar = (nf) this.d;
                if (((of) nfVar.d) != null) {
                    String str = (String) p0Var.d;
                    Object obj2 = p0Var.e;
                    if (!str.equals("SpellCheck.initiateSpellCheck")) {
                        vbVar.b();
                        break;
                    } else {
                        try {
                            ArrayList arrayList = (ArrayList) obj2;
                            ((of) nfVar.d).a((String) arrayList.get(0), (String) arrayList.get(1), vbVar);
                            break;
                        } catch (IllegalStateException e) {
                            vbVar.a("error", e.getMessage(), null);
                            return;
                        }
                    }
                }
                break;
            default:
                p0 p0Var2 = (p0) this.d;
                sg sgVar = (sg) p0Var2.e;
                if (sgVar != null) {
                    String str2 = (String) p0Var.d;
                    obj = p0Var.e;
                    switch (str2) {
                        case "TextInput.setPlatformViewClient":
                            try {
                                JSONObject jSONObject = (JSONObject) obj;
                                int i = jSONObject.getInt("platformViewId");
                                boolean optBoolean = jSONObject.optBoolean("usesVirtualDisplay", false);
                                b bVar = ((sg) p0Var2.e).a;
                                View view = bVar.a;
                                if (optBoolean) {
                                    view.requestFocus();
                                    bVar.e = new ug(3, i);
                                    bVar.b.restartInput(view);
                                    bVar.i = false;
                                } else {
                                    bVar.e = new ug(4, i);
                                    bVar.j = null;
                                }
                                vbVar.d(null);
                                break;
                            } catch (JSONException e2) {
                                vbVar.a("error", e2.getMessage(), null);
                            }
                        case "TextInput.setEditingState":
                            try {
                                sgVar.c(rg.a((JSONObject) obj));
                                vbVar.d(null);
                                break;
                            } catch (JSONException e3) {
                                vbVar.a("error", e3.getMessage(), null);
                                return;
                            }
                        case "TextInput.setClient":
                            try {
                                JSONArray jSONArray = (JSONArray) obj;
                                ((sg) p0Var2.e).a(jSONArray.getInt(0), pg.a(jSONArray.getJSONObject(1)));
                                vbVar.d(null);
                                break;
                            } catch (NoSuchFieldException | JSONException e4) {
                                vbVar.a("error", e4.getMessage(), null);
                                return;
                            }
                        case "TextInput.hide":
                            b bVar2 = sgVar.a;
                            if (bVar2.e.a == 4) {
                                bVar2.c();
                            } else {
                                View view2 = bVar2.a;
                                bVar2.c();
                                bVar2.b.hideSoftInputFromWindow(view2.getApplicationWindowToken(), 0);
                            }
                            vbVar.d(null);
                            break;
                        case "TextInput.show":
                            b bVar3 = sgVar.a;
                            InputMethodManager inputMethodManager = bVar3.b;
                            View view3 = bVar3.a;
                            pg pgVar = bVar3.f;
                            if (pgVar == null || pgVar.g.a != 11) {
                                view3.requestFocus();
                                inputMethodManager.showSoftInput(view3, 0);
                            } else {
                                bVar3.c();
                                inputMethodManager.hideSoftInputFromWindow(view3.getApplicationWindowToken(), 0);
                            }
                            vbVar.d(null);
                            break;
                        case "TextInput.sendAppPrivateCommand":
                            try {
                                JSONObject jSONObject2 = (JSONObject) obj;
                                String string = jSONObject2.getString("action");
                                String string2 = jSONObject2.getString("data");
                                if (string2 == null || string2.isEmpty()) {
                                    bundle = null;
                                } else {
                                    bundle = new Bundle();
                                    bundle.putString("data", string2);
                                }
                                b bVar4 = ((sg) p0Var2.e).a;
                                bVar4.b.sendAppPrivateCommand(bVar4.a, string, bundle);
                                vbVar.d(null);
                                break;
                            } catch (JSONException e5) {
                                vbVar.a("error", e5.getMessage(), null);
                                return;
                            }
                            break;
                        case "TextInput.setEditableSizeAndTransform":
                            try {
                                JSONObject jSONObject3 = (JSONObject) obj;
                                double d = jSONObject3.getDouble("width");
                                double d2 = jSONObject3.getDouble("height");
                                JSONArray jSONArray2 = jSONObject3.getJSONArray("transform");
                                double[] dArr = new double[16];
                                for (int i2 = 0; i2 < 16; i2++) {
                                    dArr[i2] = jSONArray2.getDouble(i2);
                                }
                                ((sg) p0Var2.e).b(d, d2, dArr);
                                vbVar.d(null);
                                break;
                            } catch (JSONException e6) {
                                vbVar.a("error", e6.getMessage(), null);
                                return;
                            }
                        case "TextInput.finishAutofillContext":
                            boolean booleanValue = ((Boolean) obj).booleanValue();
                            if (Build.VERSION.SDK_INT >= 26) {
                                AutofillManager autofillManager = sgVar.a.c;
                                if (autofillManager != null) {
                                    if (booleanValue) {
                                        autofillManager.commit();
                                    } else {
                                        autofillManager.cancel();
                                    }
                                }
                            } else {
                                sgVar.getClass();
                            }
                            vbVar.d(null);
                            break;
                        case "TextInput.clearClient":
                            b bVar5 = sgVar.a;
                            View view4 = bVar5.a;
                            if (bVar5.e.a != 3) {
                                bVar5.h.e(bVar5);
                                bVar5.c();
                                bVar5.f = null;
                                bVar5.d(null);
                                bVar5.e = new ug(1, 0);
                                bVar5.m = null;
                                int i3 = oh.a;
                                mi a = nh.a(view4);
                                if (a != null && !a.a.m(8)) {
                                    bVar5.b.restartInput(view4);
                                }
                            }
                            vbVar.d(null);
                            break;
                        case "TextInput.requestAutofill":
                            b bVar6 = sgVar.a;
                            View view5 = bVar6.a;
                            if (Build.VERSION.SDK_INT >= 26 && bVar6.c != null && bVar6.g != null) {
                                String str3 = (String) bVar6.f.j.a;
                                int[] iArr = new int[2];
                                view5.getLocationOnScreen(iArr);
                                Rect rect = new Rect(bVar6.m);
                                rect.offset(iArr[0], iArr[1]);
                                bVar6.c.notifyViewEntered(view5, str3.hashCode(), rect);
                            }
                            vbVar.d(null);
                            break;
                        default:
                            vbVar.b();
                            break;
                    }
                }
                break;
        }
    }

    public nf(vh vhVar) {
        this.c = 5;
        int i = vi.b;
        this.d = vhVar;
    }

    public /* synthetic */ nf(int i, Object obj) {
        this.c = i;
        this.d = obj;
    }
}
