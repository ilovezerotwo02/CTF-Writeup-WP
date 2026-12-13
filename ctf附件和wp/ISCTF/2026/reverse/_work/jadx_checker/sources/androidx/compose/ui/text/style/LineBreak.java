package androidx.compose.ui.text.style;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class LineBreak {
    public static final Companion Companion = new Companion(null);
    public static final int Heading;
    public static final int Paragraph;
    public static final int Simple;
    public static final int Unspecified;

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m384constructorimpl(int i) {
        return i;
    }

    /* renamed from: equals-impl0, reason: not valid java name */
    public static final boolean m385equalsimpl0(int i, int i2) {
        return i == i2;
    }

    /* renamed from: hashCode-impl, reason: not valid java name */
    public static int m389hashCodeimpl(int i) {
        return Integer.hashCode(i);
    }

    /* renamed from: getStrategy-fcGXIks, reason: not valid java name */
    public static final int m386getStrategyfcGXIks(int i) {
        int unpackByte1;
        unpackByte1 = LineBreak_androidKt.unpackByte1(i);
        return Strategy.m392constructorimpl(unpackByte1);
    }

    /* renamed from: getStrictness-usljTpc, reason: not valid java name */
    public static final int m387getStrictnessusljTpc(int i) {
        int unpackByte2;
        unpackByte2 = LineBreak_androidKt.unpackByte2(i);
        return Strictness.m398constructorimpl(unpackByte2);
    }

    /* renamed from: getWordBreak-jp8hJ3c, reason: not valid java name */
    public static final int m388getWordBreakjp8hJ3c(int i) {
        int unpackByte3;
        unpackByte3 = LineBreak_androidKt.unpackByte3(i);
        return WordBreak.m404constructorimpl(unpackByte3);
    }

    /* renamed from: toString-impl, reason: not valid java name */
    public static String m390toStringimpl(int i) {
        return "LineBreak(strategy=" + ((Object) Strategy.m394toStringimpl(m386getStrategyfcGXIks(i))) + ", strictness=" + ((Object) Strictness.m400toStringimpl(m387getStrictnessusljTpc(i))) + ", wordBreak=" + ((Object) WordBreak.m406toStringimpl(m388getWordBreakjp8hJ3c(i))) + ')';
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getUnspecified-rAG3T2k, reason: not valid java name */
        public final int m391getUnspecifiedrAG3T2k() {
            return LineBreak.Unspecified;
        }
    }

    static {
        int packBytes;
        int packBytes2;
        int packBytes3;
        Strategy.Companion companion = Strategy.Companion;
        int m397getSimplefcGXIks = companion.m397getSimplefcGXIks();
        Strictness.Companion companion2 = Strictness.Companion;
        int m402getNormalusljTpc = companion2.m402getNormalusljTpc();
        WordBreak.Companion companion3 = WordBreak.Companion;
        packBytes = LineBreak_androidKt.packBytes(m397getSimplefcGXIks, m402getNormalusljTpc, companion3.m407getDefaultjp8hJ3c());
        Simple = m384constructorimpl(packBytes);
        packBytes2 = LineBreak_androidKt.packBytes(companion.m395getBalancedfcGXIks(), companion2.m401getLooseusljTpc(), companion3.m408getPhrasejp8hJ3c());
        Heading = m384constructorimpl(packBytes2);
        packBytes3 = LineBreak_androidKt.packBytes(companion.m396getHighQualityfcGXIks(), companion2.m403getStrictusljTpc(), companion3.m407getDefaultjp8hJ3c());
        Paragraph = m384constructorimpl(packBytes3);
        Unspecified = m384constructorimpl(0);
    }

    public static final class Strategy {
        public static final Companion Companion = new Companion(null);
        public static final int Simple = m392constructorimpl(1);
        public static final int HighQuality = m392constructorimpl(2);
        public static final int Balanced = m392constructorimpl(3);
        public static final int Unspecified = m392constructorimpl(0);

        /* renamed from: constructor-impl, reason: not valid java name */
        public static int m392constructorimpl(int i) {
            return i;
        }

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m393equalsimpl0(int i, int i2) {
            return i == i2;
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getSimple-fcGXIks, reason: not valid java name */
            public final int m397getSimplefcGXIks() {
                return Strategy.Simple;
            }

            /* renamed from: getHighQuality-fcGXIks, reason: not valid java name */
            public final int m396getHighQualityfcGXIks() {
                return Strategy.HighQuality;
            }

            /* renamed from: getBalanced-fcGXIks, reason: not valid java name */
            public final int m395getBalancedfcGXIks() {
                return Strategy.Balanced;
            }
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m394toStringimpl(int i) {
            return m393equalsimpl0(i, Simple) ? "Strategy.Simple" : m393equalsimpl0(i, HighQuality) ? "Strategy.HighQuality" : m393equalsimpl0(i, Balanced) ? "Strategy.Balanced" : m393equalsimpl0(i, Unspecified) ? "Strategy.Unspecified" : "Invalid";
        }
    }

    public static final class Strictness {
        public static final Companion Companion = new Companion(null);
        public static final int Default = m398constructorimpl(1);
        public static final int Loose = m398constructorimpl(2);
        public static final int Normal = m398constructorimpl(3);
        public static final int Strict = m398constructorimpl(4);
        public static final int Unspecified = m398constructorimpl(0);

        /* renamed from: constructor-impl, reason: not valid java name */
        public static int m398constructorimpl(int i) {
            return i;
        }

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m399equalsimpl0(int i, int i2) {
            return i == i2;
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getLoose-usljTpc, reason: not valid java name */
            public final int m401getLooseusljTpc() {
                return Strictness.Loose;
            }

            /* renamed from: getNormal-usljTpc, reason: not valid java name */
            public final int m402getNormalusljTpc() {
                return Strictness.Normal;
            }

            /* renamed from: getStrict-usljTpc, reason: not valid java name */
            public final int m403getStrictusljTpc() {
                return Strictness.Strict;
            }
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m400toStringimpl(int i) {
            return m399equalsimpl0(i, Default) ? "Strictness.None" : m399equalsimpl0(i, Loose) ? "Strictness.Loose" : m399equalsimpl0(i, Normal) ? "Strictness.Normal" : m399equalsimpl0(i, Strict) ? "Strictness.Strict" : m399equalsimpl0(i, Unspecified) ? "Strictness.Unspecified" : "Invalid";
        }
    }

    public static final class WordBreak {
        public static final Companion Companion = new Companion(null);
        public static final int Default = m404constructorimpl(1);
        public static final int Phrase = m404constructorimpl(2);
        public static final int Unspecified = m404constructorimpl(0);

        /* renamed from: constructor-impl, reason: not valid java name */
        public static int m404constructorimpl(int i) {
            return i;
        }

        /* renamed from: equals-impl0, reason: not valid java name */
        public static final boolean m405equalsimpl0(int i, int i2) {
            return i == i2;
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            /* renamed from: getDefault-jp8hJ3c, reason: not valid java name */
            public final int m407getDefaultjp8hJ3c() {
                return WordBreak.Default;
            }

            /* renamed from: getPhrase-jp8hJ3c, reason: not valid java name */
            public final int m408getPhrasejp8hJ3c() {
                return WordBreak.Phrase;
            }
        }

        /* renamed from: toString-impl, reason: not valid java name */
        public static String m406toStringimpl(int i) {
            return m405equalsimpl0(i, Default) ? "WordBreak.None" : m405equalsimpl0(i, Phrase) ? "WordBreak.Phrase" : m405equalsimpl0(i, Unspecified) ? "WordBreak.Unspecified" : "Invalid";
        }
    }
}
