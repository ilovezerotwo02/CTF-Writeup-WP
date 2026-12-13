package ctf.blueshark.rasp;

/* loaded from: Injector.class */
final class Injector implements org.objectweb.asm.Opcodes {
    private static final java.util.Map<java.lang.String, java.util.Set<java.lang.String>> SINKS = java.util.Map.ofEntries(java.util.Map.entry("java/lang/ProcessBuilder", java.util.Set.of("start")), java.util.Map.entry("java/lang/ProcessImpl", java.util.Set.of("<init>", "forkAndExec")), java.util.Map.entry("java/lang/UNIXProcess", java.util.Set.of("<init>", "forkAndExec")), java.util.Map.entry("java/lang/Runtime", java.util.Set.of("exec", "load", "loadLibrary")), java.util.Map.entry("java/lang/reflect/Method", java.util.Set.of("invoke")), java.util.Map.entry("java/lang/reflect/Field", java.util.Set.of("get", "set")), java.util.Map.entry("java/net/URLClassLoader", java.util.Set.of("<init>", "findClass", "defineClass")), java.util.Map.entry("java/lang/invoke/MethodHandles$Lookup", java.util.Set.of("defineClass", "findSpecial", "findVirtual", "findStatic", "findGetter", "findSetter")), java.util.Map.entry("java/io/FileOutputStream", java.util.Set.of("<init>", "write")), java.util.Map.entry("java/io/FileInputStream", java.util.Set.of("<init>", "read", "readAllBytes")), java.util.Map.entry("java/io/FileWriter", java.util.Set.of("<init>")), java.util.Map.entry("java/io/RandomAccessFile", java.util.Set.of("<init>")), java.util.Map.entry("java/nio/file/Files", java.util.Set.of("newOutputStream", "write", "copy", "move", "createFile", "writeString")), java.util.Map.entry("sun/nio/fs/UnixChannelFactory", java.util.Set.of("newFileChannel", "newOutputStream")), java.util.Map.entry("java/net/Socket", java.util.Set.of("connect")), java.util.Map.entry("java/net/URL", java.util.Set.of("openConnection", "openStream")), java.util.Map.entry("javax/script/ScriptEngineManager", java.util.Set.of("<init>", "getEngineByName")), java.util.Map.entry("jdk/internal/misc/Unsafe", java.util.Set.of("getObject", "getObjectVolatile", "putObject", "putObjectVolatile", "getLong", "getLongVolatile", "getInt", "getIntVolatile", "defineClass", "allocateInstance")), java.util.Map.entry("sun/misc/Unsafe", java.util.Set.of("getObject", "getObjectVolatile", "putObject", "putObjectVolatile", "getLong", "getLongVolatile", "getInt", "getIntVolatile", "defineClass", "allocateInstance")));

    private Injector() {
    }

    static byte[] guard(final java.lang.String internal, byte[] original) {
        final java.util.Set<java.lang.String> names = SINKS.get(internal);
        if (names == null) {
            return null;
        }
        org.objectweb.asm.ClassReader reader = new org.objectweb.asm.ClassReader(original);
        org.objectweb.asm.ClassWriter writer = new org.objectweb.asm.ClassWriter(reader, 2);
        reader.accept(new org.objectweb.asm.ClassVisitor(589824, writer) { // from class: ctf.blueshark.rasp.Injector.1
            public org.objectweb.asm.MethodVisitor visitMethod(int access, java.lang.String name, java.lang.String descriptor, java.lang.String signature, java.lang.String[] exceptions) {
                org.objectweb.asm.MethodVisitor mv = super.visitMethod(access, name, descriptor, signature, exceptions);
                if (mv == null || (access & 1280) != 0 || !names.contains(name)) {
                    return mv;
                }
                final java.lang.String label = internal + "#" + name;
                final boolean withReceiver = ("java/lang/reflect/Method".equals(internal) && "invoke".equals(name)) || ("java/lang/reflect/Field".equals(internal) && "get".equals(name));
                return new org.objectweb.asm.MethodVisitor(this, 589824, mv) { // from class: ctf.blueshark.rasp.Injector.1.1
                    private boolean done;

                    public void visitCode() {
                        super.visitCode();
                        inject();
                    }

                    private void inject() {
                        java.lang.String str;
                        if (this.done) {
                            return;
                        }
                        this.done = true;
                        if (withReceiver) {
                            super.visitVarInsn(25, 0);
                        }
                        super.visitLdcInsn(label);
                        if (withReceiver) {
                            str = "(Ljava/lang/Object;Ljava/lang/String;)V";
                        } else {
                            str = "(Ljava/lang/String;)V";
                        }
                        super.visitMethodInsn(184, "ctf/blueshark/rasp/SharkRasp", "check", str, false);
                    }
                };
            }
        }, 8);
        return writer.toByteArray();
    }
}
