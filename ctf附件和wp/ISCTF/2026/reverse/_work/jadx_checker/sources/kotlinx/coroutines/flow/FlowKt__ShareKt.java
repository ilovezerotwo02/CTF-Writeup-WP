package kotlinx.coroutines.flow;

/* loaded from: classes.dex */
public abstract /* synthetic */ class FlowKt__ShareKt {
    public static final StateFlow asStateFlow(MutableStateFlow mutableStateFlow) {
        return new ReadonlyStateFlow(mutableStateFlow, null);
    }
}
