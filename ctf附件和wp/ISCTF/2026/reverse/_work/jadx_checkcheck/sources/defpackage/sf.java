package defpackage;

import java.io.Serializable;
import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class sf implements tb {
    public static final sf c = new sf();
    public static final boolean d;
    public static final Charset e;

    static {
        d = ByteOrder.nativeOrder() == ByteOrder.LITTLE_ENDIAN;
        e = Charset.forName("UTF8");
    }

    public static void c(ByteBuffer byteBuffer, int i) {
        int position = byteBuffer.position() % i;
        if (position != 0) {
            byteBuffer.position((byteBuffer.position() + i) - position);
        }
    }

    public static int d(ByteBuffer byteBuffer) {
        if (!byteBuffer.hasRemaining()) {
            throw new IllegalArgumentException("Message corrupted");
        }
        int i = byteBuffer.get() & 255;
        return i < 254 ? i : i == 254 ? byteBuffer.getChar() : byteBuffer.getInt();
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r0v10, types: [byte[], java.io.Serializable] */
    /* JADX WARN: Type inference failed for: r1v2, types: [int[], java.io.Serializable] */
    /* JADX WARN: Type inference failed for: r1v3, types: [java.io.Serializable, long[]] */
    /* JADX WARN: Type inference failed for: r1v4, types: [double[], java.io.Serializable] */
    /* JADX WARN: Type inference failed for: r1v7, types: [float[], java.io.Serializable] */
    public static Serializable e(ByteBuffer byteBuffer) {
        if (!byteBuffer.hasRemaining()) {
            throw new IllegalArgumentException("Message corrupted");
        }
        byte b = byteBuffer.get();
        Charset charset = e;
        int i = 0;
        switch (b) {
            case 0:
                return null;
            case 1:
                return Boolean.TRUE;
            case 2:
                return Boolean.FALSE;
            case 3:
                return Integer.valueOf(byteBuffer.getInt());
            case 4:
                return Long.valueOf(byteBuffer.getLong());
            case 5:
                byte[] bArr = new byte[d(byteBuffer)];
                byteBuffer.get(bArr);
                return new BigInteger(new String(bArr, charset), 16);
            case 6:
                c(byteBuffer, 8);
                return Double.valueOf(byteBuffer.getDouble());
            case 7:
                byte[] bArr2 = new byte[d(byteBuffer)];
                byteBuffer.get(bArr2);
                return new String(bArr2, charset);
            case 8:
                ?? r0 = new byte[d(byteBuffer)];
                byteBuffer.get((byte[]) r0);
                return r0;
            case 9:
                int d2 = d(byteBuffer);
                ?? r1 = new int[d2];
                c(byteBuffer, 4);
                byteBuffer.asIntBuffer().get((int[]) r1);
                byteBuffer.position((d2 * 4) + byteBuffer.position());
                return r1;
            case 10:
                int d3 = d(byteBuffer);
                ?? r12 = new long[d3];
                c(byteBuffer, 8);
                byteBuffer.asLongBuffer().get((long[]) r12);
                byteBuffer.position((d3 * 8) + byteBuffer.position());
                return r12;
            case 11:
                int d4 = d(byteBuffer);
                ?? r13 = new double[d4];
                c(byteBuffer, 8);
                byteBuffer.asDoubleBuffer().get((double[]) r13);
                byteBuffer.position((d4 * 8) + byteBuffer.position());
                return r13;
            case 12:
                int d5 = d(byteBuffer);
                ArrayList arrayList = new ArrayList(d5);
                while (i < d5) {
                    arrayList.add(e(byteBuffer));
                    i++;
                }
                return arrayList;
            case 13:
                int d6 = d(byteBuffer);
                HashMap hashMap = new HashMap();
                while (i < d6) {
                    hashMap.put(e(byteBuffer), e(byteBuffer));
                    i++;
                }
                return hashMap;
            case 14:
                int d7 = d(byteBuffer);
                ?? r14 = new float[d7];
                c(byteBuffer, 4);
                byteBuffer.asFloatBuffer().get((float[]) r14);
                byteBuffer.position((d7 * 4) + byteBuffer.position());
                return r14;
            default:
                throw new IllegalArgumentException("Message corrupted");
        }
    }

    public static void f(rf rfVar, int i) {
        int size = rfVar.size() % i;
        if (size != 0) {
            for (int i2 = 0; i2 < i - size; i2++) {
                rfVar.write(0);
            }
        }
    }

    public static void g(rf rfVar, int i) {
        if (d) {
            rfVar.write(i);
            rfVar.write(i >>> 8);
            rfVar.write(i >>> 16);
            rfVar.write(i >>> 24);
            return;
        }
        rfVar.write(i >>> 24);
        rfVar.write(i >>> 16);
        rfVar.write(i >>> 8);
        rfVar.write(i);
    }

    public static void h(rf rfVar, long j) {
        if (d) {
            rfVar.write((byte) j);
            rfVar.write((byte) (j >>> 8));
            rfVar.write((byte) (j >>> 16));
            rfVar.write((byte) (j >>> 24));
            rfVar.write((byte) (j >>> 32));
            rfVar.write((byte) (j >>> 40));
            rfVar.write((byte) (j >>> 48));
            rfVar.write((byte) (j >>> 56));
            return;
        }
        rfVar.write((byte) (j >>> 56));
        rfVar.write((byte) (j >>> 48));
        rfVar.write((byte) (j >>> 40));
        rfVar.write((byte) (j >>> 32));
        rfVar.write((byte) (j >>> 24));
        rfVar.write((byte) (j >>> 16));
        rfVar.write((byte) (j >>> 8));
        rfVar.write((byte) j);
    }

    public static void i(rf rfVar, int i) {
        if (i < 254) {
            rfVar.write(i);
            return;
        }
        if (i > 65535) {
            rfVar.write(255);
            g(rfVar, i);
            return;
        }
        rfVar.write(254);
        if (d) {
            rfVar.write(i);
            rfVar.write(i >>> 8);
        } else {
            rfVar.write(i >>> 8);
            rfVar.write(i);
        }
    }

    public static void j(rf rfVar, Object obj) {
        int i = 0;
        if (obj == null || obj.equals(null)) {
            rfVar.write(0);
            return;
        }
        if (obj instanceof Boolean) {
            rfVar.write(((Boolean) obj).booleanValue() ? 1 : 2);
            return;
        }
        boolean z = obj instanceof Number;
        Charset charset = e;
        if (z) {
            if ((obj instanceof Integer) || (obj instanceof Short) || (obj instanceof Byte)) {
                rfVar.write(3);
                g(rfVar, ((Number) obj).intValue());
                return;
            }
            if (obj instanceof Long) {
                rfVar.write(4);
                h(rfVar, ((Long) obj).longValue());
                return;
            }
            if ((obj instanceof Float) || (obj instanceof Double)) {
                rfVar.write(6);
                f(rfVar, 8);
                h(rfVar, Double.doubleToLongBits(((Number) obj).doubleValue()));
                return;
            } else {
                if (!(obj instanceof BigInteger)) {
                    throw new IllegalArgumentException("Unsupported Number type: " + obj.getClass());
                }
                rfVar.write(5);
                byte[] bytes = ((BigInteger) obj).toString(16).getBytes(charset);
                i(rfVar, bytes.length);
                rfVar.write(bytes, 0, bytes.length);
                return;
            }
        }
        if (obj instanceof CharSequence) {
            rfVar.write(7);
            byte[] bytes2 = obj.toString().getBytes(charset);
            i(rfVar, bytes2.length);
            rfVar.write(bytes2, 0, bytes2.length);
            return;
        }
        if (obj instanceof byte[]) {
            rfVar.write(8);
            byte[] bArr = (byte[]) obj;
            i(rfVar, bArr.length);
            rfVar.write(bArr, 0, bArr.length);
            return;
        }
        if (obj instanceof int[]) {
            rfVar.write(9);
            int[] iArr = (int[]) obj;
            i(rfVar, iArr.length);
            f(rfVar, 4);
            int length = iArr.length;
            while (i < length) {
                g(rfVar, iArr[i]);
                i++;
            }
            return;
        }
        if (obj instanceof long[]) {
            rfVar.write(10);
            long[] jArr = (long[]) obj;
            i(rfVar, jArr.length);
            f(rfVar, 8);
            int length2 = jArr.length;
            while (i < length2) {
                h(rfVar, jArr[i]);
                i++;
            }
            return;
        }
        if (obj instanceof double[]) {
            rfVar.write(11);
            double[] dArr = (double[]) obj;
            i(rfVar, dArr.length);
            f(rfVar, 8);
            int length3 = dArr.length;
            while (i < length3) {
                h(rfVar, Double.doubleToLongBits(dArr[i]));
                i++;
            }
            return;
        }
        if (obj instanceof List) {
            rfVar.write(12);
            List list = (List) obj;
            i(rfVar, list.size());
            Iterator it = list.iterator();
            while (it.hasNext()) {
                j(rfVar, it.next());
            }
            return;
        }
        if (obj instanceof Map) {
            rfVar.write(13);
            Map map = (Map) obj;
            i(rfVar, map.size());
            for (Map.Entry entry : map.entrySet()) {
                j(rfVar, entry.getKey());
                j(rfVar, entry.getValue());
            }
            return;
        }
        if (!(obj instanceof float[])) {
            StringBuilder sb = new StringBuilder("Unsupported value: '");
            sb.append(obj);
            Class<?> cls = obj.getClass();
            sb.append("' of type '");
            sb.append(cls);
            sb.append("'");
            throw new IllegalArgumentException(sb.toString());
        }
        rfVar.write(14);
        float[] fArr = (float[]) obj;
        i(rfVar, fArr.length);
        f(rfVar, 4);
        int length4 = fArr.length;
        while (i < length4) {
            g(rfVar, Float.floatToIntBits(fArr[i]));
            i++;
        }
    }

    @Override // defpackage.tb
    public final Object a(ByteBuffer byteBuffer) {
        if (byteBuffer == null) {
            return null;
        }
        byteBuffer.order(ByteOrder.nativeOrder());
        Serializable e2 = e(byteBuffer);
        if (byteBuffer.hasRemaining()) {
            throw new IllegalArgumentException("Message corrupted");
        }
        return e2;
    }

    @Override // defpackage.tb
    public final ByteBuffer b(Object obj) {
        if (obj == null) {
            return null;
        }
        rf rfVar = new rf();
        j(rfVar, obj);
        ByteBuffer allocateDirect = ByteBuffer.allocateDirect(rfVar.size());
        allocateDirect.put(rfVar.a(), 0, rfVar.size());
        return allocateDirect;
    }
}
