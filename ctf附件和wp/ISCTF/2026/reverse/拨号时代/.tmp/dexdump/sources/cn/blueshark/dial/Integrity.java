package cn.blueshark.dial;

import android.content.Context;
import android.content.pm.ApplicationInfo;
import java.io.DataInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.security.MessageDigest;
import java.util.zip.ZipFile;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/* loaded from: classes.dex */
final class Integrity {
    Integrity() {
    }

    static boolean check(Context context) throws Exception {
        if (!checkApk(context.getApplicationInfo().sourceDir)) {
            return false;
        }
        ApplicationInfo applicationInfo = context.getApplicationInfo();
        ZipFile zipFile = new ZipFile(applicationInfo.sourceDir);
        try {
            String hex = hex(digest(zipFile.getInputStream(zipFile.getEntry("lib/arm64-v8a/libdial.so"))));
            File file = new File(applicationInfo.nativeLibraryDir, "libdial.so");
            if (!file.exists()) {
                zipFile.close();
                return false;
            }
            boolean equals = hex(digest(new FileInputStream(file))).equals(hex);
            zipFile.close();
            return equals;
        } catch (Throwable th) {
            try {
                zipFile.close();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    static boolean checkApk(String str) throws Exception {
        ZipFile zipFile = new ZipFile(str);
        try {
            if (!hex(digest(zipFile.getInputStream(zipFile.getEntry("assets/backup_session.bin")))).equals("a5cfe688a72df04be3654c9238da4302257c75697a009a9770faff0788d1be11")) {
                zipFile.close();
                return false;
            }
            if (!hex(digest(zipFile.getInputStream(zipFile.getEntry("assets/diagnostic_trace.bin")))).equals("bae7333239ad981cb69f04ee5b617df613276d78d9a0ace971e5656d1f8984cc")) {
                zipFile.close();
                return false;
            }
            if (!hex(digest(zipFile.getInputStream(zipFile.getEntry("assets/dsp_handler.bin")))).equals("3c12a4a106d1161bd9def96c9e14d7722d6073806638c3022e02d926dd2aca30")) {
                zipFile.close();
                return false;
            }
            if (!hex(digest(zipFile.getInputStream(zipFile.getEntry("lib/arm64-v8a/libdial.so")))).equals("20dd4c666b1ff41ac48e3341c30f1dc37b3fe87fc9f1a6ef4ac593130c26dbf7")) {
                zipFile.close();
                return false;
            }
            byte[] digest = digest(zipFile.getInputStream(zipFile.getEntry("classes.dex")));
            byte[] bArr = new byte[32];
            DataInputStream dataInputStream = new DataInputStream(zipFile.getInputStream(zipFile.getEntry("assets/classes.sig")));
            try {
                dataInputStream.readFully(bArr);
                if (dataInputStream.read() != -1) {
                    dataInputStream.close();
                    zipFile.close();
                    return false;
                }
                dataInputStream.close();
                byte[] gate = Bridge.gate(new byte[16], new byte[32], new byte[32], new byte[16], new byte[32]);
                Mac mac = Mac.getInstance("HmacSHA256");
                mac.init(new SecretKeySpec(gate, "HmacSHA256"));
                mac.update("D6CODE".getBytes("US-ASCII"));
                boolean isEqual = MessageDigest.isEqual(bArr, mac.doFinal(digest));
                if (isEqual) {
                    Bridge.arm(gate);
                }
                zipFile.close();
                return isEqual;
            } finally {
            }
        } catch (Throwable th) {
            try {
                zipFile.close();
            } catch (Throwable th2) {
                th.addSuppressed(th2);
            }
            throw th;
        }
    }

    static byte[] digest(InputStream inputStream) throws Exception {
        MessageDigest messageDigest = MessageDigest.getInstance("SHA-256");
        byte[] bArr = new byte[4096];
        while (true) {
            int read = inputStream.read(bArr);
            if (read == -1) {
                return messageDigest.digest();
            }
            messageDigest.update(bArr, 0, read);
        }
    }

    static String hex(byte[] bArr) {
        StringBuilder sb = new StringBuilder();
        for (byte b : bArr) {
            sb.append(String.format("%02x", Integer.valueOf(b & 255)));
        }
        return sb.toString();
    }
}
