package defpackage;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.ColorSpace;
import android.graphics.Paint;
import android.hardware.HardwareBuffer;
import android.media.Image;
import android.media.ImageReader;
import android.os.Build;
import android.util.Log;
import android.view.Surface;
import android.view.View;
import io.flutter.embedding.engine.renderer.e;
import java.nio.ByteBuffer;
import java.util.Locale;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class c7 extends View implements zd {
    public ImageReader a;
    public Image b;
    public Bitmap c;
    public e d;
    public final boolean e;
    public final int f;
    public boolean g;

    /* JADX WARN: 'super' call moved to the top of the method (can break code semantics) */
    public c7(Context context, int i, int i2, int i3) {
        super(context, null);
        ImageReader f = f(i, i2);
        this.e = false;
        this.g = false;
        this.a = f;
        this.f = i3;
        setAlpha(0.0f);
        this.e = dh.i(getContext());
    }

    public static ImageReader f(int i, int i2) {
        ImageReader newInstance;
        if (i <= 0) {
            Locale locale = Locale.US;
            Log.w("FlutterImageView", "ImageReader width must be greater than 0, but given width=" + i + ", set width=1");
            i = 1;
        }
        if (i2 <= 0) {
            Locale locale2 = Locale.US;
            Log.w("FlutterImageView", "ImageReader height must be greater than 0, but given height=" + i2 + ", set height=1");
            i2 = 1;
        }
        if (Build.VERSION.SDK_INT < 29) {
            return ImageReader.newInstance(i, i2, 1, 3);
        }
        newInstance = ImageReader.newInstance(i, i2, 1, 3, 768L);
        return newInstance;
    }

    @Override // defpackage.zd
    public final void a(e eVar) {
        if (d6.f(this.f) == 0) {
            Surface surface = this.a.getSurface();
            eVar.b = surface;
            eVar.a.onSurfaceWindowChanged(surface);
        }
        setAlpha(1.0f);
        this.d = eVar;
        this.g = true;
    }

    @Override // defpackage.zd
    public final void c() {
        if (this.g) {
            setAlpha(0.0f);
            e();
            this.c = null;
            Image image = this.b;
            if (image != null) {
                image.close();
                this.b = null;
            }
            invalidate();
            this.g = false;
        }
    }

    public final boolean e() {
        if (!this.g) {
            return false;
        }
        Image acquireLatestImage = this.a.acquireLatestImage();
        if (acquireLatestImage != null) {
            Image image = this.b;
            if (image != null) {
                image.close();
                this.b = null;
            }
            this.b = acquireLatestImage;
            invalidate();
        }
        return acquireLatestImage != null;
    }

    public final void g(int i, int i2) {
        if (this.d == null) {
            return;
        }
        if (i == this.a.getWidth() && i2 == this.a.getHeight()) {
            return;
        }
        Image image = this.b;
        if (image != null) {
            image.close();
            this.b = null;
        }
        this.a.close();
        this.a = f(i, i2);
    }

    @Override // defpackage.zd
    public e getAttachedRenderer() {
        return this.d;
    }

    public ImageReader getImageReader() {
        return this.a;
    }

    public Surface getSurface() {
        return this.a.getSurface();
    }

    @Override // android.view.View
    public final void onDraw(Canvas canvas) {
        HardwareBuffer hardwareBuffer;
        ColorSpace colorSpace;
        Bitmap wrapHardwareBuffer;
        ColorSpace.Named unused;
        super.onDraw(canvas);
        Image image = this.b;
        if (image != null) {
            if (Build.VERSION.SDK_INT >= 29) {
                hardwareBuffer = image.getHardwareBuffer();
                unused = ColorSpace.Named.SRGB;
                colorSpace = ColorSpace.get(ColorSpace.Named.SRGB);
                wrapHardwareBuffer = Bitmap.wrapHardwareBuffer(hardwareBuffer, colorSpace);
                this.c = wrapHardwareBuffer;
                hardwareBuffer.close();
            } else {
                Image.Plane[] planes = image.getPlanes();
                if (planes.length == 1) {
                    Image.Plane plane = planes[0];
                    int rowStride = plane.getRowStride() / plane.getPixelStride();
                    int height = this.b.getHeight();
                    Bitmap bitmap = this.c;
                    if (bitmap == null || bitmap.getWidth() != rowStride || this.c.getHeight() != height) {
                        this.c = Bitmap.createBitmap(rowStride, height, Bitmap.Config.ARGB_8888);
                    }
                    ByteBuffer buffer = plane.getBuffer();
                    buffer.rewind();
                    this.c.copyPixelsFromBuffer(buffer);
                }
            }
        }
        Bitmap bitmap2 = this.c;
        if (bitmap2 != null) {
            canvas.drawBitmap(bitmap2, 0.0f, 0.0f, (Paint) null);
        }
    }

    @Override // android.view.View
    public final void onMeasure(int i, int i2) {
        if (!this.e) {
            super.onMeasure(i, i2);
            return;
        }
        int mode = View.MeasureSpec.getMode(i);
        setMeasuredDimension(Math.max(View.MeasureSpec.getSize(i), mode == 0 ? 1 : 0), Math.max(View.MeasureSpec.getSize(i2), View.MeasureSpec.getMode(i2) == 0 ? 1 : 0));
    }

    @Override // android.view.View
    public final void onSizeChanged(int i, int i2, int i3, int i4) {
        if (!(i == this.a.getWidth() && i2 == this.a.getHeight()) && this.f == 1 && this.g) {
            g(i, i2);
            e eVar = this.d;
            Surface surface = this.a.getSurface();
            eVar.b = surface;
            eVar.a.onSurfaceWindowChanged(surface);
        }
    }

    @Override // defpackage.zd
    public final void b() {
    }

    @Override // defpackage.zd
    public final void d() {
    }
}
