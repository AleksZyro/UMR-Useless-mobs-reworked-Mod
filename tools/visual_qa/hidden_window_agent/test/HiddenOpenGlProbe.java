import java.nio.ByteBuffer;
import org.lwjgl.BufferUtils;
import org.lwjgl.glfw.GLFW;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;

/** Real native hidden-window test; the guard must load before any window is created. */
public final class HiddenOpenGlProbe {
    public static void main(String[] args) {
        System.out.println("GLFW_VERSION " + GLFW.glfwGetVersionString());
        if (!Boolean.getBoolean("umr.qa.hidden.guard.installed"))
            throw new IllegalStateException("Guard missing; no window will be created");
        if (!GLFW.glfwInit()) throw new IllegalStateException("GLFW init failed");
        long window = 0;
        try {
            GLFW.glfwDefaultWindowHints();
            // Deliberately request unsafe hints: the native-entry guard must override them.
            GLFW.glfwWindowHint(GLFW.GLFW_VISIBLE, GLFW.GLFW_TRUE);
            GLFW.glfwWindowHint(GLFW.GLFW_FOCUSED, GLFW.GLFW_TRUE);
            window = GLFW.glfwCreateWindow(64, 64, "UMR hidden QA probe", 0, 0);
            if (window == 0) throw new IllegalStateException("Hidden context creation failed");
            assertHidden(window);
            GLFW.glfwShowWindow(window);
            GLFW.glfwFocusWindow(window);
            GLFW.glfwRestoreWindow(window);
            GLFW.glfwMaximizeWindow(window);
            GLFW.glfwRequestWindowAttention(window);
            GLFW.glfwSetWindowMonitor(window, GLFW.glfwGetPrimaryMonitor(), 0, 0, 64, 64, 60);
            GLFW.glfwPollEvents();
            assertHidden(window);
            GLFW.glfwMakeContextCurrent(window);
            GL.createCapabilities();
            GL11.glClearColor(0.25F, 0.5F, 0.75F, 1.0F);
            GL11.glClear(GL11.GL_COLOR_BUFFER_BIT);
            ByteBuffer pixel = BufferUtils.createByteBuffer(4);
            GL11.glReadPixels(0, 0, 1, 1, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, pixel);
            for (int i = 0; i < 3; i++) {
                int expected = new int[] {64, 128, 191}[i];
                if (Math.abs(Byte.toUnsignedInt(pixel.get(i)) - expected) > 1)
                    throw new AssertionError("Hidden framebuffer readback failed");
            }
            System.out.println("HIDDEN_OPENGL_PASS visible=0 focused=0 monitor=0 rgb=64,128,191");
        } finally {
            if (window != 0) GLFW.glfwDestroyWindow(window);
            GLFW.glfwTerminate();
        }
    }
    private static void assertHidden(long window) {
        if (GLFW.glfwGetWindowAttrib(window, GLFW.GLFW_VISIBLE) != 0
                || GLFW.glfwGetWindowAttrib(window, GLFW.GLFW_FOCUSED) != 0
                || GLFW.glfwGetWindowMonitor(window) != 0)
            throw new AssertionError("Window was not hidden, unfocused and windowed");
    }
}
