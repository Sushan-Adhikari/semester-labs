import glfw
from OpenGL.GL import *
from OpenGL.GLU import *

# Initialize parameters
xc, yc, r = 0, 0, 70  # Circle center (xc, yc) and radius r

def plot_circle_points(xc, yc, x, y):
    """
    Plot the eight symmetrical points of the circle.
    """
    glVertex2f(xc + x, yc + y)
    glVertex2f(xc - x, yc + y)
    glVertex2f(xc + x, yc - y)
    glVertex2f(xc - x, yc - y)
    glVertex2f(xc + y, yc + x)
    glVertex2f(xc - y, yc + x)
    glVertex2f(xc + y, yc - x)
    glVertex2f(xc - y, yc - x)

def midpoint_circle_drawing():
    """
    Implement the Midpoint Circle Drawing Algorithm.
    """
    x, y = 0, r  # Start at the top of the circle
    p = 1 - r  # Initial decision parameter

    glBegin(GL_POINTS)  # Begin rendering points
    # Plot the initial points
    plot_circle_points(xc, yc, x, y)

    # Generate all circle points
    while x < y:
        x += 1
        if p < 0:  # Midpoint is inside the circle
            p += 2 * x + 1
        else:  # Midpoint is outside or on the circle
            y -= 1
            p += 2 * (x - y) + 1
        # Plot the points for the current position
        plot_circle_points(xc, yc, x, y)

    glEnd()  # End rendering points

def main():
    """
    Main function to initialize OpenGL and render the circle.
    """
    # Initialize GLFW
    if not glfw.init():
        return

    # Create a windowed mode window and its OpenGL context
    window = glfw.create_window(500, 500, "Midpoint Circle Drawing Algorithm", None, None)
    if not window:
        glfw.terminate()
        return

    # Make the window's context current
    glfw.make_context_current(window)

    # Set up orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-100, 100, -100, 100)  # Set coordinate system

    glClearColor(0.0, 0.0, 0.0, 0.0)  # Set background color (black)

    # Loop until the user closes the window
    while not glfw.window_should_close(window):
        # Render here
        glClear(GL_COLOR_BUFFER_BIT)  # Clear the screen
        glColor3f(1.0, 1.0, 1.0)  # Set circle color (white)
        glPointSize(2.0)  # Set point size
        midpoint_circle_drawing()  # Call the circle drawing function

        # Swap front and back buffers
        glfw.swap_buffers(window)

        # Poll for and process events
        glfw.poll_events()

    glfw.terminate()

# Run the program
if __name__ == "__main__":
    main()
