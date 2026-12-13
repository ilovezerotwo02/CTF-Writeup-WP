package ctf.blueshark.rasp;

/* loaded from: SharkRasp.class */
public final class SharkRasp {
    private static final java.util.Set<java.lang.String> GUARDED = java.util.Set.of((java.lang.Object[]) new java.lang.String[]{"java/lang/ProcessBuilder", "java/lang/ProcessImpl", "java/lang/UNIXProcess", "java/lang/Runtime", "java/lang/reflect/Method", "java/lang/reflect/Field", "java/lang/invoke/MethodHandles$Lookup", "java/io/FileOutputStream", "java/io/FileInputStream", "java/io/FileWriter", "java/io/RandomAccessFile", "java/nio/file/Files", "sun/nio/fs/UnixChannelFactory", "java/net/Socket", "java/net/URL", "java/net/URLClassLoader", "javax/script/ScriptEngineManager", "jdk/internal/misc/Unsafe", "sun/misc/Unsafe"});
    private static final java.lang.ThreadLocal<java.lang.Boolean> HIT = new java.lang.ThreadLocal<>();

    public static void premain(java.lang.String args, java.lang.instrument.Instrumentation inst) {
        inst.addTransformer(new ctf.blueshark.rasp.SharkRasp.Guard(), true);
    }

    public static void agentmain(java.lang.String args, java.lang.instrument.Instrumentation inst) {
        premain(args, inst);
    }

    public static void check(java.lang.String what) {
        check(null, what);
    }

    public static void check(java.lang.Object receiver, java.lang.String what) {
        if (trusted()) {
            return;
        }
        if (inBookThree() && moduleTool(receiver, what)) {
        } else {
            throw new java.lang.SecurityException("shark-rasp: text only, refused " + what);
        }
    }

    public static boolean hitHidden() {
        return java.lang.Boolean.TRUE.equals(HIT.get());
    }

    public static void resetHidden() {
        HIT.set(java.lang.Boolean.FALSE);
    }

    private static boolean inBookThree() {
        for (java.lang.StackTraceElement frame : java.lang.Thread.currentThread().getStackTrace()) {
            if ("ctf.blueshark.book.ModuleGate".equals(frame.getClassName()) && "examine".equals(frame.getMethodName())) {
                return true;
            }
        }
        return false;
    }

    private static boolean moduleTool(java.lang.Object receiver, java.lang.String what) {
        if (receiver instanceof java.lang.reflect.Method) {
            java.lang.reflect.Method method = (java.lang.reflect.Method) receiver;
            java.lang.String owner = method.getDeclaringClass().getName();
            if (!ctf.blueshark.book.ModuleGate.TARGET.equals(owner) || !ctf.blueshark.book.ModuleGate.METHOD.equals(method.getName())) {
                return "java.lang.invoke.MethodHandles$Lookup".equals(owner) || "sun.misc.Unsafe".equals(owner);
            }
            HIT.set(java.lang.Boolean.TRUE);
            return true;
        }
        if (!(receiver instanceof java.lang.reflect.Field)) {
            return "sun/misc/Unsafe#getObject".equals(what) || "java/lang/invoke/MethodHandles$Lookup#findVirtual".equals(what);
        }
        java.lang.reflect.Field field = (java.lang.reflect.Field) receiver;
        return "sun.misc.Unsafe".equals(field.getDeclaringClass().getName()) && "theUnsafe".equals(field.getName());
    }

    private static boolean trusted() {
        for (java.lang.StackTraceElement frame : java.lang.Thread.currentThread().getStackTrace()) {
            java.lang.String name = frame.getClassName();
            if (!name.startsWith("java.") && !name.startsWith("jdk.") && !name.startsWith("sun.") && !name.startsWith("com.sun.") && !name.startsWith("org.eclipse.jetty.") && !name.startsWith("jakarta.") && !name.startsWith("ctf.blueshark.")) {
                return false;
            }
        }
        return true;
    }

    /* loaded from: SharkRasp$Guard.class */
    private static final class Guard implements java.lang.instrument.ClassFileTransformer {
        private Guard() {
        }

        public byte[] transform(java.lang.Module module, java.lang.ClassLoader loader, java.lang.String className, java.lang.Class<?> classBeingRedefined, java.security.ProtectionDomain domain, byte[] buf) {
            if (className == null || !ctf.blueshark.rasp.SharkRasp.GUARDED.contains(className)) {
                return null;
            }
            try {
                return ctf.blueshark.rasp.Injector.guard(className, buf);
            } catch (java.lang.Throwable th) {
                return null;
            }
        }
    }
}
