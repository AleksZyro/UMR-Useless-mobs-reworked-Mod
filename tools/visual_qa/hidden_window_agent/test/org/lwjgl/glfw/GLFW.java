package org.lwjgl.glfw;

/** No native calls: an executable contract fixture, not the real GLFW library. */
public final class GLFW {
    public static final java.util.Map<Integer, Integer> hints = new java.util.HashMap<>();
    public static int exposedCalls;
    public static void glfwWindowHint(int key, int value) { hints.put(key, value); }
    public static long nglfwCreateWindow(int width, int height, long title, long monitor, long share) {
        if (hints.getOrDefault(0x20004, 1) != 0 || hints.getOrDefault(0x20001, 1) != 0
                || hints.getOrDefault(0x2000C, 1) != 0) throw new AssertionError("Unsafe hints");
        if (monitor != 0) throw new AssertionError("Fullscreen monitor leaked");
        return width + height + title + share;
    }
    public static void glfwShowWindow(long window) { exposedCalls++; }
    public static void glfwFocusWindow(long window) { exposedCalls++; }
    public static void glfwRestoreWindow(long window) { exposedCalls++; }
    public static void glfwMaximizeWindow(long window) { exposedCalls++; }
    public static void glfwRequestWindowAttention(long window) { exposedCalls++; }
    public static void glfwSetWindowMonitor(long window, long monitor, int x, int y, int w, int h, int hz) { exposedCalls++; }
    public static int unrelatedMethod() { return 42; }
}
