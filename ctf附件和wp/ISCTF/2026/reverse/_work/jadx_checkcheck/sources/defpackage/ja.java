package defpackage;

import android.view.KeyCharacterMap;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ja {
    public int a;

    public ja() {
        this.a = 0;
    }

    public Character a(int i) {
        char c = (char) i;
        int i2 = Integer.MIN_VALUE & i;
        int i3 = this.a;
        if (i2 != 0) {
            int i4 = i & Integer.MAX_VALUE;
            if (i3 != 0) {
                this.a = KeyCharacterMap.getDeadChar(i3, i4);
            } else {
                this.a = i4;
            }
        } else if (i3 != 0) {
            int deadChar = KeyCharacterMap.getDeadChar(i3, i);
            if (deadChar > 0) {
                c = (char) deadChar;
            }
            this.a = 0;
        }
        return Character.valueOf(c);
    }

    public ja(int i) {
        this.a = i;
    }
}
