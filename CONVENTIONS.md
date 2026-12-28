# James Project Conventions

## Banned APIs

This section describes APIs (including, for example, but not limited to: classes, functions and methods), the use of which, is strictly prohibited due to causing silent bugs, crashes or very-difficult-to-debug behaviour, or causing incorrect behaviour. Any commits or diffs that contain use of these APIs will be instantly rejected.

**pygame.Window.get_surface()** (applicable to Pygame-CE)

Do not call this method on OpenGL windows, as it breaks rendering and prevents the front buffer from being shown to the screen window. It can interfere with rendering and invalidate the expected rendering behaviour.

Since James is intended to support OpenGL windows, it is strictly off-limits.
