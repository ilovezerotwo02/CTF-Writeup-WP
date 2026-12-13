package androidx.collection.internal;

import java.util.LinkedHashMap;
import java.util.Set;

/* loaded from: classes.dex */
public final class LruHashMap {
    public final LinkedHashMap map;

    public LruHashMap(int i, float f) {
        this.map = new LinkedHashMap(i, f, true);
    }

    public final boolean isEmpty() {
        return this.map.isEmpty();
    }

    public final Set getEntries() {
        Set entrySet = this.map.entrySet();
        entrySet.getClass();
        return entrySet;
    }

    public final Object get(Object obj) {
        obj.getClass();
        return this.map.get(obj);
    }

    public final Object put(Object obj, Object obj2) {
        obj.getClass();
        obj2.getClass();
        return this.map.put(obj, obj2);
    }

    public final Object remove(Object obj) {
        obj.getClass();
        return this.map.remove(obj);
    }
}
