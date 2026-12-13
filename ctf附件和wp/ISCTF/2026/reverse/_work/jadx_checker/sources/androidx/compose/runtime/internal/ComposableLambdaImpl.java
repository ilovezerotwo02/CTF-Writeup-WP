package androidx.compose.runtime.internal;

import androidx.compose.runtime.Composer;
import java.util.List;
import kotlin.jvm.functions.Function2;
import kotlin.jvm.internal.Intrinsics;
import kotlin.jvm.internal.TypeIntrinsics;

/* loaded from: classes.dex */
public final class ComposableLambdaImpl implements ComposableLambda {
    public Object _block;
    public final int key;
    public List scopes;
    public final boolean tracked;

    public ComposableLambdaImpl(int i, boolean z, Object obj) {
        this.key = i;
        this.tracked = z;
        this._block = obj;
    }

    @Override // kotlin.jvm.functions.Function2
    public /* bridge */ /* synthetic */ Object invoke(Object obj, Object obj2) {
        return invoke((Composer) obj, ((Number) obj2).intValue());
    }

    public final void trackWrite() {
        List list;
        if (!this.tracked || (list = this.scopes) == null) {
            return;
        }
        if (list.size() > 0) {
            ComposableLambdaImpl$$ExternalSyntheticThrowCCEIfNotNull0.m(list.get(0));
            throw null;
        }
        list.clear();
    }

    public final void trackRead(Composer composer) {
        if (this.tracked) {
            composer.getRecomposeScope();
        }
    }

    public final void update(Object obj) {
        if (Intrinsics.areEqual(this._block, obj)) {
            return;
        }
        boolean z = this._block == null;
        this._block = obj;
        if (z) {
            return;
        }
        trackWrite();
    }

    public Object invoke(Composer composer, int i) {
        Composer startRestartGroup = composer.startRestartGroup(this.key);
        trackRead(startRestartGroup);
        int differentBits = startRestartGroup.changed(this) ? ComposableLambdaKt.differentBits(0) : ComposableLambdaKt.sameBits(0);
        Object obj = this._block;
        obj.getClass();
        Object invoke = ((Function2) TypeIntrinsics.beforeCheckcastToFunctionOfArity(obj, 2)).invoke(startRestartGroup, Integer.valueOf(i | differentBits));
        startRestartGroup.endRestartGroup();
        return invoke;
    }
}
