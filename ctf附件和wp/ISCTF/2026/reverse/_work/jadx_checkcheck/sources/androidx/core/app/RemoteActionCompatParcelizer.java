package androidx.core.app;

import android.app.PendingIntent;
import android.os.Parcel;
import android.text.TextUtils;
import androidx.core.graphics.drawable.IconCompat;
import defpackage.kh;
import defpackage.lh;
import defpackage.mh;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class RemoteActionCompatParcelizer {
    public static RemoteActionCompat read(kh khVar) {
        RemoteActionCompat remoteActionCompat = new RemoteActionCompat();
        mh mhVar = remoteActionCompat.a;
        boolean z = true;
        if (khVar.e(1)) {
            mhVar = khVar.g();
        }
        remoteActionCompat.a = (IconCompat) mhVar;
        CharSequence charSequence = remoteActionCompat.b;
        if (khVar.e(2)) {
            charSequence = (CharSequence) TextUtils.CHAR_SEQUENCE_CREATOR.createFromParcel(((lh) khVar).e);
        }
        remoteActionCompat.b = charSequence;
        CharSequence charSequence2 = remoteActionCompat.c;
        if (khVar.e(3)) {
            charSequence2 = (CharSequence) TextUtils.CHAR_SEQUENCE_CREATOR.createFromParcel(((lh) khVar).e);
        }
        remoteActionCompat.c = charSequence2;
        remoteActionCompat.d = (PendingIntent) khVar.f(remoteActionCompat.d, 4);
        boolean z2 = remoteActionCompat.e;
        if (khVar.e(5)) {
            z2 = ((lh) khVar).e.readInt() != 0;
        }
        remoteActionCompat.e = z2;
        boolean z3 = remoteActionCompat.f;
        if (!khVar.e(6)) {
            z = z3;
        } else if (((lh) khVar).e.readInt() == 0) {
            z = false;
        }
        remoteActionCompat.f = z;
        return remoteActionCompat;
    }

    public static void write(RemoteActionCompat remoteActionCompat, kh khVar) {
        khVar.getClass();
        IconCompat iconCompat = remoteActionCompat.a;
        khVar.h(1);
        khVar.i(iconCompat);
        CharSequence charSequence = remoteActionCompat.b;
        khVar.h(2);
        Parcel parcel = ((lh) khVar).e;
        TextUtils.writeToParcel(charSequence, parcel, 0);
        CharSequence charSequence2 = remoteActionCompat.c;
        khVar.h(3);
        TextUtils.writeToParcel(charSequence2, parcel, 0);
        PendingIntent pendingIntent = remoteActionCompat.d;
        khVar.h(4);
        parcel.writeParcelable(pendingIntent, 0);
        boolean z = remoteActionCompat.e;
        khVar.h(5);
        parcel.writeInt(z ? 1 : 0);
        boolean z2 = remoteActionCompat.f;
        khVar.h(6);
        parcel.writeInt(z2 ? 1 : 0);
    }
}
