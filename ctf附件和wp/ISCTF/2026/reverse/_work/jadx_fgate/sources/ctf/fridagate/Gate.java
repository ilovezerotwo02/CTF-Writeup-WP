package ctf.fridagate;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

/* loaded from: classes2.dex */
public final class Gate {
    private static final int DIGEST_XOR = 92;
    private static final int INPUT_SIZE = 24;
    private static final int ROLLING_XOR = 167;
    private static final byte[] ENCODED_DIGEST = {91, -91, -125, -75, 65, -93, 13, 22, 48, -4, 110, 76, -27, 56, 113, 60, 100, 1, 0, 31, 39, 123, 98, -104, 7, 106, 59, 18, 15, 69, 78, -116};
    private static final int[] ROUTE_MASK = {49, 114, 25, 77, 38, 91, 99};

    private Gate() {
    }

    public static boolean verify(String str) {
        byte[] bArr = null;
        int i = 49;
        int i2 = 0;
        int i3 = 324508639;
        while (true) {
            switch (i) {
                case 25:
                    if (hasEnvelope(bArr)) {
                        i = 38;
                        break;
                    } else {
                        i = 77;
                        break;
                    }
                case 38:
                    if (asciiGate(bArr)) {
                        i = 91;
                        break;
                    } else {
                        i = 77;
                        break;
                    }
                case 49:
                    i3 = stir(i3, 23);
                    if (str == null) {
                        i = 77;
                        break;
                    } else {
                        bArr = str.getBytes(StandardCharsets.UTF_8);
                        i = opaqueEven(str.length() ^ 85) ? 114 : 25;
                        break;
                    }
                case 77:
                    int i4 = (i3 ^ ((i3 << 7) | (i3 >>> 25))) + ((i2 ^ 45) * 257);
                    if (i2 != 1 || !opaqueAlwaysTrue(i4)) {
                        return false;
                    }
                    return true;
                case 91:
                    if (opaqueAlwaysTrue(i3)) {
                        i = rollingCheck(bArr) ? 99 : 77;
                        break;
                    } else {
                        i = 114;
                        break;
                    }
                case 99:
                    i2 = digestMatches(bArr) ? 1 : 0;
                    i = 77;
                    break;
                case 114:
                    if (str.length() == 25 && bArr.length == 25) {
                        i = 25;
                        break;
                    } else {
                        i = 77;
                        break;
                    }
                    break;
                default:
                    return false;
            }
        }
    }

    private static boolean hasEnvelope(byte[] b) {
        int diff = 0 | (b[0] ^ 73);
        if ((diff | (b[1] ^ 83) | (b[2] ^ 67) | (b[3] ^ 84) | (b[4] ^ 70) | (b[5] ^ 123)) != 0) {
            return false;
        }
        return true;
    }

    private static boolean asciiGate(byte[] b) {
        int acc = 0;
        for (byte b2 : b) {
            int v = b2 & 255;
            acc = acc | ((v - 32) >>> 31) | ((126 - v) >>> 31);
        }
        return acc == 0;
    }

    private static boolean rollingCheck(byte[] b) {
        int cursor = 5;
        int value = 55;
        int phase = 17;
        int guard = 38177486;
        while (true) {
            switch (phase) {
                case 17:
                    if (cursor < b.length - 1) {
                        phase = 34;
                        break;
                    } else {
                        phase = 68;
                        break;
                    }
                case 34:
                    value = ((value << 3) | (value >>> 5)) & 255;
                    phase = 51;
                    break;
                case 51:
                    value = ((cursor * 7) + (value ^ (b[cursor] & 255))) & 255;
                    guard = stir(guard, value + cursor);
                    cursor++;
                    phase = opaqueEven(guard) ? 17 : 85;
                    break;
                case 68:
                    return (value ^ ROLLING_XOR) == 112;
                case 85:
                    value ^= 165;
                    phase = 17;
                    break;
                default:
                    return false;
            }
        }
    }

    private static boolean digestMatches(byte[] input) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] actual = digest.digest(input);
            byte[] expected = decodeDigest();
            return MessageDigest.isEqual(expected, actual);
        } catch (Exception e) {
            return false;
        }
    }

    private static byte[] decodeDigest() {
        byte[] decoded = new byte[ENCODED_DIGEST.length];
        for (int i = 0; i < ENCODED_DIGEST.length; i++) {
            decoded[i] = (byte) ((ENCODED_DIGEST[i] & 255) ^ DIGEST_XOR);
        }
        return decoded;
    }

    private static int stir(int x, int y) {
        int z = Integer.rotateLeft((73244475 * y) ^ x, 9) + 2135587861;
        return (z >>> 16) ^ z;
    }

    private static boolean opaqueEven(int x) {
        int v = (x * x) + x;
        return (v & 1) == 0;
    }

    private static boolean opaqueAlwaysTrue(int x) {
        return (x ^ x) + 1 == 1;
    }

    public static int challengeVersion() {
        return ((ROUTE_MASK[0] ^ ROUTE_MASK[1]) ^ ROUTE_MASK[2]) + (ROUTE_MASK[3] & 15);
    }
}
