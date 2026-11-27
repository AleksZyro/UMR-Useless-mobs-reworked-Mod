package umr.qa;

import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.security.ProtectionDomain;
import java.util.Set;
import org.objectweb.asm.*;

/** Local QA launch helper only. Never attach to existing processes or ship with UMR. */
public final class HiddenWindowAgent {
    private static final String GLFW = "org/lwjgl/glfw/GLFW";
    private static final Set<String> BLOCKED = Set.of("glfwShowWindow", "glfwFocusWindow",
            "glfwRestoreWindow", "glfwMaximizeWindow", "glfwRequestWindowAttention",
            "glfwSetWindowMonitor");

    public static void premain(String ignored, Instrumentation instrumentation) {
        if (!Boolean.getBoolean("umr.qa.hidden")) {
            throw new IllegalStateException("HiddenWindowAgent requires explicit -Dumr.qa.hidden=true");
        }
        for (Class<?> loaded : instrumentation.getAllLoadedClasses()) {
            if (loaded.getName().equals("org.lwjgl.glfw.GLFW")) {
                throw new IllegalStateException("GLFW already loaded: refusing unprotected launch");
            }
        }
        instrumentation.addTransformer(new ClassFileTransformer() {
            @Override
            public byte[] transform(ClassLoader loader, String name, Class<?> type,
                                    ProtectionDomain domain, byte[] bytes) {
                if (!GLFW.equals(name)) return null;
                try {
                    byte[] guarded = guard(bytes);
                    System.setProperty("umr.qa.hidden.guard.installed", "true");
                    System.err.println("UMR_HIDDEN_WINDOW_GUARD_INSTALLED");
                    return guarded;
                } catch (Throwable failure) {
                    // Transformer exceptions normally fall back to the ORIGINAL class.
                    // Stop this test JVM instead; never continue with visible windows.
                    System.err.println("UMR_HIDDEN_WINDOW_GUARD_FAILED " + failure);
                    Runtime.getRuntime().halt(78);
                    return null;
                }
            }
        });
    }

    public static byte[] guard(byte[] bytes) {
        ClassReader reader = new ClassReader(bytes);
        if (!GLFW.equals(reader.getClassName())) throw new IllegalArgumentException("Not GLFW");
        ClassWriter writer = new ClassWriter(reader, ClassWriter.COMPUTE_MAXS);
        int[] guarded = {0};
        reader.accept(new ClassVisitor(Opcodes.ASM9, writer) {
            @Override
            public MethodVisitor visitMethod(int access, String name, String descriptor,
                                             String signature, String[] exceptions) {
                MethodVisitor delegate = super.visitMethod(access, name, descriptor, signature, exceptions);
                if (BLOCKED.contains(name)) {
                    String expected = name.equals("glfwSetWindowMonitor") ? "(JJIIIII)V" : "(J)V";
                    if (!descriptor.equals(expected) || (access & Opcodes.ACC_STATIC) == 0)
                        throw new IllegalStateException("Unexpected GLFW signature: " + name + descriptor);
                    guarded[0]++;
                    delegate.visitCode();
                    delegate.visitInsn(Opcodes.RETURN);
                    delegate.visitMaxs(0, 0);
                    delegate.visitEnd();
                    return null;
                }
                if (name.equals("nglfwCreateWindow")) {
                    if (!descriptor.equals("(IIJJJ)J") || (access & Opcodes.ACC_STATIC) == 0)
                        throw new IllegalStateException("Unexpected window creation signature");
                    guarded[0]++;
                    return new MethodVisitor(Opcodes.ASM9, delegate) {
                        @Override
                        public void visitCode() {
                            super.visitCode();
                            // GLFW 3.3: VISIBLE, FOCUSED, FOCUS_ON_SHOW. Applied
                            // immediately before native creation, after any default hints.
                            for (int hint : new int[] {0x20004, 0x20001, 0x2000C}) {
                                visitLdcInsn(hint);
                                visitInsn(Opcodes.ICONST_0);
                                visitMethodInsn(Opcodes.INVOKESTATIC, GLFW, "glfwWindowHint", "(II)V", false);
                            }
                            visitInsn(Opcodes.LCONST_0);
                            visitVarInsn(Opcodes.LSTORE, 4); // monitor: forbid fullscreen creation
                        }
                    };
                }
                return delegate;
            }
        }, 0);
        if (guarded[0] != 7) throw new IllegalStateException("Expected 7 GLFW hooks, found " + guarded[0]);
        return writer.toByteArray();
    }
}
