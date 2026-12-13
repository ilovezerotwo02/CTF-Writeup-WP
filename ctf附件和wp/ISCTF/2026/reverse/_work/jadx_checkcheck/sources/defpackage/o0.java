package defpackage;

import android.R;
import android.content.Context;
import android.graphics.Matrix;
import android.os.Build;
import android.util.LongSparseArray;
import android.util.TypedValue;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.view.ViewConfiguration;
import io.flutter.embedding.engine.renderer.e;
import java.nio.ByteBuffer;
import java.util.HashMap;
import java.util.PriorityQueue;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class o0 {
    public static final Matrix f = new Matrix();
    public final e a;
    public final p0 b;
    public final boolean c;
    public final HashMap d = new HashMap();
    public int e;

    public o0(e eVar, boolean z) {
        this.a = eVar;
        if (p0.g == null) {
            p0.g = new p0(10);
        }
        this.b = p0.g;
        this.c = z;
    }

    public static int b(int i) {
        if (i == 0) {
            return 4;
        }
        if (i != 1) {
            if (i == 5) {
                return 4;
            }
            if (i != 6) {
                if (i == 2) {
                    return 5;
                }
                if (i != 7) {
                    if (i == 3) {
                        return 0;
                    }
                    if (i != 8) {
                        return -1;
                    }
                }
                return 3;
            }
        }
        return 6;
    }

    public final void a(MotionEvent motionEvent, int i, int i2, int i3, Matrix matrix, ByteBuffer byteBuffer, Context context) {
        int i4;
        int i5;
        long j;
        long j2;
        int i6;
        float[] fArr;
        boolean z;
        long j3;
        double d;
        double d2;
        MotionEvent motionEvent2;
        double d3;
        double d4;
        o0 o0Var;
        float c;
        float scaledHorizontalScrollFactor;
        InputDevice.MotionRange motionRange;
        if (i2 == -1) {
            return;
        }
        int i7 = 3;
        int pointerId = (motionEvent.getPointerId(i) << 3) | (motionEvent.getToolType(i) & 7);
        int toolType = motionEvent.getToolType(i);
        if (toolType == 1) {
            i7 = 0;
        } else if (toolType == 2) {
            i7 = 2;
        } else if (toolType == 3) {
            i7 = 1;
        } else if (toolType != 4) {
            i7 = 5;
        }
        float[] fArr2 = {motionEvent.getX(i), motionEvent.getY(i)};
        matrix.mapPoints(fArr2);
        HashMap hashMap = this.d;
        if (i7 == 1) {
            i4 = 0;
            j = 0;
            j2 = motionEvent.getButtonState() & 31;
            if (j2 == 0) {
                i5 = 1;
                if (motionEvent.getSource() == 8194 && i2 == 4) {
                    hashMap.put(Integer.valueOf(pointerId), fArr2);
                }
            } else {
                i5 = 1;
            }
        } else {
            i4 = 0;
            i5 = 1;
            j = 0;
            j2 = i7 == 2 ? (motionEvent.getButtonState() >> 4) & 15 : 0L;
        }
        boolean containsKey = hashMap.containsKey(Integer.valueOf(pointerId));
        if (containsKey) {
            i6 = i2 == 4 ? 7 : i2 == 5 ? 8 : (i2 == 6 || i2 == 0) ? 9 : -1;
            if (i6 == -1) {
                return;
            }
        } else {
            i6 = -1;
        }
        if (this.c) {
            p0 p0Var = this.b;
            p0Var.getClass();
            z = containsKey;
            j3 = yb.a.incrementAndGet();
            fArr = fArr2;
            ((LongSparseArray) p0Var.d).put(j3, MotionEvent.obtain(motionEvent));
            ((PriorityQueue) p0Var.e).add(Long.valueOf(j3));
        } else {
            fArr = fArr2;
            z = containsKey;
            j3 = j;
        }
        int i8 = motionEvent.getActionMasked() == 8 ? i5 : i4;
        long eventTime = motionEvent.getEventTime() * 1000;
        byteBuffer.putLong(j3);
        byteBuffer.putLong(eventTime);
        if (z) {
            byteBuffer.putLong(i6);
            byteBuffer.putLong(4L);
        } else {
            byteBuffer.putLong(i2);
            byteBuffer.putLong(i7);
        }
        byteBuffer.putLong(i8);
        byteBuffer.putLong(pointerId);
        byteBuffer.putLong(j);
        if (z) {
            float[] fArr3 = (float[]) hashMap.get(Integer.valueOf(pointerId));
            byteBuffer.putDouble(fArr3[i4]);
            byteBuffer.putDouble(fArr3[i5]);
        } else {
            byteBuffer.putDouble(fArr[i4]);
            byteBuffer.putDouble(fArr[i5]);
        }
        byteBuffer.putDouble(0.0d);
        byteBuffer.putDouble(0.0d);
        byteBuffer.putLong(j2);
        byteBuffer.putLong(0L);
        byteBuffer.putLong(0L);
        byteBuffer.putDouble(motionEvent.getPressure(i));
        if (motionEvent.getDevice() == null || (motionRange = motionEvent.getDevice().getMotionRange(2)) == null) {
            d = 0.0d;
            d2 = 1.0d;
        } else {
            d = motionRange.getMin();
            d2 = motionRange.getMax();
        }
        byteBuffer.putDouble(d);
        byteBuffer.putDouble(d2);
        if (i7 == 2) {
            motionEvent2 = motionEvent;
            byteBuffer.putDouble(motionEvent2.getAxisValue(24, i));
            byteBuffer.putDouble(0.0d);
        } else {
            motionEvent2 = motionEvent;
            byteBuffer.putDouble(0.0d);
            byteBuffer.putDouble(0.0d);
        }
        byteBuffer.putDouble(motionEvent.getSize(i));
        byteBuffer.putDouble(motionEvent.getToolMajor(i));
        byteBuffer.putDouble(motionEvent.getToolMinor(i));
        byteBuffer.putDouble(0.0d);
        byteBuffer.putDouble(0.0d);
        byteBuffer.putDouble(motionEvent2.getAxisValue(8, i));
        if (i7 == 2) {
            byteBuffer.putDouble(motionEvent2.getAxisValue(25, i));
        } else {
            byteBuffer.putDouble(0.0d);
        }
        byteBuffer.putLong(i3);
        if (i8 == i5) {
            if (context != null) {
                int i9 = Build.VERSION.SDK_INT;
                if (i9 >= 26) {
                    scaledHorizontalScrollFactor = ViewConfiguration.get(context).getScaledHorizontalScrollFactor();
                    c = scaledHorizontalScrollFactor;
                    o0Var = this;
                } else {
                    o0Var = this;
                    c = o0Var.c(context);
                }
                d3 = c;
                d4 = i9 >= 26 ? ViewConfiguration.get(context).getScaledVerticalScrollFactor() : o0Var.c(context);
            } else {
                d3 = 48.0d;
                d4 = 48.0d;
            }
            byteBuffer.putDouble(d3 * (-motionEvent2.getAxisValue(10, i)));
            byteBuffer.putDouble(d4 * (-motionEvent2.getAxisValue(9, i)));
        } else {
            byteBuffer.putDouble(0.0d);
            byteBuffer.putDouble(0.0d);
        }
        if (z) {
            float[] fArr4 = (float[]) hashMap.get(Integer.valueOf(pointerId));
            byteBuffer.putDouble(fArr[i4] - fArr4[i4]);
            byteBuffer.putDouble(fArr[1] - fArr4[1]);
        } else {
            byteBuffer.putDouble(0.0d);
            byteBuffer.putDouble(0.0d);
        }
        byteBuffer.putDouble(0.0d);
        byteBuffer.putDouble(0.0d);
        byteBuffer.putDouble(1.0d);
        byteBuffer.putDouble(0.0d);
        byteBuffer.putLong(0L);
        if (z && i6 == 9) {
            hashMap.remove(Integer.valueOf(pointerId));
        }
    }

    public final int c(Context context) {
        if (this.e == 0) {
            TypedValue typedValue = new TypedValue();
            if (!context.getTheme().resolveAttribute(R.attr.listPreferredItemHeight, typedValue, true)) {
                return 48;
            }
            this.e = (int) typedValue.getDimension(context.getResources().getDisplayMetrics());
        }
        return this.e;
    }
}
