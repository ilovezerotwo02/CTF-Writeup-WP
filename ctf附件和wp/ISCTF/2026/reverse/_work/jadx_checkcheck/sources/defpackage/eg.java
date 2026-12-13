package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class eg extends dg {
    public static boolean o(CharSequence charSequence) {
        charSequence.getClass();
        for (int i = 0; i < charSequence.length(); i++) {
            char charAt = charSequence.charAt(i);
            if (!Character.isWhitespace(charAt) && !Character.isSpaceChar(charAt)) {
                return false;
            }
        }
        return true;
    }

    public static String p(String str, String str2) {
        int indexOf = str.indexOf(str2, 0);
        return indexOf == -1 ? str : str.substring(str2.length() + indexOf, str.length());
    }
}
