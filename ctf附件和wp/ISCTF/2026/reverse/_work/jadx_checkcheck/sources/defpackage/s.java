package defpackage;

import android.database.ContentObserver;
import android.net.Uri;
import android.os.Handler;
import io.flutter.view.b;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class s extends ContentObserver {
    public final int a;
    public final /* synthetic */ b b;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public s(b bVar, int i) {
        super(new Handler());
        this.b = bVar;
        this.a = i;
    }

    public abstract boolean a();

    @Override // android.database.ContentObserver
    public final void onChange(boolean z, Uri uri) {
        b bVar = this.b;
        if (bVar.t) {
            return;
        }
        bVar.m(this.a, a());
    }

    @Override // android.database.ContentObserver
    public final void onChange(boolean z) {
        onChange(z, null);
    }
}
