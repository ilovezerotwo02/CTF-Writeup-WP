package androidx.compose.runtime;

/* loaded from: classes.dex */
public interface Composer {
    public static final Companion Companion = Companion.$$INSTANCE;

    boolean changed(Object obj);

    Object consume(CompositionLocal compositionLocal);

    void endDefaults();

    void endProvider();

    void endProviders();

    void endReplaceGroup();

    ScopeUpdateScope endRestartGroup();

    boolean getDefaultsInvalid();

    RecomposeScope getRecomposeScope();

    Object rememberedValue();

    boolean shouldExecute(boolean z, int i);

    void skipToGroupEnd();

    void startDefaults();

    void startProvider(ProvidedValue providedValue);

    void startProviders(ProvidedValue[] providedValueArr);

    void startReplaceGroup(int i);

    Composer startRestartGroup(int i);

    void updateRememberedValue(Object obj);

    default boolean changed(boolean z) {
        return changed(z);
    }

    default boolean changed(long j) {
        return changed(j);
    }

    default boolean changedInstance(Object obj) {
        return changed(obj);
    }

    public static final class Companion {
        public static final /* synthetic */ Companion $$INSTANCE = new Companion();
        public static final Object Empty = new Object() { // from class: androidx.compose.runtime.Composer$Companion$Empty$1
            public String toString() {
                return "Empty";
            }
        };

        public final Object getEmpty() {
            return Empty;
        }
    }
}
