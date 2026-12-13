package androidx.compose.runtime.tooling;

import kotlin.jvm.internal.DefaultConstructorMarker;

/* loaded from: classes.dex */
public abstract class ComposeStackTraceMode {
    public static final Companion Companion = new Companion(null);
    public static final int None = m301constructorimpl(0);
    public static final int GroupKeys = m301constructorimpl(1);
    public static final int SourceInformation = m301constructorimpl(2);

    /* renamed from: constructor-impl, reason: not valid java name */
    public static int m301constructorimpl(int i) {
        return i;
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public Companion() {
        }

        /* renamed from: getNone-MD5MrJc, reason: not valid java name */
        public final int m302getNoneMD5MrJc() {
            return ComposeStackTraceMode.None;
        }
    }
}
