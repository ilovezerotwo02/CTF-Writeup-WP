package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class u6 {
    public final String a;
    public final String b;
    public final boolean c;

    public u6(String str, String str2, String str3, boolean z) {
        this.a = str;
        this.b = str3.concat(str2);
        this.c = z;
    }

    public u6(String str, String str2) {
        this(str, str2, "io.flutter.embedding.android.", true);
    }

    public u6(int i, String str, String str2) {
        this(str, str2, "io.flutter.embedding.android.", false);
    }
}
