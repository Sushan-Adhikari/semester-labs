import glfw
from OpenGL.GL import *
from OpenGL.GLU import *

# Ellipse parameters
xc, yc = 0, 0  # Center of the ellipse
rx, ry = 60, 75  # Radii of the ellipse

def plot_ellipse_points(xc, yc, x, y):
    """
    Plot the four symmetrical points of the ellipse.
    """
    glVertex2f(xc + x, yc + y)
    glVertex2f(xc - x, yc + y)
    glVertex2f(xc + x, yc - y)
    glVertex2f(xc - x, yc - y)

def midpoint_ellipse_drawing():
    """
    Implement the Midpoint Ellipse Drawing Algorithm.
    """
    x, y = 0, ry
    # Region 1 decision parameter
    p1 = ry**2 - (rx**2 * ry) + (rx**2 / 4)

    glBegin(GL_POINTS)
    # Plot the initial points for region 1
    while (2 * ry**2 * x) < (2 * rx**2 * y):
        plot_ellipse_points(xc, yc, x, y)
        x += 1
        if p1 < 0:  # Midpoint is inside the ellipse
            p1 += 2 * ry**2 * x + ry**2
        else:  # Midpoint is outside the ellipse
            y -= 1
            p1 += 2 * ry**2 * x - 2 * rx**2 * y + ry**2

    # Region 2 decision parameter
    p2 = (ry**2 * (x + 0.5)**2) + (rx**2 * (y - 1)**2) - (rx**2 * ry**2)

    # Plot the initial points for region 2
    while y >= 0:
        plot_ellipse_points(xc, yc, x, y)
        y -= 1
        if p2 > 0:  # Midpoint is outside the ellipse
            p2 -= 2 * rx**2 * y + rx**2
        else:  # Midpoint is inside the ellipse
            x += 1
            p2 += 2 * ry**2 * x - 2 * rx**2 * y + rx**2
    glEnd()

def main():
    """
    Main function to initialize GLFW and render the ellipse.
    """
    # Initialize GLFW
    if not glfw.init():
        return

    # Create a windowed mode window and its OpenGL context
    window = glfw.create_window(500, 500, "Midpoint Ellipse Drawing Algorithm", None, None)
    if not window:
        glfw.terminate()
        return

    # Make the window's context current
    glfw.make_context_current(window)

    # Set up orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-100, 100, -100, 100)  # Set 2D orthographic projection range

    glClearColor(0.0, 0.0, 0.0, 0.0)  # Set background color (black)

    # Loop until the user closes the window
    while not glfw.window_should_close(window):
        # Render here
        glClear(GL_COLOR_BUFFER_BIT)  # Clear the screen
        glColor3f(1.0, 1.0, 1.0)  # Set ellipse color (white)
        glPointSize(2.0)  # Set point size
        midpoint_ellipse_drawing()

        # Swap front and back buffers
        glfw.swap_buffers(window)

        # Poll for and process events
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()
