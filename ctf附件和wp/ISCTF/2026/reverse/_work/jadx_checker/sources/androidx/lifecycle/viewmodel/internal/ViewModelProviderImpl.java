package androidx.lifecycle.viewmodel.internal;

import androidx.lifecycle.ViewModel;
import androidx.lifecycle.ViewModelProvider;
import androidx.lifecycle.ViewModelStore;
import androidx.lifecycle.viewmodel.CreationExtras;
import androidx.lifecycle.viewmodel.MutableCreationExtras;
import kotlin.reflect.KClass;

/* loaded from: classes.dex */
public final class ViewModelProviderImpl {
    public final CreationExtras defaultExtras;
    public final ViewModelProvider.Factory factory;
    public final SynchronizedObject lock;
    public final ViewModelStore store;

    public ViewModelProviderImpl(ViewModelStore viewModelStore, ViewModelProvider.Factory factory, CreationExtras creationExtras) {
        viewModelStore.getClass();
        factory.getClass();
        creationExtras.getClass();
        this.store = viewModelStore;
        this.factory = factory;
        this.defaultExtras = creationExtras;
        this.lock = new SynchronizedObject();
    }

    public final ViewModel getViewModel$lifecycle_viewmodel(KClass kClass, String str) {
        ViewModel viewModel;
        kClass.getClass();
        str.getClass();
        synchronized (this.lock) {
            try {
                viewModel = this.store.get(str);
                if (kClass.isInstance(viewModel)) {
                    if (this.factory instanceof ViewModelProvider.OnRequeryFactory) {
                        ViewModelProvider.OnRequeryFactory onRequeryFactory = (ViewModelProvider.OnRequeryFactory) this.factory;
                        viewModel.getClass();
                        onRequeryFactory.onRequery(viewModel);
                    }
                    viewModel.getClass();
                } else {
                    MutableCreationExtras mutableCreationExtras = new MutableCreationExtras(this.defaultExtras);
                    mutableCreationExtras.set(ViewModelProvider.VIEW_MODEL_KEY, str);
                    viewModel = ViewModelProviderImpl_androidKt.createViewModel(this.factory, kClass, mutableCreationExtras);
                    this.store.put(str, viewModel);
                }
            } catch (Throwable th) {
                throw th;
            }
        }
        return viewModel;
    }
}
