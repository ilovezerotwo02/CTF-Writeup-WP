package io.flutter.embedding.engine;

import android.content.Context;
import android.content.res.AssetManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.media.MediaExtractor;
import android.os.Build;
import android.os.Looper;
import android.util.Log;
import android.util.SparseArray;
import android.view.AttachedSurfaceControl;
import android.view.Choreographer;
import android.view.Surface;
import android.view.SurfaceControl;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import defpackage.a0;
import defpackage.ad;
import defpackage.b0;
import defpackage.b4;
import defpackage.b7;
import defpackage.bd;
import defpackage.c0;
import defpackage.c4;
import defpackage.e1;
import defpackage.e4;
import defpackage.e7;
import defpackage.f7;
import defpackage.g0;
import defpackage.g4;
import defpackage.g7;
import defpackage.h9;
import defpackage.ib;
import defpackage.m4;
import defpackage.mc;
import defpackage.n0;
import defpackage.n5;
import defpackage.nc;
import defpackage.nf;
import defpackage.o;
import defpackage.p0;
import defpackage.p6;
import defpackage.r5;
import defpackage.rh;
import defpackage.s7;
import defpackage.sb;
import defpackage.sf;
import defpackage.sh;
import defpackage.t;
import defpackage.t7;
import defpackage.ub;
import defpackage.ud;
import defpackage.v2;
import defpackage.ve;
import defpackage.w7;
import defpackage.x;
import io.flutter.embedding.engine.mutatorsstack.FlutterMutatorsStack;
import io.flutter.embedding.engine.renderer.SurfaceTextureWrapper;
import io.flutter.view.FlutterCallbackInformation;
import io.flutter.view.TextureRegistry$ImageConsumer;
import io.flutter.view.a;
import io.flutter.view.b;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.lang.ref.WeakReference;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArraySet;
import java.util.concurrent.locks.ReentrantReadWriteLock;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public class FlutterJNI {
    private static final String TAG = "FlutterJNI";
    private static g7 asyncWaitForVsyncDelegate = null;
    private static float displayDensity = -1.0f;
    private static float displayHeight = -1.0f;
    private static float displayWidth = -1.0f;
    private static boolean initCalled = false;
    private static boolean loadLibraryCalled = false;
    private static boolean prefetchDefaultFontManagerCalled = false;
    private static float refreshRateFPS = 60.0f;
    private static String vmServiceUri;
    private f7 accessibilityDelegate;
    private m4 deferredComponentManager;
    private ib localizationPlugin;
    private Long nativeShellHolderId;
    private mc platformMessageHandler;
    private bd platformViewsController;
    private ad platformViewsController2;
    private ve settingsChannel;
    private ReentrantReadWriteLock shellHolderLock = new ReentrantReadWriteLock();
    private final Set<p6> engineLifecycleListeners = new CopyOnWriteArraySet();
    private final Set<s7> flutterUiDisplayListeners = new CopyOnWriteArraySet();
    private final Set<t7> flutterUiResizeListeners = new CopyOnWriteArraySet();
    private final Looper mainLooper = Looper.getMainLooper();

    private static void asyncWaitForVsync(long j) {
        g7 g7Var = asyncWaitForVsyncDelegate;
        if (g7Var == null) {
            o.b("An AsyncWaitForVsyncDelegate must be registered with FlutterJNI before asyncWaitForVsync() is invoked.");
            return;
        }
        Choreographer choreographer = Choreographer.getInstance();
        sh shVar = (sh) ((nf) g7Var).d;
        rh rhVar = shVar.c;
        if (rhVar != null) {
            rhVar.a = j;
            shVar.c = null;
        } else {
            rhVar = new rh(shVar, j);
        }
        choreographer.postFrameCallback(rhVar);
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r2v4 */
    /* JADX WARN: Type inference failed for: r2v5 */
    public static Bitmap decodeImage(ByteBuffer byteBuffer, long j) {
        int e;
        h9 h9Var;
        b0 b0Var = 0;
        b0Var = 0;
        if (Build.VERSION.SDK_INT < 28) {
            return null;
        }
        e7 e7Var = new e7(j);
        ub ubVar = new ub();
        int remaining = byteBuffer.remaining();
        byte[] bArr = new byte[remaining];
        byteBuffer.get(bArr);
        byteBuffer.rewind();
        int i = 0;
        int i2 = 1;
        try {
            BitmapFactory.Options options = new BitmapFactory.Options();
            options.inJustDecodeBounds = true;
            BitmapFactory.decodeByteArray(bArr, 0, remaining, options);
            ubVar.d = options.outMimeType;
            ubVar.f = options.outHeight;
            ubVar.g = options.outWidth;
        } catch (Exception e2) {
            Log.e("BitmapMetadataReader", "Failed to decode image for mime type", e2);
        }
        if ("image/heif".equals(ubVar.d)) {
            try {
                sb sbVar = new sb(bArr);
                MediaExtractor mediaExtractor = new MediaExtractor();
                mediaExtractor.setDataSource(sbVar);
                g4.j(ubVar, mediaExtractor);
            } catch (Exception e3) {
                Log.e("MediaMetadataReader", "Failed to decode HEIF image using MediaExtractor", e3);
            }
            nativeImageHeaderCallback(e7Var.a, ubVar.a, ubVar.b);
            try {
                ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(bArr);
                try {
                    r5 r5Var = new r5(byteArrayInputStream);
                    n5 c = r5Var.c("Orientation");
                    if (c != null) {
                        try {
                            e = c.e(r5Var.e);
                        } catch (NumberFormatException unused) {
                        }
                        ubVar.e = e;
                        byteArrayInputStream.close();
                    }
                    e = 1;
                    ubVar.e = e;
                    byteArrayInputStream.close();
                } finally {
                }
            } catch (IOException e4) {
                Log.e("ExifMetadataReader", "Failed to read EXIF metadata", e4);
            }
        }
        if ("image/heif".equals(ubVar.d)) {
            int i3 = Build.VERSION.SDK_INT;
            if (i3 == 36) {
                h9Var = new h9(b0Var, i);
            } else if (i3 < 36) {
                h9Var = new h9(b0Var, i2);
            }
            b0Var = h9Var;
        }
        if (b0Var == 0) {
            b0Var = new b0(5, e7Var);
        }
        return b0Var.t(byteBuffer, ubVar);
    }

    private void ensureAttachedToNative() {
        if (this.nativeShellHolderId == null) {
            throw new RuntimeException("Cannot execute operation because FlutterJNI is not attached to native.");
        }
    }

    private void ensureNotAttachedToNative() {
        if (this.nativeShellHolderId != null) {
            throw new RuntimeException("Cannot execute operation because FlutterJNI is attached to native.");
        }
    }

    private void ensureRunningOnMainThread() {
        if (Looper.myLooper() == this.mainLooper) {
            return;
        }
        throw new RuntimeException("Methods marked with @UiThread must be executed on the main thread. Current thread: " + Thread.currentThread().getName());
    }

    public static String getVMServiceUri() {
        return vmServiceUri;
    }

    private void handlePlatformMessageResponse(int i, ByteBuffer byteBuffer) {
        e1 e1Var;
        mc mcVar = this.platformMessageHandler;
        if (mcVar == null || (e1Var = (e1) ((e4) mcVar).h.remove(Integer.valueOf(i))) == null) {
            return;
        }
        try {
            e1Var.a(byteBuffer);
            if (byteBuffer == null || !byteBuffer.isDirect()) {
                return;
            }
            byteBuffer.limit(0);
        } catch (Error e) {
            Thread currentThread = Thread.currentThread();
            if (currentThread.getUncaughtExceptionHandler() == null) {
                throw e;
            }
            currentThread.getUncaughtExceptionHandler().uncaughtException(currentThread, e);
        } catch (Exception e2) {
            Log.e("DartMessenger", "Uncaught exception in binary message reply handler", e2);
        }
    }

    private native long nativeAttach(FlutterJNI flutterJNI);

    private native void nativeCleanupMessageData(long j);

    private native void nativeDeferredComponentInstallFailure(int i, String str, boolean z);

    private native void nativeDestroy(long j);

    private native void nativeDispatchEmptyPlatformMessage(long j, String str, int i);

    private native void nativeDispatchPlatformMessage(long j, String str, ByteBuffer byteBuffer, int i, int i2);

    private native void nativeDispatchPointerDataPacket(long j, ByteBuffer byteBuffer, int i);

    private native void nativeDispatchSemanticsAction(long j, int i, int i2, ByteBuffer byteBuffer, int i3);

    private native boolean nativeFlutterTextUtilsIsEmoji(int i);

    private native boolean nativeFlutterTextUtilsIsEmojiModifier(int i);

    private native boolean nativeFlutterTextUtilsIsEmojiModifierBase(int i);

    private native boolean nativeFlutterTextUtilsIsRegionalIndicator(int i);

    private native boolean nativeFlutterTextUtilsIsVariationSelector(int i);

    private native Bitmap nativeGetBitmap(long j);

    private native boolean nativeGetIsSoftwareRenderingEnabled();

    public static native void nativeImageHeaderCallback(long j, int i, int i2);

    private static native void nativeInit(Context context, String[] strArr, String str, String str2, String str3, long j, int i);

    private native void nativeInvokePlatformMessageEmptyResponseCallback(long j, int i);

    private native void nativeInvokePlatformMessageResponseCallback(long j, int i, ByteBuffer byteBuffer, int i2);

    private native boolean nativeIsSurfaceControlEnabled(long j);

    private native void nativeLoadDartDeferredLibrary(long j, int i, String[] strArr);

    @Deprecated
    public static native FlutterCallbackInformation nativeLookupCallbackInformation(long j);

    private native void nativeMarkTextureFrameAvailable(long j, long j2);

    private native void nativeNotifyLowMemoryWarning(long j);

    private native void nativeOnVsync(long j, long j2, long j3);

    private static native void nativePrefetchDefaultFontManager();

    private native void nativeRegisterImageTexture(long j, long j2, WeakReference<TextureRegistry$ImageConsumer> weakReference, boolean z);

    private native void nativeRegisterTexture(long j, long j2, WeakReference<SurfaceTextureWrapper> weakReference);

    private native void nativeRunBundleAndSnapshotFromLibrary(long j, String str, String str2, String str3, AssetManager assetManager, List<String> list, long j2);

    private native void nativeScheduleFrame(long j);

    private native void nativeSetAccessibilityFeatures(long j, int i);

    private native void nativeSetSemanticsEnabled(long j, boolean z);

    private native void nativeSetViewportMetrics(long j, float f, int i, int i2, int i3, int i4, int i5, int i6, int i7, int i8, int i9, int i10, int i11, int i12, int i13, int i14, int i15, int[] iArr, int[] iArr2, int[] iArr3, int i16, int i17, int i18, int i19, int i20, int i21, int i22, int i23);

    private native FlutterJNI nativeSpawn(long j, String str, String str2, String str3, List<String> list, long j2);

    private native void nativeSurfaceChanged(long j, int i, int i2);

    private native void nativeSurfaceCreated(long j, Surface surface);

    private native void nativeSurfaceDestroyed(long j);

    private native void nativeSurfaceWindowChanged(long j, Surface surface);

    private native void nativeUnregisterTexture(long j, long j2);

    private native void nativeUpdateDisplayMetrics(long j);

    private native void nativeUpdateJavaAssetManager(long j, AssetManager assetManager, String str);

    private native void nativeUpdateRefreshRate(float f);

    private void onPreEngineRestart() {
        Iterator<p6> it = this.engineLifecycleListeners.iterator();
        while (it.hasNext()) {
            it.next().a();
        }
    }

    private void setApplicationLocale(String str) {
        ensureRunningOnMainThread();
        f7 f7Var = this.accessibilityDelegate;
        if (f7Var != null) {
            ((a) f7Var).a.l = str;
        }
    }

    private void updateCustomAccessibilityActions(ByteBuffer byteBuffer, String[] strArr) {
        ensureRunningOnMainThread();
        f7 f7Var = this.accessibilityDelegate;
        if (f7Var != null) {
            byteBuffer.order(ByteOrder.LITTLE_ENDIAN);
            b bVar = ((a) f7Var).a;
            while (byteBuffer.hasRemaining()) {
                x a = bVar.a(byteBuffer.getInt());
                a.c = byteBuffer.getInt();
                a.d = b.c(byteBuffer, strArr);
                a.e = b.c(byteBuffer, strArr);
            }
        }
    }

    private void updateSemantics(ByteBuffer byteBuffer, String[] strArr, ByteBuffer[] byteBufferArr) {
        ensureRunningOnMainThread();
        f7 f7Var = this.accessibilityDelegate;
        if (f7Var != null) {
            ((a) f7Var).a(byteBuffer, strArr, byteBufferArr);
        }
    }

    public boolean IsSurfaceControlEnabled() {
        return nativeIsSurfaceControlEnabled(this.nativeShellHolderId.longValue());
    }

    public void addEngineLifecycleListener(p6 p6Var) {
        ensureRunningOnMainThread();
        this.engineLifecycleListeners.add(p6Var);
    }

    public void addIsDisplayingFlutterUiListener(s7 s7Var) {
        ensureRunningOnMainThread();
        this.flutterUiDisplayListeners.add(s7Var);
    }

    public void addResizingFlutterUiListener(t7 t7Var) {
        ensureRunningOnMainThread();
        this.flutterUiResizeListeners.add(t7Var);
    }

    public void applyTransactions() {
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("");
        }
        ArrayList arrayList = adVar.k;
        SurfaceControl.Transaction g = b7.g();
        for (int i = 0; i < arrayList.size(); i++) {
            g = g.merge(b7.i(arrayList.get(i)));
        }
        g.apply();
        arrayList.clear();
    }

    public void attachToNative() {
        ensureRunningOnMainThread();
        ensureNotAttachedToNative();
        this.shellHolderLock.writeLock().lock();
        try {
            this.nativeShellHolderId = Long.valueOf(performNativeAttach(this));
        } finally {
            this.shellHolderLock.writeLock().unlock();
        }
    }

    public void cleanupMessageData(long j) {
        nativeCleanupMessageData(j);
    }

    /* JADX WARN: Code restructure failed: missing block: B:45:0x00f6, code lost:
    
        if (r8 != null) goto L56;
     */
    /* JADX WARN: Code restructure failed: missing block: B:58:0x0128, code lost:
    
        r3 = r0.size();
        r4 = 0;
     */
    /* JADX WARN: Code restructure failed: missing block: B:59:0x012d, code lost:
    
        if (r4 >= r3) goto L73;
     */
    /* JADX WARN: Code restructure failed: missing block: B:60:0x012f, code lost:
    
        r5 = r0.get(r4);
        r4 = r4 + 1;
        r5 = (java.util.Locale) r5;
     */
    /* JADX WARN: Code restructure failed: missing block: B:61:0x0143, code lost:
    
        if (r2.getLanguage().equals(r5.toLanguageTag()) == false) goto L74;
     */
    /* JADX WARN: Code restructure failed: missing block: B:65:0x0146, code lost:
    
        r3 = r0.size();
        r4 = 0;
     */
    /* JADX WARN: Code restructure failed: missing block: B:66:0x014b, code lost:
    
        if (r4 >= r3) goto L75;
     */
    /* JADX WARN: Code restructure failed: missing block: B:67:0x014d, code lost:
    
        r5 = r0.get(r4);
        r4 = r4 + 1;
        r5 = (java.util.Locale) r5;
     */
    /* JADX WARN: Code restructure failed: missing block: B:68:0x0161, code lost:
    
        if (r2.getLanguage().equals(r5.getLanguage()) == false) goto L76;
     */
    /* JADX WARN: Code restructure failed: missing block: B:72:0x0164, code lost:
    
        r9 = r9 + 1;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public java.lang.String[] computePlatformResolvedLocale(java.lang.String[] r9) {
        /*
            Method dump skipped, instructions count: 387
            To view this dump add '--comments-level debug' option
        */
        throw new UnsupportedOperationException("Method not decompiled: io.flutter.embedding.engine.FlutterJNI.computePlatformResolvedLocale(java.lang.String[]):java.lang.String[]");
    }

    public FlutterOverlaySurface createOverlaySurface() {
        ensureRunningOnMainThread();
        bd bdVar = this.platformViewsController;
        if (bdVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to position an overlay surface");
        }
        Context context = bdVar.e.getContext();
        int width = bdVar.e.getWidth();
        int height = bdVar.e.getHeight();
        c0 c0Var = bdVar.j;
        nc ncVar = new nc(context, width, height, 2);
        ncVar.h = c0Var;
        int i = bdVar.q;
        bdVar.q = i + 1;
        bdVar.o.put(i, ncVar);
        return new FlutterOverlaySurface(i, ncVar.getSurface());
    }

    public FlutterOverlaySurface createOverlaySurface2() {
        SurfaceControl build;
        AttachedSurfaceControl rootSurfaceControl;
        SurfaceControl.Transaction buildReparentTransaction;
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to position an overlay surface");
        }
        if (adVar.m == null) {
            SurfaceControl.Builder f = b7.f();
            f.setBufferSize(adVar.e.getWidth(), adVar.e.getHeight());
            f.setFormat(1);
            f.setName("Flutter Overlay Surface");
            f.setOpaque(false);
            f.setHidden(false);
            build = f.build();
            rootSurfaceControl = adVar.e.getRootSurfaceControl();
            buildReparentTransaction = rootSurfaceControl.buildReparentTransaction(build);
            buildReparentTransaction.setLayer(build, 1000);
            buildReparentTransaction.apply();
            adVar.m = b7.e(build);
            adVar.n = build;
        }
        return new FlutterOverlaySurface(0, adVar.m);
    }

    public SurfaceControl.Transaction createTransaction() {
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("");
        }
        SurfaceControl.Transaction g = b7.g();
        adVar.k.add(g);
        return g;
    }

    public void deferredComponentInstallFailure(int i, String str, boolean z) {
        ensureRunningOnMainThread();
        nativeDeferredComponentInstallFailure(i, str, z);
    }

    public void destroyOverlaySurface2() {
        ensureRunningOnMainThread();
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to destroy an overlay surface");
        }
        Surface surface = adVar.m;
        if (surface != null) {
            surface.release();
            adVar.m = null;
            adVar.n = null;
        }
    }

    public void destroyOverlaySurfaces() {
        ensureRunningOnMainThread();
        bd bdVar = this.platformViewsController;
        if (bdVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to destroy an overlay surface");
        }
        bdVar.b();
    }

    public void detachFromNativeAndReleaseResources() {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        this.shellHolderLock.writeLock().lock();
        try {
            nativeDestroy(this.nativeShellHolderId.longValue());
            this.nativeShellHolderId = null;
        } finally {
            this.shellHolderLock.writeLock().unlock();
        }
    }

    public void dispatchEmptyPlatformMessage(String str, int i) {
        ensureRunningOnMainThread();
        if (isAttached()) {
            nativeDispatchEmptyPlatformMessage(this.nativeShellHolderId.longValue(), str, i);
            return;
        }
        Log.w(TAG, "Tried to send a platform message to Flutter, but FlutterJNI was detached from native C++. Could not send. Channel: " + str + ". Response ID: " + i);
    }

    public void dispatchPlatformMessage(String str, ByteBuffer byteBuffer, int i, int i2) {
        ensureRunningOnMainThread();
        if (isAttached()) {
            nativeDispatchPlatformMessage(this.nativeShellHolderId.longValue(), str, byteBuffer, i, i2);
            return;
        }
        Log.w(TAG, "Tried to send a platform message to Flutter, but FlutterJNI was detached from native C++. Could not send. Channel: " + str + ". Response ID: " + i2);
    }

    public void dispatchPointerDataPacket(ByteBuffer byteBuffer, int i) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeDispatchPointerDataPacket(this.nativeShellHolderId.longValue(), byteBuffer, i);
    }

    public void dispatchSemanticsAction(int i, t tVar, Object obj) {
        ByteBuffer byteBuffer;
        int i2;
        ensureAttachedToNative();
        if (obj != null) {
            byteBuffer = sf.c.b(obj);
            i2 = byteBuffer.position();
        } else {
            byteBuffer = null;
            i2 = 0;
        }
        dispatchSemanticsAction(i, tVar.c, byteBuffer, i2);
    }

    public void endFrame2() {
        AttachedSurfaceControl rootSurfaceControl;
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("");
        }
        ArrayList arrayList = adVar.l;
        SurfaceControl.Transaction g = b7.g();
        for (int i = 0; i < arrayList.size(); i++) {
            g = g.merge(b7.i(arrayList.get(i)));
        }
        arrayList.clear();
        adVar.e.invalidate();
        rootSurfaceControl = adVar.e.getRootSurfaceControl();
        rootSurfaceControl.applyTransactionOnDraw(g);
    }

    public Bitmap getBitmap() {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        return nativeGetBitmap(this.nativeShellHolderId.longValue());
    }

    public boolean getIsSoftwareRenderingEnabled() {
        return nativeGetIsSoftwareRenderingEnabled();
    }

    /* JADX WARN: Removed duplicated region for block: B:18:0x006e  */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public float getScaledFontSize(float r6, int r7) {
        /*
            r5 = this;
            ve r5 = r5.settingsChannel
            r0 = 0
            if (r5 != 0) goto L6
            goto L70
        L6:
            q0 r5 = r5.a
            java.lang.Object r1 = r5.a
            java.util.concurrent.ConcurrentLinkedQueue r1 = (java.util.concurrent.ConcurrentLinkedQueue) r1
            java.lang.Object r2 = r5.b
            ue r2 = (defpackage.ue) r2
            if (r2 != 0) goto L1a
            java.lang.Object r2 = r1.poll()
            ue r2 = (defpackage.ue) r2
            r5.b = r2
        L1a:
            java.lang.Object r2 = r5.b
            ue r2 = (defpackage.ue) r2
            if (r2 == 0) goto L2d
            int r3 = r2.a
            if (r3 >= r7) goto L2d
            java.lang.Object r2 = r1.poll()
            ue r2 = (defpackage.ue) r2
            r5.b = r2
            goto L1a
        L2d:
            java.lang.String r1 = "Cannot find config with generation: "
            java.lang.String r3 = "SettingsChannel"
            if (r2 != 0) goto L49
            java.lang.StringBuilder r5 = new java.lang.StringBuilder
            r5.<init>(r1)
            r5.append(r7)
            java.lang.String r1 = ", after exhausting the queue."
            r5.append(r1)
            java.lang.String r5 = r5.toString()
            android.util.Log.e(r3, r5)
        L47:
            r2 = r0
            goto L6b
        L49:
            int r4 = r2.a
            if (r4 == r7) goto L6b
            java.lang.StringBuilder r2 = new java.lang.StringBuilder
            r2.<init>(r1)
            r2.append(r7)
            java.lang.String r1 = ", the oldest config is now: "
            r2.append(r1)
            java.lang.Object r5 = r5.b
            ue r5 = (defpackage.ue) r5
            int r5 = r5.a
            r2.append(r5)
            java.lang.String r5 = r2.toString()
            android.util.Log.e(r3, r5)
            goto L47
        L6b:
            if (r2 != 0) goto L6e
            goto L70
        L6e:
            android.util.DisplayMetrics r0 = r2.b
        L70:
            if (r0 != 0) goto L8d
            java.lang.StringBuilder r5 = new java.lang.StringBuilder
            java.lang.String r6 = "getScaledFontSize called with configurationId "
            r5.<init>(r6)
            r5.append(r7)
            java.lang.String r6 = ", which can't be found."
            r5.append(r6)
            java.lang.String r5 = r5.toString()
            java.lang.String r6 = "FlutterJNI"
            android.util.Log.e(r6, r5)
            r5 = -1082130432(0xffffffffbf800000, float:-1.0)
            return r5
        L8d:
            r5 = 2
            float r5 = android.util.TypedValue.applyDimension(r5, r6, r0)
            float r6 = r0.density
            float r5 = r5 / r6
            return r5
        */
        throw new UnsupportedOperationException("Method not decompiled: io.flutter.embedding.engine.FlutterJNI.getScaledFontSize(float, int):float");
    }

    public void handlePlatformMessage(String str, ByteBuffer byteBuffer, int i, long j) {
        c4 c4Var;
        boolean z;
        mc mcVar = this.platformMessageHandler;
        if (mcVar == null) {
            nativeCleanupMessageData(j);
            return;
        }
        e4 e4Var = (e4) mcVar;
        synchronized (e4Var.f) {
            try {
                c4Var = (c4) e4Var.d.get(str);
                z = e4Var.g.get() && c4Var == null;
                if (z) {
                    if (!e4Var.e.containsKey(str)) {
                        e4Var.e.put(str, new LinkedList());
                    }
                    ((List) e4Var.e.get(str)).add(new b4(j, byteBuffer, i));
                }
            } catch (Throwable th) {
                throw th;
            }
        }
        if (z) {
            return;
        }
        e4Var.a(str, c4Var, byteBuffer, i, j);
    }

    public void hideOverlaySurface2() {
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to destroy an overlay surface");
        }
        if (adVar.n == null) {
            return;
        }
        SurfaceControl.Transaction g = b7.g();
        adVar.k.add(g);
        g.setVisibility(adVar.n, false);
    }

    public void hidePlatformView2(int i) {
        ensureRunningOnMainThread();
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to hide a platform view");
        }
        if (adVar.i.get(i) == null) {
            return;
        }
        o.a();
    }

    public void init(Context context, String[] strArr, String str, String str2, String str3, long j, int i) {
        if (initCalled) {
            Log.w(TAG, "FlutterJNI.init called more than once");
        }
        nativeInit(context, strArr, str, str2, str3, j, i);
        initCalled = true;
    }

    public void invokePlatformMessageEmptyResponseCallback(int i) {
        this.shellHolderLock.readLock().lock();
        try {
            if (isAttached()) {
                nativeInvokePlatformMessageEmptyResponseCallback(this.nativeShellHolderId.longValue(), i);
            } else {
                Log.w(TAG, "Tried to send a platform message response, but FlutterJNI was detached from native C++. Could not send. Response ID: " + i);
            }
            this.shellHolderLock.readLock().unlock();
        } catch (Throwable th) {
            this.shellHolderLock.readLock().unlock();
            throw th;
        }
    }

    /* JADX WARN: Multi-variable type inference failed */
    /* JADX WARN: Type inference failed for: r1v10 */
    /* JADX WARN: Type inference failed for: r1v5, types: [boolean] */
    /* JADX WARN: Type inference failed for: r1v8, types: [io.flutter.embedding.engine.FlutterJNI] */
    public void invokePlatformMessageResponseCallback(int i, ByteBuffer byteBuffer, int i2) {
        FlutterJNI flutterJNI;
        if (!byteBuffer.isDirect()) {
            throw new IllegalArgumentException("Expected a direct ByteBuffer.");
        }
        this.shellHolderLock.readLock().lock();
        try {
            flutterJNI = isAttached();
            try {
                if (flutterJNI != 0) {
                    FlutterJNI flutterJNI2 = this;
                    flutterJNI2.nativeInvokePlatformMessageResponseCallback(this.nativeShellHolderId.longValue(), i, byteBuffer, i2);
                    flutterJNI = flutterJNI2;
                } else {
                    flutterJNI = this;
                    Log.w(TAG, "Tried to send a platform message response, but FlutterJNI was detached from native C++. Could not send. Response ID: " + i);
                }
                flutterJNI.shellHolderLock.readLock().unlock();
            } catch (Throwable th) {
                th = th;
                Throwable th2 = th;
                flutterJNI.shellHolderLock.readLock().unlock();
                throw th2;
            }
        } catch (Throwable th3) {
            th = th3;
            flutterJNI = this;
        }
    }

    public boolean isAttached() {
        return this.nativeShellHolderId != null;
    }

    public boolean isCodePointEmoji(int i) {
        return nativeFlutterTextUtilsIsEmoji(i);
    }

    public boolean isCodePointEmojiModifier(int i) {
        return nativeFlutterTextUtilsIsEmojiModifier(i);
    }

    public boolean isCodePointEmojiModifierBase(int i) {
        return nativeFlutterTextUtilsIsEmojiModifierBase(i);
    }

    public boolean isCodePointRegionalIndicator(int i) {
        return nativeFlutterTextUtilsIsRegionalIndicator(i);
    }

    public boolean isCodePointVariantSelector(int i) {
        return nativeFlutterTextUtilsIsVariationSelector(i);
    }

    public void loadDartDeferredLibrary(int i, String[] strArr) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeLoadDartDeferredLibrary(this.nativeShellHolderId.longValue(), i, strArr);
    }

    public void loadLibrary(Context context) {
        String[] strArr;
        InputStream inputStream;
        InputStream inputStream2;
        FileOutputStream fileOutputStream;
        if (loadLibraryCalled) {
            Log.w(TAG, "FlutterJNI.loadLibrary called more than once");
        }
        o oVar = new o();
        n0 n0Var = new n0(24);
        n0 n0Var2 = new n0(10);
        g0 g0Var = new g0();
        g0Var.a = new HashSet();
        g0Var.b = n0Var;
        g0Var.c = n0Var2;
        g0Var.d = oVar;
        if (context == null) {
            throw new IllegalArgumentException("Given context is null");
        }
        if ("flutter".length() == 0) {
            throw new IllegalArgumentException("Given library is either null or empty");
        }
        g0Var.f("Beginning load of %s...", "flutter");
        n0 n0Var3 = (n0) g0Var.b;
        HashSet hashSet = (HashSet) g0Var.a;
        if (hashSet.contains("flutter")) {
            g0Var.f("%s already loaded previously!", "flutter");
        } else {
            p0 p0Var = null;
            try {
                n0Var3.getClass();
                System.loadLibrary("flutter");
                hashSet.add("flutter");
                g0Var.f("%s (%s) was loaded normally!", "flutter", null);
            } catch (UnsatisfiedLinkError e) {
                g0Var.f("Loading the library normally failed: %s", Log.getStackTraceString(e));
                g0Var.f("%s (%s) was not loaded normally, re-linking...", "flutter", null);
                File e2 = g0Var.e(context);
                if (!e2.exists()) {
                    File dir = context.getDir("lib", 0);
                    File e3 = g0Var.e(context);
                    n0Var3.getClass();
                    File[] listFiles = dir.listFiles(new ud(System.mapLibraryName("flutter")));
                    if (listFiles != null) {
                        for (File file : listFiles) {
                            if (!file.getAbsolutePath().equals(e3.getAbsolutePath())) {
                                file.delete();
                            }
                        }
                    }
                    n0 n0Var4 = (n0) g0Var.c;
                    String[] strArr2 = Build.SUPPORTED_ABIS;
                    if (strArr2.length <= 0) {
                        String str = Build.CPU_ABI2;
                        strArr2 = (str == null || str.length() == 0) ? new String[]{Build.CPU_ABI} : new String[]{Build.CPU_ABI, str};
                    }
                    String mapLibraryName = System.mapLibraryName("flutter");
                    n0Var4.getClass();
                    try {
                        p0 n = n0.n(context, strArr2, mapLibraryName, g0Var);
                        try {
                            if (n == null) {
                                try {
                                    strArr = n0.o(context, mapLibraryName);
                                } catch (Exception e4) {
                                    strArr = new String[]{e4.toString()};
                                }
                                throw new v2(mapLibraryName, strArr2, strArr);
                            }
                            ZipFile zipFile = (ZipFile) n.d;
                            int i = 0;
                            while (true) {
                                int i2 = i + 1;
                                if (i < 5) {
                                    g0Var.f("Found %s! Extracting...", mapLibraryName);
                                    try {
                                        if (e2.exists() || e2.createNewFile()) {
                                            try {
                                                inputStream2 = zipFile.getInputStream((ZipEntry) n.e);
                                                try {
                                                    fileOutputStream = new FileOutputStream(e2);
                                                    try {
                                                        try {
                                                            byte[] bArr = new byte[4096];
                                                            long j = 0;
                                                            while (true) {
                                                                int read = inputStream2.read(bArr);
                                                                if (read == -1) {
                                                                    break;
                                                                }
                                                                fileOutputStream.write(bArr, 0, read);
                                                                j += read;
                                                            }
                                                            fileOutputStream.flush();
                                                            fileOutputStream.getFD().sync();
                                                            if (j == e2.length()) {
                                                                n0.l(inputStream2);
                                                                n0.l(fileOutputStream);
                                                                e2.setReadable(true, false);
                                                                e2.setExecutable(true, false);
                                                                e2.setWritable(true);
                                                                break;
                                                            }
                                                        } catch (Throwable th) {
                                                            th = th;
                                                            inputStream = inputStream2;
                                                            n0.l(inputStream);
                                                            n0.l(fileOutputStream);
                                                            throw th;
                                                        }
                                                    } catch (FileNotFoundException | IOException unused) {
                                                    }
                                                } catch (FileNotFoundException unused2) {
                                                    fileOutputStream = null;
                                                    n0.l(inputStream2);
                                                    n0.l(fileOutputStream);
                                                    i = i2;
                                                } catch (IOException unused3) {
                                                    fileOutputStream = null;
                                                    n0.l(inputStream2);
                                                    n0.l(fileOutputStream);
                                                    i = i2;
                                                } catch (Throwable th2) {
                                                    th = th2;
                                                    inputStream = inputStream2;
                                                    fileOutputStream = null;
                                                    n0.l(inputStream);
                                                    n0.l(fileOutputStream);
                                                    throw th;
                                                }
                                            } catch (FileNotFoundException unused4) {
                                                inputStream2 = null;
                                            } catch (IOException unused5) {
                                                inputStream2 = null;
                                            } catch (Throwable th3) {
                                                th = th3;
                                                inputStream = null;
                                            }
                                            n0.l(inputStream2);
                                            n0.l(fileOutputStream);
                                        }
                                    } catch (IOException unused6) {
                                    }
                                    i = i2;
                                } else if (((o) g0Var.d) != null) {
                                    lambda$loadLibrary$0("FATAL! Couldn't extract the library from the APK!");
                                }
                            }
                            try {
                                zipFile.close();
                            } catch (IOException unused7) {
                            }
                        } catch (Throwable th4) {
                            th = th4;
                            p0Var = n;
                            if (p0Var != null) {
                                try {
                                    ((ZipFile) p0Var.d).close();
                                } catch (IOException unused8) {
                                }
                            }
                            throw th;
                        }
                    } catch (Throwable th5) {
                        th = th5;
                    }
                }
                String absolutePath = e2.getAbsolutePath();
                n0Var3.getClass();
                System.load(absolutePath);
                hashSet.add("flutter");
                g0Var.f("%s (%s) was re-linked!", "flutter", null);
            }
        }
        loadLibraryCalled = true;
    }

    public void markTextureFrameAvailable(long j) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeMarkTextureFrameAvailable(this.nativeShellHolderId.longValue(), j);
    }

    public void maybeResizeSurfaceView(int i, int i2) {
        boolean z;
        Iterator<t7> it = this.flutterUiResizeListeners.iterator();
        while (it.hasNext()) {
            Object obj = ((w7) it.next()).a.e;
            if (obj != null) {
                View view = (View) obj;
                ViewGroup.LayoutParams layoutParams = view.getLayoutParams();
                boolean z2 = true;
                if (view.getHeight() != i2) {
                    layoutParams.height = i2;
                    z = true;
                } else {
                    z = false;
                }
                if (view.getWidth() != i) {
                    layoutParams.width = i;
                } else {
                    z2 = z;
                }
                if (z2) {
                    view.setLayoutParams(layoutParams);
                }
            } else {
                Log.e("FlutterView", "Flutter engine view not set.");
            }
        }
    }

    public void notifyLowMemoryWarning() {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeNotifyLowMemoryWarning(this.nativeShellHolderId.longValue());
    }

    public void onBeginFrame() {
        ensureRunningOnMainThread();
        bd bdVar = this.platformViewsController;
        if (bdVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to begin the frame");
        }
        bdVar.t.clear();
        bdVar.u.clear();
    }

    public void onDisplayOverlaySurface(int i, int i2, int i3, int i4, int i5) {
        ensureRunningOnMainThread();
        bd bdVar = this.platformViewsController;
        if (bdVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to position an overlay surface");
        }
        SparseArray sparseArray = bdVar.o;
        if (sparseArray.get(i) == null) {
            throw new IllegalStateException("The overlay surface (id:" + i + ") doesn't exist");
        }
        bdVar.e();
        View view = (nc) sparseArray.get(i);
        if (view.getParent() == null) {
            bdVar.e.addView(view);
        }
        FrameLayout.LayoutParams layoutParams = new FrameLayout.LayoutParams(i4, i5);
        layoutParams.leftMargin = i2;
        layoutParams.topMargin = i3;
        view.setLayoutParams(layoutParams);
        view.setVisibility(0);
        view.bringToFront();
        bdVar.t.add(Integer.valueOf(i));
    }

    public void onDisplayPlatformView(int i, int i2, int i3, int i4, int i5, int i6, int i7, FlutterMutatorsStack flutterMutatorsStack) {
        ensureRunningOnMainThread();
        bd bdVar = this.platformViewsController;
        if (bdVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to position a platform view");
        }
        bdVar.e();
        if (bdVar.m.get(i) == null) {
            return;
        }
        o.a();
    }

    public void onDisplayPlatformView2(int i, int i2, int i3, int i4, int i5, int i6, int i7, FlutterMutatorsStack flutterMutatorsStack) {
        ensureRunningOnMainThread();
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to position a platform view");
        }
        if (adVar.i.get(i) == null) {
            return;
        }
        o.a();
    }

    /* JADX WARN: Code restructure failed: missing block: B:28:0x0066, code lost:
    
        if ((r0 != null ? r0.e() : false) != false) goto L32;
     */
    /*
        Code decompiled incorrectly, please refer to instructions dump.
        To view partially-correct add '--show-bad-code' argument
    */
    public void onEndFrame() {
        /*
            r5 = this;
            r5.ensureRunningOnMainThread()
            bd r5 = r5.platformViewsController
            if (r5 == 0) goto L6e
            boolean r0 = r5.r
            r1 = 1
            r2 = 0
            if (r0 == 0) goto L56
            java.util.HashSet r0 = r5.u
            boolean r0 = r0.isEmpty()
            if (r0 == 0) goto L56
            r5.r = r2
            y7 r0 = r5.e
            h7 r2 = new h7
            r2.<init>(r1, r5)
            c7 r5 = r0.d
            if (r5 != 0) goto L23
            goto L27
        L23:
            zd r1 = r0.f
            if (r1 != 0) goto L28
        L27:
            return
        L28:
            r0.e = r1
            r3 = 0
            r0.f = r3
            q6 r4 = r0.i
            io.flutter.embedding.engine.renderer.e r4 = r4.b
            if (r4 != 0) goto L4a
            r5.c()
            c7 r5 = r0.d
            if (r5 == 0) goto L46
            android.media.ImageReader r5 = r5.a
            r5.close()
            c7 r5 = r0.d
            r0.removeView(r5)
            r0.d = r3
        L46:
            r2.run()
            return
        L4a:
            r1.d()
            x7 r5 = new x7
            r5.<init>(r0, r4, r2)
            r4.a(r5)
            return
        L56:
            boolean r0 = r5.r
            if (r0 == 0) goto L69
            y7 r0 = r5.e
            c7 r0 = r0.d
            if (r0 == 0) goto L65
            boolean r0 = r0.e()
            goto L66
        L65:
            r0 = r2
        L66:
            if (r0 == 0) goto L69
            goto L6a
        L69:
            r1 = r2
        L6a:
            r5.d(r1)
            return
        L6e:
            java.lang.RuntimeException r5 = new java.lang.RuntimeException
            java.lang.String r0 = "platformViewsController must be set before attempting to end the frame"
            r5.<init>(r0)
            throw r5
        */
        throw new UnsupportedOperationException("Method not decompiled: io.flutter.embedding.engine.FlutterJNI.onEndFrame():void");
    }

    public void onFirstFrame() {
        ensureRunningOnMainThread();
        Iterator<s7> it = this.flutterUiDisplayListeners.iterator();
        while (it.hasNext()) {
            it.next().b();
        }
    }

    public void onRenderingStopped() {
        ensureRunningOnMainThread();
        Iterator<s7> it = this.flutterUiDisplayListeners.iterator();
        while (it.hasNext()) {
            it.next().a();
        }
    }

    public void onSurfaceChanged(int i, int i2) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeSurfaceChanged(this.nativeShellHolderId.longValue(), i, i2);
    }

    public void onSurfaceCreated(Surface surface) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeSurfaceCreated(this.nativeShellHolderId.longValue(), surface);
    }

    public void onSurfaceDestroyed() {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        onRenderingStopped();
        nativeSurfaceDestroyed(this.nativeShellHolderId.longValue());
    }

    public void onSurfaceWindowChanged(Surface surface) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeSurfaceWindowChanged(this.nativeShellHolderId.longValue(), surface);
    }

    public void onVsync(long j, long j2, long j3) {
        nativeOnVsync(j, j2, j3);
    }

    public long performNativeAttach(FlutterJNI flutterJNI) {
        return nativeAttach(flutterJNI);
    }

    public void prefetchDefaultFontManager() {
        if (prefetchDefaultFontManagerCalled) {
            Log.w(TAG, "FlutterJNI.prefetchDefaultFontManager called more than once");
        }
        nativePrefetchDefaultFontManager();
        prefetchDefaultFontManagerCalled = true;
    }

    public void registerImageTexture(long j, TextureRegistry$ImageConsumer textureRegistry$ImageConsumer, boolean z) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeRegisterImageTexture(this.nativeShellHolderId.longValue(), j, new WeakReference<>(textureRegistry$ImageConsumer), z);
    }

    public void registerTexture(long j, SurfaceTextureWrapper surfaceTextureWrapper) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeRegisterTexture(this.nativeShellHolderId.longValue(), j, new WeakReference<>(surfaceTextureWrapper));
    }

    public void removeEngineLifecycleListener(p6 p6Var) {
        ensureRunningOnMainThread();
        this.engineLifecycleListeners.remove(p6Var);
    }

    public void removeIsDisplayingFlutterUiListener(s7 s7Var) {
        ensureRunningOnMainThread();
        this.flutterUiDisplayListeners.remove(s7Var);
    }

    public void removeResizingFlutterUiListener(t7 t7Var) {
        ensureRunningOnMainThread();
        this.flutterUiResizeListeners.remove(t7Var);
    }

    public void requestDartDeferredLibrary(int i) {
        Log.e(TAG, "No DeferredComponentManager found. Android setup must be completed before using split AOT deferred components.");
    }

    public void runBundleAndSnapshotFromLibrary(String str, String str2, String str3, AssetManager assetManager, List<String> list, long j) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeRunBundleAndSnapshotFromLibrary(this.nativeShellHolderId.longValue(), str, str2, str3, assetManager, list, j);
    }

    public void scheduleFrame() {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeScheduleFrame(this.nativeShellHolderId.longValue());
    }

    public void setAccessibilityDelegate(f7 f7Var) {
        ensureRunningOnMainThread();
        this.accessibilityDelegate = f7Var;
    }

    public void setAccessibilityFeatures(int i) {
        ensureRunningOnMainThread();
        if (isAttached()) {
            setAccessibilityFeaturesInNative(i);
        }
    }

    public void setAccessibilityFeaturesInNative(int i) {
        nativeSetAccessibilityFeatures(this.nativeShellHolderId.longValue(), i);
    }

    public void setAsyncWaitForVsyncDelegate(g7 g7Var) {
        asyncWaitForVsyncDelegate = g7Var;
    }

    public void setDeferredComponentManager(m4 m4Var) {
        ensureRunningOnMainThread();
        if (m4Var != null) {
            m4Var.a();
        }
    }

    public void setLocalizationPlugin(ib ibVar) {
        ensureRunningOnMainThread();
        this.localizationPlugin = ibVar;
    }

    public void setPlatformMessageHandler(mc mcVar) {
        ensureRunningOnMainThread();
        this.platformMessageHandler = mcVar;
    }

    public void setPlatformViewsController(bd bdVar) {
        ensureRunningOnMainThread();
        this.platformViewsController = bdVar;
    }

    public void setPlatformViewsController2(ad adVar) {
        ensureRunningOnMainThread();
        this.platformViewsController2 = adVar;
    }

    public void setRefreshRateFPS(float f) {
        refreshRateFPS = f;
        updateRefreshRate();
    }

    public void setSemanticsEnabled(boolean z) {
        ensureRunningOnMainThread();
        if (isAttached()) {
            setSemanticsEnabledInNative(z);
        }
    }

    public void setSemanticsEnabledInNative(boolean z) {
        nativeSetSemanticsEnabled(this.nativeShellHolderId.longValue(), z);
    }

    public void setSemanticsTreeEnabled(boolean z) {
        ensureRunningOnMainThread();
        f7 f7Var = this.accessibilityDelegate;
        if (f7Var == null || z) {
            return;
        }
        b bVar = ((a) f7Var).a;
        bVar.g.clear();
        a0 a0Var = bVar.i;
        if (a0Var != null) {
            bVar.g(a0Var.b, 65536);
        }
        bVar.i = null;
        bVar.o = null;
        bVar.i(0, 1);
    }

    public void setSettingsChannel(ve veVar) {
        ensureRunningOnMainThread();
        this.settingsChannel = veVar;
    }

    public void setViewportMetrics(float f, int i, int i2, int i3, int i4, int i5, int i6, int i7, int i8, int i9, int i10, int i11, int i12, int i13, int i14, int i15, int[] iArr, int[] iArr2, int[] iArr3, int i16, int i17, int i18, int i19, int i20, int i21, int i22, int i23) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeSetViewportMetrics(this.nativeShellHolderId.longValue(), f, i, i2, i3, i4, i5, i6, i7, i8, i9, i10, i11, i12, i13, i14, i15, iArr, iArr2, iArr3, i16, i17, i18, i19, i20, i21, i22, i23);
    }

    public void showOverlaySurface2() {
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("platformViewsController must be set before attempting to destroy an overlay surface");
        }
        if (adVar.n == null) {
            return;
        }
        SurfaceControl.Transaction g = b7.g();
        adVar.k.add(g);
        g.setVisibility(adVar.n, true);
    }

    public FlutterJNI spawn(String str, String str2, String str3, List<String> list, long j) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        FlutterJNI nativeSpawn = nativeSpawn(this.nativeShellHolderId.longValue(), str, str2, str3, list, j);
        Long l = nativeSpawn.nativeShellHolderId;
        if ((l == null || l.longValue() == 0) ? false : true) {
            return nativeSpawn;
        }
        o.b("Failed to spawn new JNI connected shell from existing shell.");
        return null;
    }

    public void swapTransactions() {
        ad adVar = this.platformViewsController2;
        if (adVar == null) {
            throw new RuntimeException("");
        }
        synchronized (adVar) {
            adVar.l.clear();
            adVar.l.addAll(adVar.k);
            adVar.k.clear();
        }
    }

    public void unregisterTexture(long j) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeUnregisterTexture(this.nativeShellHolderId.longValue(), j);
    }

    public void updateDisplayMetrics(int i, float f, float f2, float f3) {
        displayWidth = f;
        displayHeight = f2;
        displayDensity = f3;
        if (loadLibraryCalled) {
            nativeUpdateDisplayMetrics(this.nativeShellHolderId.longValue());
        }
    }

    public void updateJavaAssetManager(AssetManager assetManager, String str) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeUpdateJavaAssetManager(this.nativeShellHolderId.longValue(), assetManager, str);
    }

    public void updateRefreshRate() {
        if (loadLibraryCalled) {
            nativeUpdateRefreshRate(refreshRateFPS);
        }
    }

    public void dispatchSemanticsAction(int i, t tVar) {
        dispatchSemanticsAction(i, tVar, null);
    }

    public void dispatchSemanticsAction(int i, int i2, ByteBuffer byteBuffer, int i3) {
        ensureRunningOnMainThread();
        ensureAttachedToNative();
        nativeDispatchSemanticsAction(this.nativeShellHolderId.longValue(), i, i2, byteBuffer, i3);
    }

    /* JADX INFO: Access modifiers changed from: private */
    public static /* synthetic */ void lambda$loadLibrary$0(String str) {
    }
}
