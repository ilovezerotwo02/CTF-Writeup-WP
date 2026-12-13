package defpackage;

import java.util.Arrays;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/* compiled from: r8-map-id-1b647683b98de18bee28515fc49c99e01158f1863885cc5405d7f0cacc8a3a6d */
/* loaded from: classes.dex */
public abstract class v6 {
    public static final u6 a;
    public static final u6 b;
    public static final u6 c;
    public static final u6 d;
    public static final u6 e;
    public static final u6 f;
    public static final u6 g;
    public static final u6 h;
    public static final u6 i;
    public static final u6 j;
    public static final List k;
    public static final List l;
    public static final t6 m;
    public static final Map n;

    static {
        u6 u6Var = new u6("--aot-shared-library-name=", "AOTSharedLibraryName");
        a = u6Var;
        u6 u6Var2 = new u6("--aot-shared-library-name=", "aot-shared-library-name", "io.flutter.embedding.engine.loader.FlutterLoader.", true);
        b = u6Var2;
        u6 u6Var3 = new u6("--flutter-assets-dir=", "FlutterAssetsDir");
        c = u6Var3;
        u6 u6Var4 = new u6("--flutter-assets-dir=", "flutter-assets-dir", "io.flutter.embedding.engine.loader.FlutterLoader.", true);
        d = u6Var4;
        u6 u6Var5 = new u6("--old-gen-heap-size=", "OldGenHeapSize");
        e = u6Var5;
        u6 u6Var6 = new u6("--enable-impeller=", "EnableImpeller");
        u6 u6Var7 = new u6("--impeller-backend=", "ImpellerBackend");
        u6 u6Var8 = new u6("--enable-dart-profiling", "EnableDartProfiling");
        u6 u6Var9 = new u6("--profile-startup", "ProfileStartup");
        u6 u6Var10 = new u6("--trace-startup", "TraceStartup");
        u6 u6Var11 = new u6("--merged-platform-ui-thread", "MergedPlatformUIThread");
        u6 u6Var12 = new u6("--vm-snapshot-data=", "VmSnapshotData");
        f = u6Var12;
        u6 u6Var13 = new u6("--isolate-snapshot-data=", "IsolateSnapshotData");
        g = u6Var13;
        u6 u6Var14 = new u6("--enable-hcpp-and-surface-control", "EnableHcpp");
        u6 u6Var15 = new u6("--enable-flutter-gpu", "EnableFlutterGPU");
        u6 u6Var16 = new u6("--impeller-lazy-shader-mode", "ImpellerLazyShaderInitialization");
        u6 u6Var17 = new u6("--impeller-antialias-lines", "ImpellerAntialiasLines");
        u6 u6Var18 = new u6(0, "--enable-opengl-gpu-tracing", "EnableOpenGLGPUTracing");
        u6 u6Var19 = new u6(0, "--enable-vulkan-gpu-tracing", "EnableVulkanGPUTracing");
        u6 u6Var20 = new u6(0, "--skia-deterministic-rendering", "SkiaDeterministicRendering");
        u6 u6Var21 = new u6(0, "--enable-software-rendering", "EnableSoftwareRendering");
        h = u6Var21;
        u6 u6Var22 = new u6(0, "--use-test-fonts", "UseTestFonts");
        u6 u6Var23 = new u6(0, "--vm-service-port=", "VMServicePort");
        u6 u6Var24 = new u6(0, "--enable-vulkan-validation", "EnableVulkanValidation");
        u6 u6Var25 = new u6(0, "--test-flag", "TestFlag");
        i = u6Var25;
        u6 u6Var26 = new u6(0, "--leak-vm=", "LeakVM");
        j = u6Var26;
        u6 u6Var27 = new u6(0, "--start-paused", "StartPaused");
        u6 u6Var28 = new u6(0, "--disable-service-auth-codes", "DisableServiceAuthCodes");
        u6 u6Var29 = new u6(0, "--disable-service-origin-check", "DisableServiceOriginCheck");
        u6 u6Var30 = new u6(0, "--endless-trace-buffer", "EndlessTraceBuffer");
        u6 u6Var31 = new u6(0, "--trace-skia", "TraceSkia");
        u6 u6Var32 = new u6(0, "--trace-skia-allowlist=", "TraceSkiaAllowList");
        u6 u6Var33 = new u6(0, "--trace-systrace", "TraceSystrace");
        u6 u6Var34 = new u6(0, "--trace-to-file=", "TraceToFile");
        u6 u6Var35 = new u6(0, "--profile-microtasks", "ProfileMicrotasks");
        u6 u6Var36 = new u6(0, "--dump-skp-on-shader-compilation", "DumpSkpOnShaderCompilation");
        u6 u6Var37 = new u6(0, "--purge-persistent-cache", "PurgePersistentCache");
        u6 u6Var38 = new u6(0, "--verbose-logging", "VerboseLogging");
        u6 u6Var39 = new u6(0, "--dart-flags=", "DartFlags");
        u6 u6Var40 = new u6(0, "--no-enable-merged-platform-ui-thread", "DisableMergedPlatformUIThread");
        List<u6> unmodifiableList = Collections.unmodifiableList(Arrays.asList(u6Var23, u6Var22, u6Var21, u6Var20, u6Var, u6Var3, u6Var6, u6Var7, u6Var24, u6Var27, u6Var28, u6Var29, u6Var30, u6Var8, u6Var9, u6Var31, u6Var32, u6Var33, u6Var34, u6Var35, u6Var36, u6Var38, u6Var39, u6Var11, u6Var40, u6Var2, u6Var4, u6Var5, u6Var12, u6Var13, u6Var37, u6Var10, u6Var26, u6Var25, u6Var15, u6Var16, u6Var17, u6Var18, u6Var19, u6Var14));
        k = unmodifiableList;
        l = Collections.unmodifiableList(Arrays.asList(u6Var40));
        t6 t6Var = new t6();
        t6Var.put(u6Var2, u6Var);
        t6Var.put(u6Var4, u6Var3);
        m = t6Var;
        HashMap hashMap = new HashMap(unmodifiableList.size());
        HashMap hashMap2 = new HashMap(unmodifiableList.size());
        for (u6 u6Var41 : unmodifiableList) {
            hashMap.put(u6Var41.a, u6Var41);
            hashMap2.put(u6Var41.b, u6Var41);
        }
        n = Collections.unmodifiableMap(hashMap);
        Collections.unmodifiableMap(hashMap2);
    }

    public static u6 a(String str) {
        int indexOf = str.indexOf(61);
        if (indexOf != -1) {
            str = str.substring(0, indexOf + 1);
        }
        u6 u6Var = (u6) n.get(str);
        u6 u6Var2 = (u6) m.get(u6Var);
        return u6Var2 != null ? u6Var2 : u6Var;
    }
}
