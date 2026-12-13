package androidx.compose.ui.unit;

import androidx.compose.ui.unit.TextUnitType;
import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class TextUnit {
    public static final Companion Companion = new Companion(null);
    public static final TextUnitType[] TextUnitTypes;
    public static final long Unspecified;

    /* renamed from: constructor-impl, reason: not valid java name */
    public static long m441constructorimpl(long j) {
        return j;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m442equalsimpl0(long j, long j2) {
        return j == j2;
    }

    /* renamed from: getRawType-impl, reason: not valid java name */
    public static final long m443getRawTypeimpl(long j) {
        return j & 1095216660480L;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m446hashCodeimpl(long j) {
        return Long.hashCode(j);
    }

    /* renamed from: getValue-impl, reason: not valid java name */
    public static final float m445getValueimpl(long j) {
        return Float.intBitsToFloat((int) (j & 4294967295L));
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m447toStringimpl(long j) {
        long m444getTypeUIouoOA = m444getTypeUIouoOA(j);
        TextUnitType.Companion companion = TextUnitType.Companion;
        if (TextUnitType.m453equalsimpl0(m444getTypeUIouoOA, companion.m459getUnspecifiedUIouoOA())) {
            return "Unspecified";
        }
        if (TextUnitType.m453equalsimpl0(m444getTypeUIouoOA, companion.m458getSpUIouoOA())) {
            return m445getValueimpl(j) + ".sp";
        }
        if (!TextUnitType.m453equalsimpl0(m444getTypeUIouoOA, companion.m457getEmUIouoOA())) {
            return "Invalid";
        }
        return m445getValueimpl(j) + ".em";
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-XSAIIZE, reason: not valid java name */
        public final long m448getUnspecifiedXSAIIZE() {
            return TextUnit.Unspecified;
        }
    }

    static {
        TextUnitType.Companion companion = TextUnitType.Companion;
        TextUnitTypes = new TextUnitType[]{TextUnitType.m450boximpl(companion.m459getUnspecifiedUIouoOA()), TextUnitType.m450boximpl(companion.m458getSpUIouoOA()), TextUnitType.m450boximpl(companion.m457getEmUIouoOA())};
        Unspecified = TextUnitKt.pack(0L, Float.NaN);
    }

    /* renamed from: getType-UIouoOA, reason: not valid java name */
    public static final long m444getTypeUIouoOA(long j) {
        return TextUnitTypes[(int) (m443getRawTypeimpl(j) >>> 32)].m456unboximpl();
    }
}
