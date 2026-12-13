package kotlin.sequences;

import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline1;
import java.util.Iterator;
import java.util.concurrent.atomic.AtomicReference;

/* loaded from: classes.dex */
public final class ConstrainedOnceSequence implements Sequence {
    public final AtomicReference sequenceRef;

    public ConstrainedOnceSequence(Sequence sequence) {
        sequence.getClass();
        this.sequenceRef = new AtomicReference(sequence);
    }

    @Override // kotlin.sequences.Sequence
    public Iterator iterator() {
        Sequence sequence = (Sequence) this.sequenceRef.getAndSet(null);
        if (sequence == null) {
            Recreator$$ExternalSyntheticBUOutline1.m("This sequence can be consumed only once.");
            return null;
        }
        return sequence.iterator();
    }
}
