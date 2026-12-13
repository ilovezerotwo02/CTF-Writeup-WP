package androidx.compose.ui.unit;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public final class TextUnitType {
    public final long type;
    public static final Companion Companion = new Companion(null);
    public static final long Unspecified = m451constructorimpl(0);
    public static final long Sp = m451constructorimpl(4294967296L);
    public static final long Em = m451constructorimpl(8589934592L);

    /* renamed from: box-impl, reason: not valid java name */
    public static final /* synthetic */ TextUnitType m450boximpl(long j) {
        return new TextUnitType(j);
    }

    /* renamed from: constructor-impl, reason: not valid java name */
    public static long m451constructorimpl(long j) {
        return j;
    }

    /* renamed from: equals-impl, reason: not valid java name */
    public static boolean m452equalsimpl(long j, Object obj) {
        return (obj instanceof TextUnitType) && j == ((TextUnitType) obj).m456unboximpl();
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m453equalsimpl0(long j, long j2) {
        return j == j2;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m454hashCodeimpl(long j) {
        return Long.hashCode(j);
    }

    public boolean equals(Object obj) {
        return m452equalsimpl(this.type, obj);
    }

    public int hashCode() {
        return m454hashCodeimpl(this.type);
    }

    /* renamed from: unbox-impl, reason: not valid java name */
    public final /* synthetic */ long m456unboximpl() {
        return this.type;
    }

    public /* synthetic */ TextUnitType(long j) {
        this.type = j;
    }

    public String toString() {
        return m455toStringimpl(this.type);
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m455toStringimpl(long j) {
        return m453equalsimpl0(j, Unspecified) ? "Unspecified" : m453equalsimpl0(j, Sp) ? "Sp" : m453equalsimpl0(j, Em) ? "Em" : "Invalid";
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-UIouoOA, reason: not valid java name */
        public final long m459getUnspecifiedUIouoOA() {
            return TextUnitType.Unspecified;
        }

        /* renamed from: getSp-UIouoOA, reason: not valid java name */
        public final long m458getSpUIouoOA() {
            return TextUnitType.Sp;
        }

        /* renamed from: getEm-UIouoOA, reason: not valid java name */
        public final long m457getEmUIouoOA() {
            return TextUnitType.Em;
        }
    }
}
