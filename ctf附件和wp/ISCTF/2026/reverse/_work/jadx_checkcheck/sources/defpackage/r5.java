package defpackage;

import android.media.MediaMetadataRetriever;
import android.os.Build;
import android.util.Log;
import java.io.EOFException;
import java.io.FileDescriptor;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TimeZone;
import java.util.regex.Pattern;
import java.util.zip.CRC32;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class r5 {
    public static final byte[] A;
    public static final String[] B;
    public static final int[] C;
    public static final byte[] D;
    public static final o5 E;
    public static final o5[][] F;
    public static final o5[] G;
    public static final HashMap[] H;
    public static final HashMap[] I;
    public static final Set J;
    public static final HashMap K;
    public static final Charset L;
    public static final byte[] M;
    public static final byte[] N;
    public static final boolean l = Log.isLoggable("ExifInterface", 3);
    public static final int[] m;
    public static final int[] n;
    public static final byte[] o;
    public static final byte[] p;
    public static final byte[] q;
    public static final byte[] r;
    public static final byte[] s;
    public static final byte[] t;
    public static final byte[] u;
    public static final byte[] v;
    public static final byte[] w;
    public static final byte[] x;
    public static final byte[] y;
    public static final byte[] z;
    public final FileDescriptor a;
    public int b;
    public final HashMap[] c;
    public final HashSet d;
    public ByteOrder e;
    public boolean f;
    public int g;
    public int h;
    public int i;
    public int j;
    public n5 k;

    static {
        Arrays.asList(1, 6, 3, 8);
        Arrays.asList(2, 7, 4, 5);
        m = new int[]{8, 8, 8};
        n = new int[]{8};
        o = new byte[]{-1, -40, -1};
        p = new byte[]{102, 116, 121, 112};
        q = new byte[]{109, 105, 102, 49};
        r = new byte[]{104, 101, 105, 99};
        s = new byte[]{97, 118, 105, 102};
        t = new byte[]{97, 118, 105, 115};
        u = new byte[]{79, 76, 89, 77, 80, 0};
        v = new byte[]{79, 76, 89, 77, 80, 85, 83, 0, 73, 73};
        w = new byte[]{-119, 80, 78, 71, 13, 10, 26, 10};
        x = "XML:com.adobe.xmp\u0000\u0000\u0000\u0000\u0000".getBytes(StandardCharsets.UTF_8);
        y = new byte[]{82, 73, 70, 70};
        z = new byte[]{87, 69, 66, 80};
        A = new byte[]{69, 88, 73, 70};
        "VP8X".getBytes(Charset.defaultCharset());
        "VP8L".getBytes(Charset.defaultCharset());
        "VP8 ".getBytes(Charset.defaultCharset());
        "ANIM".getBytes(Charset.defaultCharset());
        "ANMF".getBytes(Charset.defaultCharset());
        B = new String[]{"", "BYTE", "STRING", "USHORT", "ULONG", "URATIONAL", "SBYTE", "UNDEFINED", "SSHORT", "SLONG", "SRATIONAL", "SINGLE", "DOUBLE", "IFD"};
        C = new int[]{0, 1, 1, 2, 4, 8, 1, 1, 2, 4, 8, 4, 8, 1};
        D = new byte[]{65, 83, 67, 73, 73, 0, 0, 0};
        o5[] o5VarArr = {new o5("NewSubfileType", 254, 4), new o5("SubfileType", 255, 4), new o5(256, 3, 4, "ImageWidth"), new o5(257, 3, 4, "ImageLength"), new o5("BitsPerSample", 258, 3), new o5("Compression", 259, 3), new o5("PhotometricInterpretation", 262, 3), new o5("ImageDescription", 270, 2), new o5("Make", 271, 2), new o5("Model", 272, 2), new o5(273, 3, 4, "StripOffsets"), new o5("Orientation", 274, 3), new o5("SamplesPerPixel", 277, 3), new o5(278, 3, 4, "RowsPerStrip"), new o5(279, 3, 4, "StripByteCounts"), new o5("XResolution", 282, 5), new o5("YResolution", 283, 5), new o5("PlanarConfiguration", 284, 3), new o5("ResolutionUnit", 296, 3), new o5("TransferFunction", 301, 3), new o5("Software", 305, 2), new o5("DateTime", 306, 2), new o5("Artist", 315, 2), new o5("WhitePoint", 318, 5), new o5("PrimaryChromaticities", 319, 5), new o5("SubIFDPointer", 330, 4), new o5("JPEGInterchangeFormat", 513, 4), new o5("JPEGInterchangeFormatLength", 514, 4), new o5("YCbCrCoefficients", 529, 5), new o5("YCbCrSubSampling", 530, 3), new o5("YCbCrPositioning", 531, 3), new o5("ReferenceBlackWhite", 532, 5), new o5("Copyright", 33432, 2), new o5("ExifIFDPointer", 34665, 4), new o5("GPSInfoIFDPointer", 34853, 4), new o5("SensorTopBorder", 4, 4), new o5("SensorLeftBorder", 5, 4), new o5("SensorBottomBorder", 6, 4), new o5("SensorRightBorder", 7, 4), new o5("ISO", 23, 3), new o5("JpgFromRaw", 46, 7), new o5("Xmp", 700, 1)};
        o5[] o5VarArr2 = {new o5("ExposureTime", 33434, 5), new o5("FNumber", 33437, 5), new o5("ExposureProgram", 34850, 3), new o5("SpectralSensitivity", 34852, 2), new o5("PhotographicSensitivity", 34855, 3), new o5("OECF", 34856, 7), new o5("SensitivityType", 34864, 3), new o5("StandardOutputSensitivity", 34865, 4), new o5("RecommendedExposureIndex", 34866, 4), new o5("ISOSpeed", 34867, 4), new o5("ISOSpeedLatitudeyyy", 34868, 4), new o5("ISOSpeedLatitudezzz", 34869, 4), new o5("ExifVersion", 36864, 2), new o5("DateTimeOriginal", 36867, 2), new o5("DateTimeDigitized", 36868, 2), new o5("OffsetTime", 36880, 2), new o5("OffsetTimeOriginal", 36881, 2), new o5("OffsetTimeDigitized", 36882, 2), new o5("ComponentsConfiguration", 37121, 7), new o5("CompressedBitsPerPixel", 37122, 5), new o5("ShutterSpeedValue", 37377, 10), new o5("ApertureValue", 37378, 5), new o5("BrightnessValue", 37379, 10), new o5("ExposureBiasValue", 37380, 10), new o5("MaxApertureValue", 37381, 5), new o5("SubjectDistance", 37382, 5), new o5("MeteringMode", 37383, 3), new o5("LightSource", 37384, 3), new o5("Flash", 37385, 3), new o5("FocalLength", 37386, 5), new o5("SubjectArea", 37396, 3), new o5("MakerNote", 37500, 7), new o5("UserComment", 37510, 7), new o5("SubSecTime", 37520, 2), new o5("SubSecTimeOriginal", 37521, 2), new o5("SubSecTimeDigitized", 37522, 2), new o5("FlashpixVersion", 40960, 7), new o5("ColorSpace", 40961, 3), new o5(40962, 3, 4, "PixelXDimension"), new o5(40963, 3, 4, "PixelYDimension"), new o5("RelatedSoundFile", 40964, 2), new o5("InteroperabilityIFDPointer", 40965, 4), new o5("FlashEnergy", 41483, 5), new o5("SpatialFrequencyResponse", 41484, 7), new o5("FocalPlaneXResolution", 41486, 5), new o5("FocalPlaneYResolution", 41487, 5), new o5("FocalPlaneResolutionUnit", 41488, 3), new o5("SubjectLocation", 41492, 3), new o5("ExposureIndex", 41493, 5), new o5("SensingMethod", 41495, 3), new o5("FileSource", 41728, 7), new o5("SceneType", 41729, 7), new o5("CFAPattern", 41730, 7), new o5("CustomRendered", 41985, 3), new o5("ExposureMode", 41986, 3), new o5("WhiteBalance", 41987, 3), new o5("DigitalZoomRatio", 41988, 5), new o5("FocalLengthIn35mmFilm", 41989, 3), new o5("SceneCaptureType", 41990, 3), new o5("GainControl", 41991, 3), new o5("Contrast", 41992, 3), new o5("Saturation", 41993, 3), new o5("Sharpness", 41994, 3), new o5("DeviceSettingDescription", 41995, 7), new o5("SubjectDistanceRange", 41996, 3), new o5("ImageUniqueID", 42016, 2), new o5("CameraOwnerName", 42032, 2), new o5("BodySerialNumber", 42033, 2), new o5("LensSpecification", 42034, 5), new o5("LensMake", 42035, 2), new o5("LensModel", 42036, 2), new o5("Gamma", 42240, 5), new o5("DNGVersion", 50706, 1), new o5(50720, 3, 4, "DefaultCropSize")};
        o5[] o5VarArr3 = {new o5("GPSVersionID", 0, 1), new o5("GPSLatitudeRef", 1, 2), new o5(2, 5, 10, "GPSLatitude"), new o5("GPSLongitudeRef", 3, 2), new o5(4, 5, 10, "GPSLongitude"), new o5("GPSAltitudeRef", 5, 1), new o5("GPSAltitude", 6, 5), new o5("GPSTimeStamp", 7, 5), new o5("GPSSatellites", 8, 2), new o5("GPSStatus", 9, 2), new o5("GPSMeasureMode", 10, 2), new o5("GPSDOP", 11, 5), new o5("GPSSpeedRef", 12, 2), new o5("GPSSpeed", 13, 5), new o5("GPSTrackRef", 14, 2), new o5("GPSTrack", 15, 5), new o5("GPSImgDirectionRef", 16, 2), new o5("GPSImgDirection", 17, 5), new o5("GPSMapDatum", 18, 2), new o5("GPSDestLatitudeRef", 19, 2), new o5("GPSDestLatitude", 20, 5), new o5("GPSDestLongitudeRef", 21, 2), new o5("GPSDestLongitude", 22, 5), new o5("GPSDestBearingRef", 23, 2), new o5("GPSDestBearing", 24, 5), new o5("GPSDestDistanceRef", 25, 2), new o5("GPSDestDistance", 26, 5), new o5("GPSProcessingMethod", 27, 7), new o5("GPSAreaInformation", 28, 7), new o5("GPSDateStamp", 29, 2), new o5("GPSDifferential", 30, 3), new o5("GPSHPositioningError", 31, 5)};
        o5[] o5VarArr4 = {new o5("InteroperabilityIndex", 1, 2)};
        o5[] o5VarArr5 = {new o5("NewSubfileType", 254, 4), new o5("SubfileType", 255, 4), new o5(256, 3, 4, "ThumbnailImageWidth"), new o5(257, 3, 4, "ThumbnailImageLength"), new o5("BitsPerSample", 258, 3), new o5("Compression", 259, 3), new o5("PhotometricInterpretation", 262, 3), new o5("ImageDescription", 270, 2), new o5("Make", 271, 2), new o5("Model", 272, 2), new o5(273, 3, 4, "StripOffsets"), new o5("ThumbnailOrientation", 274, 3), new o5("SamplesPerPixel", 277, 3), new o5(278, 3, 4, "RowsPerStrip"), new o5(279, 3, 4, "StripByteCounts"), new o5("XResolution", 282, 5), new o5("YResolution", 283, 5), new o5("PlanarConfiguration", 284, 3), new o5("ResolutionUnit", 296, 3), new o5("TransferFunction", 301, 3), new o5("Software", 305, 2), new o5("DateTime", 306, 2), new o5("Artist", 315, 2), new o5("WhitePoint", 318, 5), new o5("PrimaryChromaticities", 319, 5), new o5("SubIFDPointer", 330, 4), new o5("JPEGInterchangeFormat", 513, 4), new o5("JPEGInterchangeFormatLength", 514, 4), new o5("YCbCrCoefficients", 529, 5), new o5("YCbCrSubSampling", 530, 3), new o5("YCbCrPositioning", 531, 3), new o5("ReferenceBlackWhite", 532, 5), new o5("Copyright", 33432, 2), new o5("ExifIFDPointer", 34665, 4), new o5("GPSInfoIFDPointer", 34853, 4), new o5("DNGVersion", 50706, 1), new o5(50720, 3, 4, "DefaultCropSize")};
        E = new o5("StripOffsets", 273, 3);
        F = new o5[][]{o5VarArr, o5VarArr2, o5VarArr3, o5VarArr4, o5VarArr5, o5VarArr, new o5[]{new o5("ThumbnailImage", 256, 7), new o5("CameraSettingsIFDPointer", 8224, 4), new o5("ImageProcessingIFDPointer", 8256, 4)}, new o5[]{new o5("PreviewImageStart", 257, 4), new o5("PreviewImageLength", 258, 4)}, new o5[]{new o5("AspectFrame", 4371, 3)}, new o5[]{new o5("ColorSpace", 55, 3)}};
        G = new o5[]{new o5("SubIFDPointer", 330, 4), new o5("ExifIFDPointer", 34665, 4), new o5("GPSInfoIFDPointer", 34853, 4), new o5("InteroperabilityIFDPointer", 40965, 4), new o5("CameraSettingsIFDPointer", 8224, 1), new o5("ImageProcessingIFDPointer", 8256, 1)};
        H = new HashMap[10];
        I = new HashMap[10];
        J = Collections.unmodifiableSet(new HashSet(Arrays.asList("FNumber", "DigitalZoomRatio", "ExposureTime", "SubjectDistance")));
        K = new HashMap();
        Charset forName = Charset.forName("US-ASCII");
        L = forName;
        M = "Exif\u0000\u0000".getBytes(forName);
        N = "http://ns.adobe.com/xap/1.0/\u0000".getBytes(forName);
        Locale locale = Locale.US;
        new SimpleDateFormat("yyyy:MM:dd HH:mm:ss", locale).setTimeZone(TimeZone.getTimeZone("UTC"));
        new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", locale).setTimeZone(TimeZone.getTimeZone("UTC"));
        int i = 0;
        while (true) {
            o5[][] o5VarArr6 = F;
            if (i >= o5VarArr6.length) {
                HashMap hashMap = K;
                o5[] o5VarArr7 = G;
                hashMap.put(Integer.valueOf(o5VarArr7[0].a), 5);
                hashMap.put(Integer.valueOf(o5VarArr7[1].a), 1);
                hashMap.put(Integer.valueOf(o5VarArr7[2].a), 2);
                hashMap.put(Integer.valueOf(o5VarArr7[3].a), 3);
                hashMap.put(Integer.valueOf(o5VarArr7[4].a), 7);
                hashMap.put(Integer.valueOf(o5VarArr7[5].a), 8);
                Pattern.compile(".*[1-9].*");
                Pattern.compile("^(\\d{2}):(\\d{2}):(\\d{2})$");
                Pattern.compile("^(\\d{4}):(\\d{2}):(\\d{2})\\s(\\d{2}):(\\d{2}):(\\d{2})$");
                Pattern.compile("^(\\d{4})-(\\d{2})-(\\d{2})\\s(\\d{2}):(\\d{2}):(\\d{2})$");
                return;
            }
            H[i] = new HashMap();
            I[i] = new HashMap();
            for (o5 o5Var : o5VarArr6[i]) {
                H[i].put(Integer.valueOf(o5Var.a), o5Var);
                I[i].put(o5Var.b, o5Var);
            }
            i++;
        }
    }

    /* JADX WARN: Removed duplicated region for block: B:27:0x00c2 A[ORIG_RETURN, RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:51:0x00ad A[Catch: all -> 0x002e, TRY_ENTER, TRY_LEAVE, TryCatch #2 {all -> 0x002e, blocks: (B:3:0x001f, B:5:0x0022, B:7:0x0037, B:13:0x0054, B:20:0x0067, B:21:0x007a, B:30:0x006f, B:31:0x0073, B:32:0x0077, B:33:0x0084, B:35:0x008d, B:37:0x0093, B:39:0x0099, B:41:0x009f, B:51:0x00ad), top: B:2:0x001f }] */
    /* JADX WARN: Removed duplicated region for block: B:54:? A[RETURN, SYNTHETIC] */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public r5(java.io.ByteArrayInputStream r9) {
        /*
            r8 = this;
            r8.<init>()
            o5[][] r0 = defpackage.r5.F
            int r1 = r0.length
            java.util.HashMap[] r1 = new java.util.HashMap[r1]
            r8.c = r1
            java.util.HashSet r1 = new java.util.HashSet
            int r2 = r0.length
            r1.<init>(r2)
            r8.d = r1
            java.nio.ByteOrder r1 = java.nio.ByteOrder.BIG_ENDIAN
            r8.e = r1
            java.lang.String r1 = "ExifInterface"
            boolean r2 = defpackage.r5.l
            r3 = 0
            r8.a = r3
            r3 = 0
            r4 = r3
        L1f:
            int r5 = r0.length     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            if (r4 >= r5) goto L37
            java.util.HashMap[] r5 = r8.c     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            java.util.HashMap r6 = new java.util.HashMap     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r6.<init>()     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r5[r4] = r6     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            int r4 = r4 + 1
            goto L1f
        L2e:
            r9 = move-exception
            goto Lb3
        L31:
            r9 = move-exception
            goto Lab
        L34:
            r9 = move-exception
            goto Lab
        L37:
            java.io.BufferedInputStream r0 = new java.io.BufferedInputStream     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r4 = 5000(0x1388, float:7.006E-42)
            r0.<init>(r9, r4)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            int r9 = r8.f(r0)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r8.b = r9     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r4 = 14
            r5 = 13
            r6 = 9
            r7 = 4
            if (r9 == r7) goto L84
            if (r9 == r6) goto L84
            if (r9 == r5) goto L84
            if (r9 != r4) goto L54
            goto L84
        L54:
            q5 r9 = new q5     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r9.<init>(r0)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            int r0 = r8.b     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r3 = 12
            if (r0 == r3) goto L77
            r3 = 15
            if (r0 != r3) goto L64
            goto L77
        L64:
            r3 = 7
            if (r0 != r3) goto L6b
            r8.g(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto L7a
        L6b:
            r3 = 10
            if (r0 != r3) goto L73
            r8.k(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto L7a
        L73:
            r8.j(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto L7a
        L77:
            r8.d(r9, r0)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
        L7a:
            int r0 = r8.g     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            long r3 = (long) r0     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r9.b(r3)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r8.u(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto La2
        L84:
            m5 r9 = new m5     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            r9.<init>(r0)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            int r0 = r8.b     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            if (r0 != r7) goto L91
            r8.e(r9, r3, r3)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto La2
        L91:
            if (r0 != r5) goto L97
            r8.h(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto La2
        L97:
            if (r0 != r6) goto L9d
            r8.i(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
            goto La2
        L9d:
            if (r0 != r4) goto La2
            r8.l(r9)     // Catch: java.lang.Throwable -> L2e java.lang.UnsupportedOperationException -> L31 java.io.IOException -> L34
        La2:
            r8.a()
            if (r2 == 0) goto Lc2
        La7:
            r8.p()
            goto Lc2
        Lab:
            if (r2 == 0) goto Lbc
            java.lang.String r0 = "Invalid image: ExifInterface got an unsupported image format file (ExifInterface supports JPEG and some RAW image formats only) or a corrupted JPEG file to ExifInterface."
            android.util.Log.w(r1, r0, r9)     // Catch: java.lang.Throwable -> L2e
            goto Lbc
        Lb3:
            r8.a()
            if (r2 == 0) goto Lbb
            r8.p()
        Lbb:
            throw r9
        Lbc:
            r8.a()
            if (r2 == 0) goto Lc2
            goto La7
        Lc2:
            return
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.r5.<init>(java.io.ByteArrayInputStream):void");
    }

    public static ByteOrder q(m5 m5Var) {
        short readShort = m5Var.readShort();
        boolean z2 = l;
        if (readShort == 18761) {
            if (z2) {
                Log.d("ExifInterface", "readExifSegment: Byte Align II");
            }
            return ByteOrder.LITTLE_ENDIAN;
        }
        if (readShort != 19789) {
            o.g("Invalid byte order: ", Integer.toHexString(readShort));
            return null;
        }
        if (z2) {
            Log.d("ExifInterface", "readExifSegment: Byte Align MM");
        }
        return ByteOrder.BIG_ENDIAN;
    }

    public final void a() {
        String b = b("DateTimeOriginal");
        HashMap[] hashMapArr = this.c;
        if (b != null && b("DateTime") == null) {
            HashMap hashMap = hashMapArr[0];
            byte[] bytes = b.concat("\u0000").getBytes(L);
            hashMap.put("DateTime", new n5(bytes, 2, bytes.length));
        }
        if (b("ImageWidth") == null) {
            hashMapArr[0].put("ImageWidth", n5.a(0L, this.e));
        }
        if (b("ImageLength") == null) {
            hashMapArr[0].put("ImageLength", n5.a(0L, this.e));
        }
        if (b("Orientation") == null) {
            hashMapArr[0].put("Orientation", n5.a(0L, this.e));
        }
        if (b("LightSource") == null) {
            hashMapArr[1].put("LightSource", n5.a(0L, this.e));
        }
    }

    public final String b(String str) {
        n5 c = c(str);
        if (c != null) {
            int i = c.a;
            if (str.equals("GPSTimeStamp")) {
                if (i != 5 && i != 10) {
                    Log.w("ExifInterface", "GPS Timestamp format is not rational. format=" + i);
                    return null;
                }
                p5[] p5VarArr = (p5[]) c.g(this.e);
                if (p5VarArr == null || p5VarArr.length != 3) {
                    Log.w("ExifInterface", "Invalid GPS Timestamp array. array=" + Arrays.toString(p5VarArr));
                    return null;
                }
                p5 p5Var = p5VarArr[0];
                Integer valueOf = Integer.valueOf((int) (p5Var.a / p5Var.b));
                p5 p5Var2 = p5VarArr[1];
                Integer valueOf2 = Integer.valueOf((int) (p5Var2.a / p5Var2.b));
                p5 p5Var3 = p5VarArr[2];
                return String.format("%02d:%02d:%02d", valueOf, valueOf2, Integer.valueOf((int) (p5Var3.a / p5Var3.b)));
            }
            boolean contains = J.contains(str);
            ByteOrder byteOrder = this.e;
            if (!contains) {
                return c.f(byteOrder);
            }
            try {
                return Double.toString(c.d(byteOrder));
            } catch (NumberFormatException unused) {
            }
        }
        return null;
    }

    public final n5 c(String str) {
        n5 n5Var;
        int i;
        n5 n5Var2;
        if ("ISOSpeedRatings".equals(str)) {
            if (l) {
                Log.d("ExifInterface", "getExifAttribute: Replacing TAG_ISO_SPEED_RATINGS with TAG_PHOTOGRAPHIC_SENSITIVITY.");
            }
            str = "PhotographicSensitivity";
        }
        if ("Xmp".equals(str) && (i = this.b) != 4 && ((i == 9 || i == 15 || i == 12 || i == 13) && (n5Var2 = this.k) != null)) {
            return n5Var2;
        }
        for (int i2 = 0; i2 < F.length; i2++) {
            n5 n5Var3 = (n5) this.c[i2].get(str);
            if (n5Var3 != null) {
                return n5Var3;
            }
        }
        if (!"Xmp".equals(str) || (n5Var = this.k) == null) {
            return null;
        }
        return n5Var;
    }

    public final void d(q5 q5Var, int i) {
        String str;
        String str2;
        String str3;
        int i2 = Build.VERSION.SDK_INT;
        if (i2 < 28) {
            throw new UnsupportedOperationException("Reading EXIF from HEIC files is supported from SDK 28 and above");
        }
        if (i == 15 && i2 < 31) {
            throw new UnsupportedOperationException("Reading EXIF from AVIF files is supported from SDK 31 and above");
        }
        MediaMetadataRetriever mediaMetadataRetriever = new MediaMetadataRetriever();
        try {
            try {
                mediaMetadataRetriever.setDataSource(new l5(q5Var));
                String extractMetadata = mediaMetadataRetriever.extractMetadata(33);
                String extractMetadata2 = mediaMetadataRetriever.extractMetadata(34);
                String extractMetadata3 = mediaMetadataRetriever.extractMetadata(26);
                String extractMetadata4 = mediaMetadataRetriever.extractMetadata(17);
                if ("yes".equals(extractMetadata3)) {
                    str = mediaMetadataRetriever.extractMetadata(29);
                    str3 = mediaMetadataRetriever.extractMetadata(30);
                    str2 = mediaMetadataRetriever.extractMetadata(31);
                } else if ("yes".equals(extractMetadata4)) {
                    str = mediaMetadataRetriever.extractMetadata(18);
                    str3 = mediaMetadataRetriever.extractMetadata(19);
                    str2 = mediaMetadataRetriever.extractMetadata(24);
                } else {
                    str = null;
                    str2 = null;
                    str3 = null;
                }
                HashMap[] hashMapArr = this.c;
                if (str != null) {
                    hashMapArr[0].put("ImageWidth", n5.c(Integer.parseInt(str), this.e));
                }
                if (str3 != null) {
                    hashMapArr[0].put("ImageLength", n5.c(Integer.parseInt(str3), this.e));
                }
                if (str2 != null) {
                    int parseInt = Integer.parseInt(str2);
                    hashMapArr[0].put("Orientation", n5.c(parseInt != 90 ? parseInt != 180 ? parseInt != 270 ? 1 : 8 : 3 : 6, this.e));
                }
                if (extractMetadata != null && extractMetadata2 != null) {
                    int parseInt2 = Integer.parseInt(extractMetadata);
                    int parseInt3 = Integer.parseInt(extractMetadata2);
                    if (parseInt3 <= 6) {
                        throw new IOException("Invalid exif length");
                    }
                    q5Var.b(parseInt2);
                    byte[] bArr = new byte[6];
                    q5Var.readFully(bArr);
                    int i3 = parseInt2 + 6;
                    int i4 = parseInt3 - 6;
                    if (!Arrays.equals(bArr, M)) {
                        throw new IOException("Invalid identifier");
                    }
                    byte[] bArr2 = new byte[i4];
                    q5Var.readFully(bArr2);
                    this.g = i3;
                    r(bArr2, 0);
                }
                String extractMetadata5 = mediaMetadataRetriever.extractMetadata(41);
                String extractMetadata6 = mediaMetadataRetriever.extractMetadata(42);
                if (extractMetadata5 != null && extractMetadata6 != null) {
                    int parseInt4 = Integer.parseInt(extractMetadata5);
                    int parseInt5 = Integer.parseInt(extractMetadata6);
                    long j = parseInt4;
                    q5Var.b(j);
                    byte[] bArr3 = new byte[parseInt5];
                    q5Var.readFully(bArr3);
                    this.k = new n5(j, bArr3, 1, parseInt5);
                }
                if (l) {
                    Log.d("ExifInterface", "Heif meta: " + str + "x" + str3 + ", rotation " + str2);
                }
                try {
                    mediaMetadataRetriever.release();
                } catch (IOException unused) {
                }
            } catch (RuntimeException e) {
                throw new UnsupportedOperationException("Failed to read EXIF from HEIF file. Given stream is either malformed or unsupported.", e);
            }
        } finally {
        }
    }

    /* JADX WARN: Code restructure failed: missing block: B:61:0x016b, code lost:
    
        r23.e = r22.e;
     */
    /* JADX WARN: Code restructure failed: missing block: B:62:0x016f, code lost:
    
        return;
     */
    /* JADX WARN: Failed to find 'out' block for switch in B:27:0x009e. Please report as an issue. */
    /* JADX WARN: Failed to find 'out' block for switch in B:28:0x00a1. Please report as an issue. */
    /* JADX WARN: Failed to find 'out' block for switch in B:29:0x00a4. Please report as an issue. */
    /* JADX WARN: Removed duplicated region for block: B:32:0x0158 A[LOOP:0: B:9:0x0034->B:32:0x0158, LOOP_END] */
    /* JADX WARN: Removed duplicated region for block: B:33:0x015f A[SYNTHETIC] */
    /* JADX WARN: Removed duplicated region for block: B:37:0x00ac A[FALL_THROUGH] */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void e(defpackage.m5 r23, int r24, int r25) {
        /*
            Method dump skipped, instructions count: 442
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.r5.e(m5, int, int):void");
    }

    /* JADX WARN: Code restructure failed: missing block: B:157:0x00f4, code lost:
    
        if (r7 != null) goto L63;
     */
    /* JADX WARN: Removed duplicated region for block: B:171:0x01b1  */
    /* JADX WARN: Removed duplicated region for block: B:23:0x00f9 A[RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:25:0x00fa A[EXC_TOP_SPLITTER, SYNTHETIC] */
    /* JADX WARN: Removed duplicated region for block: B:36:0x0132 A[RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:37:0x0134 A[EXC_TOP_SPLITTER, SYNTHETIC] */
    /* JADX WARN: Removed duplicated region for block: B:46:0x0166 A[RETURN] */
    /* JADX WARN: Removed duplicated region for block: B:47:0x0169  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final int f(java.io.BufferedInputStream r20) {
        /*
            Method dump skipped, instructions count: 453
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.r5.f(java.io.BufferedInputStream):int");
    }

    public final void g(q5 q5Var) {
        int i;
        int i2;
        j(q5Var);
        HashMap[] hashMapArr = this.c;
        n5 n5Var = (n5) hashMapArr[1].get("MakerNote");
        if (n5Var != null) {
            q5 q5Var2 = new q5(n5Var.d);
            q5Var2.e = this.e;
            byte[] bArr = u;
            byte[] bArr2 = new byte[bArr.length];
            q5Var2.readFully(bArr2);
            q5Var2.b(0L);
            byte[] bArr3 = v;
            byte[] bArr4 = new byte[bArr3.length];
            q5Var2.readFully(bArr4);
            if (Arrays.equals(bArr2, bArr)) {
                q5Var2.b(8L);
            } else if (Arrays.equals(bArr4, bArr3)) {
                q5Var2.b(12L);
            }
            s(q5Var2, 6);
            n5 n5Var2 = (n5) hashMapArr[7].get("PreviewImageStart");
            n5 n5Var3 = (n5) hashMapArr[7].get("PreviewImageLength");
            if (n5Var2 != null && n5Var3 != null) {
                hashMapArr[5].put("JPEGInterchangeFormat", n5Var2);
                hashMapArr[5].put("JPEGInterchangeFormatLength", n5Var3);
            }
            n5 n5Var4 = (n5) hashMapArr[8].get("AspectFrame");
            if (n5Var4 != null) {
                int[] iArr = (int[]) n5Var4.g(this.e);
                if (iArr == null || iArr.length != 4) {
                    Log.w("ExifInterface", "Invalid aspect frame values. frame=" + Arrays.toString(iArr));
                    return;
                }
                int i3 = iArr[2];
                int i4 = iArr[0];
                if (i3 <= i4 || (i = iArr[3]) <= (i2 = iArr[1])) {
                    return;
                }
                int i5 = (i3 - i4) + 1;
                int i6 = (i - i2) + 1;
                if (i5 < i6) {
                    int i7 = i5 + i6;
                    i6 = i7 - i6;
                    i5 = i7 - i6;
                }
                n5 c = n5.c(i5, this.e);
                n5 c2 = n5.c(i6, this.e);
                hashMapArr[0].put("ImageWidth", c);
                hashMapArr[0].put("ImageLength", c2);
            }
        }
    }

    public final void h(m5 m5Var) {
        if (l) {
            Log.d("ExifInterface", "getPngAttributes starting with: " + m5Var);
        }
        m5Var.e = ByteOrder.BIG_ENDIAN;
        int i = m5Var.d;
        m5Var.a(w.length);
        boolean z2 = false;
        boolean z3 = false;
        while (true) {
            if (z2 && z3) {
                return;
            }
            try {
                int readInt = m5Var.readInt();
                int readInt2 = m5Var.readInt();
                int i2 = m5Var.d;
                int i3 = i2 + readInt + 4;
                int i4 = i2 - i;
                if (i4 == 16 && readInt2 != 1229472850) {
                    throw new IOException("Encountered invalid PNG file--IHDR chunk should appear as the first chunk");
                }
                if (readInt2 == 1229278788) {
                    return;
                }
                if (readInt2 == 1700284774 && !z2) {
                    this.g = i4;
                    byte[] bArr = new byte[readInt];
                    m5Var.readFully(bArr);
                    int readInt3 = m5Var.readInt();
                    CRC32 crc32 = new CRC32();
                    crc32.update(readInt2 >>> 24);
                    crc32.update(readInt2 >>> 16);
                    crc32.update(readInt2 >>> 8);
                    crc32.update(readInt2);
                    crc32.update(bArr);
                    if (((int) crc32.getValue()) != readInt3) {
                        throw new IOException("Encountered invalid CRC value for PNG-EXIF chunk.\n recorded CRC value: " + readInt3 + ", calculated CRC value: " + crc32.getValue());
                    }
                    r(bArr, 0);
                    x();
                    u(new m5(bArr));
                    z2 = true;
                } else if (readInt2 == 1767135348 && !z3) {
                    byte[] bArr2 = x;
                    if (readInt >= bArr2.length) {
                        int length = bArr2.length;
                        byte[] bArr3 = new byte[length];
                        m5Var.readFully(bArr3);
                        if (Arrays.equals(bArr3, bArr2)) {
                            int i5 = m5Var.d - i;
                            int i6 = readInt - length;
                            byte[] bArr4 = new byte[i6];
                            m5Var.readFully(bArr4);
                            this.k = new n5(i5, bArr4, 1, i6);
                            z3 = true;
                        }
                    }
                }
                m5Var.a(i3 - m5Var.d);
            } catch (EOFException e) {
                throw new IOException("Encountered corrupt PNG file.", e);
            }
        }
    }

    public final void i(m5 m5Var) {
        boolean z2 = l;
        if (z2) {
            Log.d("ExifInterface", "getRafAttributes starting with: " + m5Var);
        }
        m5Var.a(84);
        byte[] bArr = new byte[4];
        byte[] bArr2 = new byte[4];
        byte[] bArr3 = new byte[4];
        m5Var.readFully(bArr);
        m5Var.readFully(bArr2);
        m5Var.readFully(bArr3);
        int i = ByteBuffer.wrap(bArr).getInt();
        int i2 = ByteBuffer.wrap(bArr2).getInt();
        int i3 = ByteBuffer.wrap(bArr3).getInt();
        byte[] bArr4 = new byte[i2];
        m5Var.a(i - m5Var.d);
        m5Var.readFully(bArr4);
        e(new m5(bArr4), i, 5);
        m5Var.a(i3 - m5Var.d);
        m5Var.e = ByteOrder.BIG_ENDIAN;
        int readInt = m5Var.readInt();
        if (z2) {
            Log.d("ExifInterface", "numberOfDirectoryEntry: " + readInt);
        }
        for (int i4 = 0; i4 < readInt; i4++) {
            int readUnsignedShort = m5Var.readUnsignedShort();
            int readUnsignedShort2 = m5Var.readUnsignedShort();
            if (readUnsignedShort == E.a) {
                short readShort = m5Var.readShort();
                short readShort2 = m5Var.readShort();
                n5 c = n5.c(readShort, this.e);
                n5 c2 = n5.c(readShort2, this.e);
                HashMap[] hashMapArr = this.c;
                hashMapArr[0].put("ImageLength", c);
                hashMapArr[0].put("ImageWidth", c2);
                if (z2) {
                    Log.d("ExifInterface", "Updated to length: " + ((int) readShort) + ", width: " + ((int) readShort2));
                    return;
                }
                return;
            }
            m5Var.a(readUnsignedShort2);
        }
    }

    public final void j(q5 q5Var) {
        o(q5Var);
        s(q5Var, 0);
        w(q5Var, 0);
        w(q5Var, 5);
        w(q5Var, 4);
        x();
        if (this.b == 8) {
            HashMap[] hashMapArr = this.c;
            n5 n5Var = (n5) hashMapArr[1].get("MakerNote");
            if (n5Var != null) {
                q5 q5Var2 = new q5(n5Var.d);
                q5Var2.e = this.e;
                q5Var2.a(6);
                s(q5Var2, 9);
                n5 n5Var2 = (n5) hashMapArr[9].get("ColorSpace");
                if (n5Var2 != null) {
                    hashMapArr[1].put("ColorSpace", n5Var2);
                }
            }
        }
    }

    public final void k(q5 q5Var) {
        if (l) {
            Log.d("ExifInterface", "getRw2Attributes starting with: " + q5Var);
        }
        j(q5Var);
        HashMap[] hashMapArr = this.c;
        n5 n5Var = (n5) hashMapArr[0].get("JpgFromRaw");
        if (n5Var != null) {
            e(new m5(n5Var.d), (int) n5Var.c, 5);
        }
        n5 n5Var2 = (n5) hashMapArr[0].get("ISO");
        n5 n5Var3 = (n5) hashMapArr[1].get("PhotographicSensitivity");
        if (n5Var2 == null || n5Var3 != null) {
            return;
        }
        hashMapArr[1].put("PhotographicSensitivity", n5Var2);
    }

    public final void l(m5 m5Var) {
        if (l) {
            Log.d("ExifInterface", "getWebpAttributes starting with: " + m5Var);
        }
        m5Var.e = ByteOrder.LITTLE_ENDIAN;
        m5Var.a(y.length);
        int readInt = m5Var.readInt() + 8;
        byte[] bArr = z;
        m5Var.a(bArr.length);
        int length = bArr.length + 8;
        while (true) {
            try {
                byte[] bArr2 = new byte[4];
                m5Var.readFully(bArr2);
                int readInt2 = m5Var.readInt();
                int i = length + 8;
                if (Arrays.equals(A, bArr2)) {
                    byte[] bArr3 = new byte[readInt2];
                    m5Var.readFully(bArr3);
                    byte[] bArr4 = M;
                    if (zi.q(bArr3, bArr4)) {
                        bArr3 = Arrays.copyOfRange(bArr3, bArr4.length, readInt2);
                    }
                    this.g = i;
                    r(bArr3, 0);
                    u(new m5(bArr3));
                    return;
                }
                if (readInt2 % 2 == 1) {
                    readInt2++;
                }
                length = i + readInt2;
                if (length == readInt) {
                    return;
                }
                if (length > readInt) {
                    throw new IOException("Encountered WebP file with invalid chunk size");
                }
                m5Var.a(readInt2);
            } catch (EOFException e) {
                throw new IOException("Encountered corrupt WebP file.", e);
            }
        }
    }

    public final void m(m5 m5Var, HashMap hashMap) {
        n5 n5Var = (n5) hashMap.get("JPEGInterchangeFormat");
        n5 n5Var2 = (n5) hashMap.get("JPEGInterchangeFormatLength");
        if (n5Var == null || n5Var2 == null) {
            return;
        }
        int e = n5Var.e(this.e);
        int e2 = n5Var2.e(this.e);
        if (this.b == 7) {
            e += this.h;
        }
        if (e > 0 && e2 > 0 && this.a == null) {
            m5Var.a(e);
            m5Var.readFully(new byte[e2]);
        }
        if (l) {
            Log.d("ExifInterface", "Setting thumbnail attributes with offset: " + e + ", length: " + e2);
        }
    }

    public final boolean n(HashMap hashMap) {
        n5 n5Var = (n5) hashMap.get("ImageLength");
        n5 n5Var2 = (n5) hashMap.get("ImageWidth");
        if (n5Var == null || n5Var2 == null) {
            return false;
        }
        return n5Var.e(this.e) <= 512 && n5Var2.e(this.e) <= 512;
    }

    public final void o(q5 q5Var) {
        ByteOrder q2 = q(q5Var);
        this.e = q2;
        q5Var.e = q2;
        int readUnsignedShort = q5Var.readUnsignedShort();
        int i = this.b;
        if (i != 7 && i != 10 && readUnsignedShort != 42) {
            o.g("Invalid start code: ", Integer.toHexString(readUnsignedShort));
            return;
        }
        int readInt = q5Var.readInt();
        if (readInt < 8) {
            throw new IOException("Invalid first Ifd offset: " + readInt);
        }
        int i2 = readInt - 8;
        if (i2 > 0) {
            q5Var.a(i2);
        }
    }

    public final void p() {
        int i = 0;
        while (true) {
            HashMap[] hashMapArr = this.c;
            if (i >= hashMapArr.length) {
                return;
            }
            Log.d("ExifInterface", "The size of tag group[" + i + "]: " + hashMapArr[i].size());
            for (Map.Entry entry : hashMapArr[i].entrySet()) {
                n5 n5Var = (n5) entry.getValue();
                Log.d("ExifInterface", "tagName: " + ((String) entry.getKey()) + ", tagType: " + n5Var.toString() + ", tagValue: '" + n5Var.f(this.e) + "'");
            }
            i++;
        }
    }

    public final void r(byte[] bArr, int i) {
        q5 q5Var = new q5(bArr);
        o(q5Var);
        s(q5Var, i);
    }

    /* JADX WARN: Removed duplicated region for block: B:23:0x014f  */
    /* JADX WARN: Removed duplicated region for block: B:26:0x0158  */
    /* JADX WARN: Removed duplicated region for block: B:58:0x0239  */
    /* JADX WARN: Removed duplicated region for block: B:74:0x0299  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public final void s(defpackage.q5 r30, int r31) {
        /*
            Method dump skipped, instructions count: 948
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: defpackage.r5.s(q5, int):void");
    }

    public final void t(int i, String str, String str2) {
        HashMap[] hashMapArr = this.c;
        if (hashMapArr[i].isEmpty() || hashMapArr[i].get(str) == null) {
            return;
        }
        HashMap hashMap = hashMapArr[i];
        hashMap.put(str2, (n5) hashMap.get(str));
        hashMapArr[i].remove(str);
    }

    public final void u(m5 m5Var) {
        n5 n5Var;
        int e;
        HashMap hashMap = this.c[4];
        n5 n5Var2 = (n5) hashMap.get("Compression");
        if (n5Var2 == null) {
            m(m5Var, hashMap);
            return;
        }
        int e2 = n5Var2.e(this.e);
        if (e2 != 1) {
            if (e2 == 6) {
                m(m5Var, hashMap);
                return;
            } else if (e2 != 7) {
                return;
            }
        }
        n5 n5Var3 = (n5) hashMap.get("BitsPerSample");
        if (n5Var3 != null) {
            int[] iArr = (int[]) n5Var3.g(this.e);
            int[] iArr2 = m;
            if (Arrays.equals(iArr2, iArr) || (this.b == 3 && (n5Var = (n5) hashMap.get("PhotometricInterpretation")) != null && (((e = n5Var.e(this.e)) == 1 && Arrays.equals(iArr, n)) || (e == 6 && Arrays.equals(iArr, iArr2))))) {
                n5 n5Var4 = (n5) hashMap.get("StripOffsets");
                n5 n5Var5 = (n5) hashMap.get("StripByteCounts");
                if (n5Var4 == null || n5Var5 == null) {
                    return;
                }
                long[] e3 = zi.e(n5Var4.g(this.e));
                long[] e4 = zi.e(n5Var5.g(this.e));
                if (e3 == null || e3.length == 0) {
                    Log.w("ExifInterface", "stripOffsets should not be null or have zero length.");
                    return;
                }
                if (e4 == null || e4.length == 0) {
                    Log.w("ExifInterface", "stripByteCounts should not be null or have zero length.");
                    return;
                }
                if (e3.length != e4.length) {
                    Log.w("ExifInterface", "stripOffsets and stripByteCounts should have same length.");
                    return;
                }
                long j = 0;
                for (long j2 : e4) {
                    j += j2;
                }
                byte[] bArr = new byte[(int) j];
                this.f = true;
                int i = 0;
                int i2 = 0;
                for (int i3 = 0; i3 < e3.length; i3++) {
                    int i4 = (int) e3[i3];
                    int i5 = (int) e4[i3];
                    if (i3 < e3.length - 1 && i4 + i5 != e3[i3 + 1]) {
                        this.f = false;
                    }
                    int i6 = i4 - i;
                    if (i6 < 0) {
                        Log.d("ExifInterface", "Invalid strip offset value");
                        return;
                    }
                    try {
                        m5Var.a(i6);
                        int i7 = i + i6;
                        byte[] bArr2 = new byte[i5];
                        try {
                            m5Var.readFully(bArr2);
                            i = i7 + i5;
                            System.arraycopy(bArr2, 0, bArr, i2, i5);
                            i2 += i5;
                        } catch (EOFException unused) {
                            Log.d("ExifInterface", "Failed to read " + i5 + " bytes.");
                            return;
                        }
                    } catch (EOFException unused2) {
                        Log.d("ExifInterface", "Failed to skip " + i6 + " bytes.");
                        return;
                    }
                }
                if (this.f) {
                    long j3 = e3[0];
                    return;
                }
                return;
            }
        }
        if (l) {
            Log.d("ExifInterface", "Unsupported data type value");
        }
    }

    public final void v(int i, int i2) {
        HashMap[] hashMapArr = this.c;
        boolean isEmpty = hashMapArr[i].isEmpty();
        boolean z2 = l;
        if (isEmpty || hashMapArr[i2].isEmpty()) {
            if (z2) {
                Log.d("ExifInterface", "Cannot perform swap since only one image data exists");
                return;
            }
            return;
        }
        n5 n5Var = (n5) hashMapArr[i].get("ImageLength");
        n5 n5Var2 = (n5) hashMapArr[i].get("ImageWidth");
        n5 n5Var3 = (n5) hashMapArr[i2].get("ImageLength");
        n5 n5Var4 = (n5) hashMapArr[i2].get("ImageWidth");
        if (n5Var == null || n5Var2 == null) {
            if (z2) {
                Log.d("ExifInterface", "First image does not contain valid size information");
                return;
            }
            return;
        }
        if (n5Var3 == null || n5Var4 == null) {
            if (z2) {
                Log.d("ExifInterface", "Second image does not contain valid size information");
                return;
            }
            return;
        }
        int e = n5Var.e(this.e);
        int e2 = n5Var2.e(this.e);
        int e3 = n5Var3.e(this.e);
        int e4 = n5Var4.e(this.e);
        if (e >= e3 || e2 >= e4) {
            return;
        }
        HashMap hashMap = hashMapArr[i];
        hashMapArr[i] = hashMapArr[i2];
        hashMapArr[i2] = hashMap;
    }

    public final void w(q5 q5Var, int i) {
        n5 c;
        n5 c2;
        HashMap[] hashMapArr = this.c;
        n5 n5Var = (n5) hashMapArr[i].get("DefaultCropSize");
        n5 n5Var2 = (n5) hashMapArr[i].get("SensorTopBorder");
        n5 n5Var3 = (n5) hashMapArr[i].get("SensorLeftBorder");
        n5 n5Var4 = (n5) hashMapArr[i].get("SensorBottomBorder");
        n5 n5Var5 = (n5) hashMapArr[i].get("SensorRightBorder");
        if (n5Var != null) {
            int i2 = n5Var.a;
            ByteOrder byteOrder = this.e;
            if (i2 == 5) {
                p5[] p5VarArr = (p5[]) n5Var.g(byteOrder);
                if (p5VarArr == null || p5VarArr.length != 2) {
                    Log.w("ExifInterface", "Invalid crop size values. cropSize=" + Arrays.toString(p5VarArr));
                    return;
                }
                c = n5.b(p5VarArr[0], this.e);
                c2 = n5.b(p5VarArr[1], this.e);
            } else {
                int[] iArr = (int[]) n5Var.g(byteOrder);
                if (iArr == null || iArr.length != 2) {
                    Log.w("ExifInterface", "Invalid crop size values. cropSize=" + Arrays.toString(iArr));
                    return;
                }
                c = n5.c(iArr[0], this.e);
                c2 = n5.c(iArr[1], this.e);
            }
            hashMapArr[i].put("ImageWidth", c);
            hashMapArr[i].put("ImageLength", c2);
            return;
        }
        if (n5Var2 != null && n5Var3 != null && n5Var4 != null && n5Var5 != null) {
            int e = n5Var2.e(this.e);
            int e2 = n5Var4.e(this.e);
            int e3 = n5Var5.e(this.e);
            int e4 = n5Var3.e(this.e);
            if (e2 <= e || e3 <= e4) {
                return;
            }
            n5 c3 = n5.c(e2 - e, this.e);
            n5 c4 = n5.c(e3 - e4, this.e);
            hashMapArr[i].put("ImageLength", c3);
            hashMapArr[i].put("ImageWidth", c4);
            return;
        }
        n5 n5Var6 = (n5) hashMapArr[i].get("ImageLength");
        n5 n5Var7 = (n5) hashMapArr[i].get("ImageWidth");
        if (n5Var6 == null || n5Var7 == null) {
            n5 n5Var8 = (n5) hashMapArr[i].get("JPEGInterchangeFormat");
            n5 n5Var9 = (n5) hashMapArr[i].get("JPEGInterchangeFormatLength");
            if (n5Var8 == null || n5Var9 == null) {
                return;
            }
            int e5 = n5Var8.e(this.e);
            int e6 = n5Var8.e(this.e);
            q5Var.b(e5);
            byte[] bArr = new byte[e6];
            q5Var.readFully(bArr);
            e(new m5(bArr), e5, i);
        }
    }

    public final void x() {
        v(0, 5);
        v(0, 4);
        v(5, 4);
        HashMap[] hashMapArr = this.c;
        n5 n5Var = (n5) hashMapArr[1].get("PixelXDimension");
        n5 n5Var2 = (n5) hashMapArr[1].get("PixelYDimension");
        if (n5Var != null && n5Var2 != null) {
            hashMapArr[0].put("ImageWidth", n5Var);
            hashMapArr[0].put("ImageLength", n5Var2);
        }
        if (hashMapArr[4].isEmpty() && n(hashMapArr[5])) {
            hashMapArr[4] = hashMapArr[5];
            hashMapArr[5] = new HashMap();
        }
        if (!n(hashMapArr[4])) {
            Log.d("ExifInterface", "No image meets the size requirements of a thumbnail image.");
        }
        t(0, "ThumbnailOrientation", "Orientation");
        t(0, "ThumbnailImageLength", "ImageLength");
        t(0, "ThumbnailImageWidth", "ImageWidth");
        t(5, "ThumbnailOrientation", "Orientation");
        t(5, "ThumbnailImageLength", "ImageLength");
        t(5, "ThumbnailImageWidth", "ImageWidth");
        t(4, "Orientation", "ThumbnailOrientation");
        t(4, "ImageLength", "ThumbnailImageLength");
        t(4, "ImageWidth", "ThumbnailImageWidth");
    }
}
