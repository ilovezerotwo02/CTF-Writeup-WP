package androidx.versionedparcelable;

import android.os.Parcel;
import android.os.Parcelable;
import defpackage.hc;
import defpackage.lh;
import defpackage.mh;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class ParcelImpl implements Parcelable {
    public static final Parcelable.Creator<ParcelImpl> CREATOR = new hc();
    public final mh c;

    public ParcelImpl(Parcel parcel) {
        this.c = new lh(parcel).g();
    }

    @Override // android.os.Parcelable
    public final int describeContents() {
        return 0;
    }

    @Override // android.os.Parcelable
    public final void writeToParcel(Parcel parcel, int i) {
        new lh(parcel).i(this.c);
    }
}
