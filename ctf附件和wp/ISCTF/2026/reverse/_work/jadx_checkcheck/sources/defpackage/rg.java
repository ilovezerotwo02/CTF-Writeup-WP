package defpackage;

import org.json.JSONObject;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class rg {
    public final String a;
    public final int b;
    public final int c;
    public final int d;
    public final int e;

    public rg(String str, int i, int i2, int i3, int i4) {
        if (!(i == -1 && i2 == -1) && (i < 0 || i2 < 0)) {
            o.f("invalid selection: (", i, ", ", i2, ")");
            throw null;
        }
        if (!(i3 == -1 && i4 == -1) && (i3 < 0 || i3 > i4)) {
            o.f("invalid composing range: (", i3, ", ", i4, ")");
            throw null;
        }
        if (i4 > str.length()) {
            o.c("invalid composing start: ", i3);
            throw null;
        }
        if (i > str.length()) {
            o.c("invalid selection start: ", i);
            throw null;
        }
        if (i2 > str.length()) {
            o.c("invalid selection end: ", i2);
            throw null;
        }
        this.a = str;
        this.b = i;
        this.c = i2;
        this.d = i3;
        this.e = i4;
    }

    public static rg a(JSONObject jSONObject) {
        return new rg(jSONObject.getString("text"), jSONObject.getInt("selectionBase"), jSONObject.getInt("selectionExtent"), jSONObject.getInt("composingBase"), jSONObject.getInt("composingExtent"));
    }
}
