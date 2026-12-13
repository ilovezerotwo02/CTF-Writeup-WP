package defpackage;

import java.util.List;
import kotlin.collections.a;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class ri {
    public final List a;

    public ri(List list) {
        this.a = list;
    }

    public final boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (obj == null || !ri.class.equals(obj.getClass())) {
            return false;
        }
        return this.a.equals(((ri) obj).a);
    }

    public final int hashCode() {
        return this.a.hashCode();
    }

    public final String toString() {
        return a.I(this.a, "WindowLayoutInfo{ DisplayFeatures[", "] }", null, 56);
    }
}
