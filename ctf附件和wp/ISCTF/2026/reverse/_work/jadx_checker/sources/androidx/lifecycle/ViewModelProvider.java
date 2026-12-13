package androidx.lifecycle;

import android.app.Application;
import androidx.lifecycle.viewmodel.CreationExtras;
import androidx.lifecycle.viewmodel.internal.JvmViewModelProviders;
import androidx.lifecycle.viewmodel.internal.ViewModelProviderImpl;
import androidx.lifecycle.viewmodel.internal.ViewModelProviders;
import androidx.savedstate.Recreator$$ExternalSyntheticBUOutline0;
import java.lang.reflect.InvocationTargetException;
import kotlin.jvm.JvmClassMappingKt;
import kotlin.jvm.internal.DefaultConstructorMarker;
import kotlin.jvm.internal.Reflection;
import kotlin.ranges.IntProgression$$ExternalSyntheticBUOutline0;
import kotlin.reflect.KClass;
import kotlin.text.CharsKt__CharJVMKt;

/* loaded from: classes.dex */
public class ViewModelProvider {
    public static final Companion Companion = new Companion(null);
    public static final CreationExtras.Key VIEW_MODEL_KEY;
    public final ViewModelProviderImpl impl;

    public static class OnRequeryFactory {
        public abstract void onRequery(ViewModel viewModel);
    }

    public ViewModelProvider(ViewModelProviderImpl viewModelProviderImpl) {
        this.impl = viewModelProviderImpl;
    }

    /* JADX WARN: 'this' call moved to the top of the method (can break code semantics) */
    public ViewModelProvider(ViewModelStore viewModelStore, Factory factory, CreationExtras creationExtras) {
        this(new ViewModelProviderImpl(viewModelStore, factory, creationExtras));
        viewModelStore.getClass();
        factory.getClass();
        creationExtras.getClass();
    }

    public static final class Companion {
        public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
            this();
        }

        public static /* synthetic */ ViewModelProvider create$default(Companion companion, ViewModelStoreOwner viewModelStoreOwner, Factory factory, CreationExtras creationExtras, int i, Object obj) {
            if ((i & 2) != 0) {
                factory = ViewModelStoreOwnerDefaults.getViewModelProviderFactory(viewModelStoreOwner);
            }
            if ((i & 4) != 0) {
                creationExtras = ViewModelStoreOwnerDefaults.getViewModelCreationExtras(viewModelStoreOwner);
            }
            return companion.create(viewModelStoreOwner, factory, creationExtras);
        }

        public Companion() {
        }

        public final ViewModelProvider create(ViewModelStoreOwner viewModelStoreOwner, Factory factory, CreationExtras creationExtras) {
            viewModelStoreOwner.getClass();
            factory.getClass();
            creationExtras.getClass();
            return new ViewModelProvider(viewModelStoreOwner.getViewModelStore(), factory, creationExtras);
        }
    }

    public final ViewModel get(String str, KClass kClass) {
        str.getClass();
        kClass.getClass();
        return this.impl.getViewModel$lifecycle_viewmodel(kClass, str);
    }

    public interface Factory {
        public static final Companion Companion = Companion.$$INSTANCE;

        public static final class Companion {
            public static final /* synthetic */ Companion $$INSTANCE = new Companion();
        }

        default ViewModel create(Class cls) {
            cls.getClass();
            return ViewModelProviders.INSTANCE.unsupportedCreateViewModel$lifecycle_viewmodel();
        }

        default ViewModel create(Class cls, CreationExtras creationExtras) {
            cls.getClass();
            creationExtras.getClass();
            return create(cls);
        }

        default ViewModel create(KClass kClass, CreationExtras creationExtras) {
            kClass.getClass();
            creationExtras.getClass();
            return create(JvmClassMappingKt.getJavaClass(kClass), creationExtras);
        }
    }

    public static class NewInstanceFactory implements Factory {
        public static final Companion Companion = new Companion(null);
        public static final CreationExtras.Key VIEW_MODEL_KEY = ViewModelProvider.VIEW_MODEL_KEY;
        public static NewInstanceFactory _instance;

        @Override // androidx.lifecycle.ViewModelProvider.Factory
        public ViewModel create(Class cls) {
            cls.getClass();
            return JvmViewModelProviders.INSTANCE.createViewModel(cls);
        }

        @Override // androidx.lifecycle.ViewModelProvider.Factory
        public ViewModel create(Class cls, CreationExtras creationExtras) {
            cls.getClass();
            creationExtras.getClass();
            return create(cls);
        }

        @Override // androidx.lifecycle.ViewModelProvider.Factory
        public ViewModel create(KClass kClass, CreationExtras creationExtras) {
            kClass.getClass();
            creationExtras.getClass();
            return create(JvmClassMappingKt.getJavaClass(kClass), creationExtras);
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            public final NewInstanceFactory getInstance() {
                if (NewInstanceFactory._instance == null) {
                    NewInstanceFactory._instance = new NewInstanceFactory();
                }
                NewInstanceFactory newInstanceFactory = NewInstanceFactory._instance;
                newInstanceFactory.getClass();
                return newInstanceFactory;
            }
        }
    }

    public static class AndroidViewModelFactory extends NewInstanceFactory {
        public static final CreationExtras.Key APPLICATION_KEY;
        public static final Companion Companion = new Companion(null);
        public static AndroidViewModelFactory _instance;
        public final Application application;

        public AndroidViewModelFactory(Application application, int i) {
            this.application = application;
        }

        public AndroidViewModelFactory() {
            this(null, 0);
        }

        /* JADX WARN: 'this' call moved to the top of the method (can break code semantics) */
        public AndroidViewModelFactory(Application application) {
            this(application, 0);
            application.getClass();
        }

        @Override // androidx.lifecycle.ViewModelProvider.NewInstanceFactory, androidx.lifecycle.ViewModelProvider.Factory
        public ViewModel create(Class cls, CreationExtras creationExtras) {
            cls.getClass();
            creationExtras.getClass();
            if (this.application != null) {
                return create(cls);
            }
            Application application = (Application) creationExtras.get(APPLICATION_KEY);
            if (application != null) {
                return create(cls, application);
            }
            if (AndroidViewModel.class.isAssignableFrom(cls)) {
                IntProgression$$ExternalSyntheticBUOutline0.m("CreationExtras must have an application by `APPLICATION_KEY`");
                return null;
            }
            return super.create(cls);
        }

        @Override // androidx.lifecycle.ViewModelProvider.NewInstanceFactory, androidx.lifecycle.ViewModelProvider.Factory
        public ViewModel create(Class cls) {
            cls.getClass();
            Application application = this.application;
            if (application == null) {
                throw new UnsupportedOperationException("AndroidViewModelFactory constructed with empty constructor works only with create(modelClass: Class<T>, extras: CreationExtras).");
            }
            return create(cls, application);
        }

        public final ViewModel create(Class cls, Application application) {
            if (AndroidViewModel.class.isAssignableFrom(cls)) {
                try {
                    ViewModel viewModel = (ViewModel) cls.getConstructor(Application.class).newInstance(application);
                    viewModel.getClass();
                    return viewModel;
                } catch (IllegalAccessException e) {
                    Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e);
                    return null;
                } catch (InstantiationException e2) {
                    Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e2);
                    return null;
                } catch (NoSuchMethodException e3) {
                    Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e3);
                    return null;
                } catch (InvocationTargetException e4) {
                    Recreator$$ExternalSyntheticBUOutline0.m("Cannot create an instance of ", cls, e4);
                    return null;
                }
            }
            return super.create(cls);
        }

        public static final class Companion {
            public /* synthetic */ Companion(DefaultConstructorMarker defaultConstructorMarker) {
                this();
            }

            public Companion() {
            }

            public final AndroidViewModelFactory getInstance(Application application) {
                application.getClass();
                if (AndroidViewModelFactory._instance == null) {
                    AndroidViewModelFactory._instance = new AndroidViewModelFactory(application);
                }
                AndroidViewModelFactory androidViewModelFactory = AndroidViewModelFactory._instance;
                androidViewModelFactory.getClass();
                return androidViewModelFactory;
            }
        }

        static {
            CreationExtras.Companion companion = CreationExtras.Companion;
            APPLICATION_KEY = new CreationExtras.Key() { // from class: androidx.lifecycle.ViewModelProvider$AndroidViewModelFactory$special$$inlined$Key$1
                public String toString() {
                    String num = Integer.toString(hashCode(), CharsKt__CharJVMKt.checkRadix(16));
                    num.getClass();
                    return "CreationExtras.Key@" + num + "<" + Reflection.getOrCreateKotlinClass(Application.class).getSimpleName() + ">";
                }
            };
        }
    }

    static {
        CreationExtras.Companion companion = CreationExtras.Companion;
        VIEW_MODEL_KEY = new CreationExtras.Key() { // from class: androidx.lifecycle.ViewModelProvider$special$$inlined$Key$1
            public String toString() {
                String num = Integer.toString(hashCode(), CharsKt__CharJVMKt.checkRadix(16));
                num.getClass();
                return "CreationExtras.Key@" + num + "<" + Reflection.getOrCreateKotlinClass(String.class).getSimpleName() + ">";
            }
        };
    }
}
