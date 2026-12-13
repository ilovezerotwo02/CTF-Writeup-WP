package defpackage;

import java.util.Iterator;
import java.util.NoSuchElementException;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public final class pb implements Iterator {
    public final int c;
    public int d;
    public int e;
    public boolean f = false;
    public final /* synthetic */ g0 g;

    public pb(g0 g0Var, int i) {
        this.g = g0Var;
        this.c = i;
        this.d = ((v0) g0Var.d).e;
    }

    @Override // java.util.Iterator
    public final boolean hasNext() {
        return this.e < this.d;
    }

    @Override // java.util.Iterator
    public final Object next() {
        if (!hasNext()) {
            throw new NoSuchElementException();
        }
        Object b = this.g.b(this.e, this.c);
        this.e++;
        this.f = true;
        return b;
    }

    @Override // java.util.Iterator
    public final void remove() {
        if (!this.f) {
            throw new IllegalStateException();
        }
        int i = this.e - 1;
        this.e = i;
        this.d--;
        this.f = false;
        this.g.c(i);
    }
}
