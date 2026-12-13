package cn.blueshark.dial;

import android.content.Context;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.security.KeyFactory;
import java.security.MessageDigest;
import java.security.PrivateKey;
import java.security.spec.MGF1ParameterSpec;
import java.security.spec.PKCS8EncodedKeySpec;
import java.util.Arrays;
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.OAEPParameterSpec;
import javax.crypto.spec.PSource;
import javax.crypto.spec.SecretKeySpec;

/* loaded from: classes.dex */
public final class Host {
    static Context context;
    static byte[] diagnostic;

    static byte[] hex(String str) {
        if ((str.length() & 1) != 0) {
            throw new IllegalArgumentException();
        }
        int length = str.length() / 2;
        byte[] bArr = new byte[length];
        for (int i = 0; i < length; i++) {
            int i2 = i * 2;
            bArr[i] = (byte) Integer.parseInt(str.substring(i2, i2 + 2), 16);
        }
        return bArr;
    }

    static byte[] read(String str) throws Exception {
        InputStream open = context.getAssets().open(str);
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            try {
                byte[] bArr = new byte[4096];
                while (true) {
                    int read = open.read(bArr);
                    if (read == -1) {
                        break;
                    }
                    byteArrayOutputStream.write(bArr, 0, read);
                }
                byte[] byteArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                if (open != null) {
                    open.close();
                }
                return byteArray;
            } finally {
            }
        } catch (Throwable th) {
            if (open != null) {
                try {
                    open.close();
                } catch (Throwable th2) {
                    th.addSuppressed(th2);
                }
            }
            throw th;
        }
    }

    static byte[] sha(byte[]... bArr) throws Exception {
        MessageDigest messageDigest = MessageDigest.getInstance("SHA-256");
        for (byte[] bArr2 : bArr) {
            messageDigest.update(bArr2);
        }
        return messageDigest.digest();
    }

    public static String patchContext(String str, String str2, String str3, String str4) {
        try {
            byte[] hex = hex(str);
            byte[] hex2 = hex(str2);
            byte[] hex3 = hex(str3);
            byte[] hex4 = hex(str4);
            if (hex2.length == 16 && hex3.length == 32 && hex4.length == 32) {
                return Integrity.hex(sha("D6PATCH\u0000".getBytes("US-ASCII"), hex4, sha(hex), hex2, hex3));
            }
            throw new IllegalArgumentException();
        } catch (Exception unused) {
            return "invalid context";
        }
    }

    public static String open(String str, String str2, String str3, String str4, String str5, String str6, String str7, String str8) {
        try {
            byte[] hex = hex(str);
            byte[] hex2 = hex(str2);
            byte[] hex3 = hex(str3);
            byte[] hex4 = hex(str4);
            byte[] hex5 = hex(str5);
            byte[] hex6 = hex(str6);
            byte[] hex7 = hex(str7);
            byte[] hex8 = hex(str8);
            if (hex2.length != 16 || hex3.length != 32 || hex4.length != 16 || hex5.length != 8 || hex6.length != 32 || hex8.length != 32) {
                throw new IllegalArgumentException();
            }
            ByteBuffer order = ByteBuffer.wrap(hex7).order(ByteOrder.LITTLE_ENDIAN);
            byte[] bArr = new byte[4];
            order.get(bArr);
            if (!Arrays.equals(bArr, new byte[]{68, 54, 79, 49})) {
                throw new IllegalArgumentException();
            }
            byte[] bArr2 = new byte[order.getShort() & 65535];
            order.get(bArr2);
            byte[] bArr3 = new byte[12];
            order.get(bArr3);
            int i = 65535 & order.getShort();
            if (i != order.remaining()) {
                throw new IllegalArgumentException();
            }
            byte[] bArr4 = new byte[i];
            order.get(bArr4);
            PrivateKey generatePrivate = KeyFactory.getInstance("RSA").generatePrivate(new PKCS8EncodedKeySpec(hex));
            Cipher cipher = Cipher.getInstance("RSA/ECB/OAEPPadding");
            cipher.init(2, generatePrivate, new OAEPParameterSpec("SHA-256", "MGF1", MGF1ParameterSpec.SHA256, PSource.PSpecified.DEFAULT));
            byte[] doFinal = cipher.doFinal(bArr2);
            byte[] sha = sha(diagnostic);
            byte[] gate = Bridge.gate(hex2, hex3, hex6, hex4, hex8);
            byte[] sha2 = sha("DIAL6-OUTER\u0000".getBytes("US-ASCII"), doFinal, hex2, hex3, sha, hex6, gate, hex8);
            Cipher cipher2 = Cipher.getInstance("AES/GCM/NoPadding");
            cipher2.init(2, new SecretKeySpec(sha2, "AES"), new GCMParameterSpec(128, bArr3));
            cipher2.updateAAD("D6ENV\u0000".getBytes("US-ASCII"));
            cipher2.updateAAD(hex4);
            cipher2.updateAAD(hex5);
            cipher2.updateAAD(sha);
            byte[] doFinal2 = cipher2.doFinal(bArr4);
            Arrays.fill(doFinal, (byte) 0);
            Arrays.fill(gate, (byte) 0);
            Arrays.fill(sha2, (byte) 0);
            return new String(doFinal2, "UTF-8");
        } catch (Exception unused) {
            return "record rejected";
        }
    }
}
