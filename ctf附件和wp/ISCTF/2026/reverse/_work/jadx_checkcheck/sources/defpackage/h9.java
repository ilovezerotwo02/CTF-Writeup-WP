package defpackage;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import java.nio.ByteBuffer;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class h9 extends b0 {
    public final /* synthetic */ int e;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public /* synthetic */ h9(e7 e7Var, int i) {
        super(5, e7Var);
        this.e = i;
    }

    @Override // defpackage.b0
    public final Bitmap t(ByteBuffer byteBuffer, ub ubVar) {
        switch (this.e) {
            case 0:
                Bitmap t = super.t(byteBuffer, ubVar);
                if (t != null) {
                    return t;
                }
                int remaining = byteBuffer.remaining();
                byte[] bArr = new byte[remaining];
                byteBuffer.get(bArr);
                byteBuffer.rewind();
                BitmapFactory.Options options = new BitmapFactory.Options();
                options.inPreferredConfig = Bitmap.Config.ARGB_8888;
                Bitmap decodeByteArray = BitmapFactory.decodeByteArray(bArr, 0, remaining, options);
                if (ubVar.c == 0) {
                    return dh.b(decodeByteArray, ubVar.e);
                }
                Matrix matrix = new Matrix();
                matrix.postRotate(ubVar.c);
                Bitmap createBitmap = Bitmap.createBitmap(decodeByteArray, 0, 0, decodeByteArray.getWidth(), decodeByteArray.getHeight(), matrix, true);
                decodeByteArray.recycle();
                return dh.b(createBitmap, ubVar.e);
            default:
                return dh.b(super.t(byteBuffer, ubVar), ubVar.e);
        }
    }
}
