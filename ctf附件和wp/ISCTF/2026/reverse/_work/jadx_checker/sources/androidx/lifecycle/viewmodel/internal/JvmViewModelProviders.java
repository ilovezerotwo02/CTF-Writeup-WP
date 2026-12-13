package androidx.lifecycle.viewmodel.internal;

import androidx.lifecycle.ViewModel;
import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline0;
import java.lang.reflect.Constructor;
import java.lang.reflect.Modifier;

/* loaded from: classes.dex */
public final class JvmViewModelProviders {
    public static final JvmViewModelProviders INSTANCE = new JvmViewModelProviders();

    public final ViewModel createViewModel(Class cls) {
        cls.getClass();
        try {
            Constructor declaredConstructor = cls.getDeclaredConstructor(null);
            if (!Modifier.isPublic(declaredConstructor.getModifiers())) {
                throw new RuntimeException("Cannot create an instance of " + cls);
            }
            try {
                Object newInstance = declaredConstructor.newInstance(null);
                newInstance.getClass();
                return (ViewModel) newInstance;
            } catch (IllegalAccessException e) {
                Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e);
                return null;
            } catch (InstantiationException e2) {
                Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e2);
                return null;
            }
        } catch (NoSuchMethodException e3) {
            Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e3);
            return null;
        }
    }
}
