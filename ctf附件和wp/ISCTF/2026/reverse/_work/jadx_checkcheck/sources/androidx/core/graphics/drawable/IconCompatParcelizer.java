package androidx.core.graphics.drawable;

import android.content.res.ColorStateList;
import android.graphics.PorterDuff;
import android.os.Parcel;
import android.os.Parcelable;
import defpackage.kh;
import defpackage.lh;
import java.nio.charset.Charset;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class IconCompatParcelizer {
    /* JADX WARN: Can't fix incorrect switch cases order, some code will duplicate */
    public static IconCompat read(kh khVar) {
        IconCompat iconCompat = new IconCompat();
        iconCompat.a = -1;
        byte[] bArr = null;
        iconCompat.c = null;
        iconCompat.d = null;
        iconCompat.e = 0;
        iconCompat.f = 0;
        iconCompat.g = null;
        iconCompat.h = IconCompat.k;
        iconCompat.i = null;
        iconCompat.a = !khVar.e(1) ? -1 : ((lh) khVar).e.readInt();
        byte[] bArr2 = iconCompat.c;
        if (khVar.e(2)) {
            Parcel parcel = ((lh) khVar).e;
            int readInt = parcel.readInt();
            if (readInt >= 0) {
                bArr = new byte[readInt];
                parcel.readByteArray(bArr);
            }
        } else {
            bArr = bArr2;
        }
        iconCompat.c = bArr;
        iconCompat.d = khVar.f(iconCompat.d, 3);
        int i = iconCompat.e;
        if (khVar.e(4)) {
            i = ((lh) khVar).e.readInt();
        }
        iconCompat.e = i;
        int i2 = iconCompat.f;
        if (khVar.e(5)) {
            i2 = ((lh) khVar).e.readInt();
        }
        iconCompat.f = i2;
        iconCompat.g = (ColorStateList) khVar.f(iconCompat.g, 6);
        String str = iconCompat.i;
        if (khVar.e(7)) {
            str = ((lh) khVar).e.readString();
        }
        iconCompat.i = str;
        String str2 = iconCompat.j;
        if (khVar.e(8)) {
            str2 = ((lh) khVar).e.readString();
        }
        iconCompat.j = str2;
        iconCompat.h = PorterDuff.Mode.valueOf(iconCompat.i);
        switch (iconCompat.a) {
            case -1:
                Parcelable parcelable = iconCompat.d;
                if (parcelable == null) {
                    throw new IllegalArgumentException("Invalid icon");
                }
                iconCompat.b = parcelable;
                return iconCompat;
            case 0:
            default:
                return iconCompat;
            case 1:
            case 5:
                Parcelable parcelable2 = iconCompat.d;
                if (parcelable2 != null) {
                    iconCompat.b = parcelable2;
                    return iconCompat;
                }
                byte[] bArr3 = iconCompat.c;
                iconCompat.b = bArr3;
                iconCompat.a = 3;
                iconCompat.e = 0;
                iconCompat.f = bArr3.length;
                return iconCompat;
            case 2:
            case 4:
            case 6:
                String str3 = new String(iconCompat.c, Charset.forName("UTF-16"));
                iconCompat.b = str3;
                if (iconCompat.a == 2 && iconCompat.j == null) {
                    iconCompat.j = str3.split(":", -1)[0];
                }
                return iconCompat;
            case 3:
                iconCompat.b = iconCompat.c;
                return iconCompat;
        }
    }

    public static void write(IconCompat iconCompat, kh khVar) {
        khVar.getClass();
        iconCompat.i = iconCompat.h.name();
        switch (iconCompat.a) {
            case -1:
                iconCompat.d = (Parcelable) iconCompat.b;
                break;
            case 1:
            case 5:
                iconCompat.d = (Parcelable) iconCompat.b;
                break;
            case 2:
                iconCompat.c = ((String) iconCompat.b).getBytes(Charset.forName("UTF-16"));
                break;
            case 3:
                iconCompat.c = (byte[]) iconCompat.b;
                break;
            case 4:
            case 6:
                iconCompat.c = iconCompat.b.toString().getBytes(Charset.forName("UTF-16"));
                break;
        }
        int i = iconCompat.a;
        if (-1 != i) {
            khVar.h(1);
            ((lh) khVar).e.writeInt(i);
        }
        byte[] bArr = iconCompat.c;
        if (bArr != null) {
            khVar.h(2);
            Parcel parcel = ((lh) khVar).e;
            parcel.writeInt(bArr.length);
            parcel.writeByteArray(bArr);
        }
        Parcelable parcelable = iconCompat.d;
        if (parcelable != null) {
            khVar.h(3);
            ((lh) khVar).e.writeParcelable(parcelable, 0);
        }
        int i2 = iconCompat.e;
        if (i2 != 0) {
            khVar.h(4);
            ((lh) khVar).e.writeInt(i2);
        }
        int i3 = iconCompat.f;
        if (i3 != 0) {
            khVar.h(5);
            ((lh) khVar).e.writeInt(i3);
        }
        ColorStateList colorStateList = iconCompat.g;
        if (colorStateList != null) {
            khVar.h(6);
            ((lh) khVar).e.writeParcelable(colorStateList, 0);
        }
        String str = iconCompat.i;
        if (str != null) {
            khVar.h(7);
            ((lh) khVar).e.writeString(str);
        }
        String str2 = iconCompat.j;
        if (str2 != null) {
            khVar.h(8);
            ((lh) khVar).e.writeString(str2);
        }
    }
}
