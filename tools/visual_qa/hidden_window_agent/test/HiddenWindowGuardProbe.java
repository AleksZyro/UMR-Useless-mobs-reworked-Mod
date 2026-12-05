import java.nio.file.Files;
import java.nio.file.Path;
import org.objectweb.asm.*;
import umr.qa.HiddenWindowAgent;

public final class HiddenWindowGuardProbe {
    static final class IsolatedLoader extends ClassLoader {
        Class<?> define(byte[] bytes) { return defineClass("org.lwjgl.glfw.GLFW", bytes, 0, bytes.length); }
    }
    public static void main(String[] args) throws Exception {
        byte[] original = Files.readAllBytes(Path.of(args[0]));
        byte[] guarded = HiddenWindowAgent.guard(original);
        Class<?> fixture = new IsolatedLoader().define(guarded);
        Object value = fixture.getMethod("nglfwCreateWindow", int.class, int.class, long.class, long.class, long.class)
                .invoke(null, 320, 240, 7L, 987L, 3L);
        if (!value.equals(570L)) throw new AssertionError("Creation parameters changed");
        for (String name : new String[] {"glfwShowWindow", "glfwFocusWindow", "glfwRestoreWindow",
                "glfwMaximizeWindow", "glfwRequestWindowAttention"}) {
            fixture.getMethod(name, long.class).invoke(null, 1L);
        }
        fixture.getMethod("glfwSetWindowMonitor", long.class, long.class, int.class, int.class,
                int.class, int.class, int.class).invoke(null, 1L, 9L, 0, 0, 640, 480, 60);
        if (fixture.getField("exposedCalls").getInt(null) != 0) throw new AssertionError("Visibility call leaked");
        if (!fixture.getMethod("unrelatedMethod").invoke(null).equals(42)) throw new AssertionError("Unrelated code changed");

        ClassWriter broken = new ClassWriter(0);
        new ClassReader(original).accept(new ClassVisitor(Opcodes.ASM9, broken) {
            public MethodVisitor visitMethod(int a, String n, String d, String s, String[] e) {
                return n.equals("glfwFocusWindow") ? null : super.visitMethod(a, n, d, s, e);
            }
        }, 0);
        try { HiddenWindowAgent.guard(broken.toByteArray()); throw new AssertionError("Missing hook accepted"); }
        catch (IllegalStateException expected) { }
        System.out.println("HIDDEN_WINDOW_CONTRACT_PASS");
    }
}
