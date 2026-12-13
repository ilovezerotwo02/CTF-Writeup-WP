package defpackage;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class pf {
    public static final /* synthetic */ int a = 0;

    static {
        Object geVar;
        Object geVar2;
        Exception exc = new Exception();
        String simpleName = zi.class.getSimpleName();
        StackTraceElement stackTraceElement = exc.getStackTrace()[0];
        new StackTraceElement("_COROUTINE.".concat(simpleName), "_", stackTraceElement.getFileName(), stackTraceElement.getLineNumber());
        try {
            geVar = i3.class.getCanonicalName();
        } catch (Throwable th) {
            geVar = new ge(th);
        }
        if (he.a(geVar) != null) {
            geVar = "kotlin.coroutines.jvm.internal.BaseContinuationImpl";
        }
        try {
            geVar2 = pf.class.getCanonicalName();
        } catch (Throwable th2) {
            geVar2 = new ge(th2);
        }
        if (he.a(geVar2) != null) {
            geVar2 = "kotlinx.coroutines.internal.StackTraceRecoveryKt";
        }
    }
}
