import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
import math

# Circle parameters
xc, yc = 0, 0  # Center of the circle
r = 65  # Radius of the circle

def polar_circle_drawing():
    """
    Draw a circle using the Polar Coordinate system.
    """
    angle_step = 1 / r  # Smaller steps give smoother circles
    theta = 0  # Start angle

    glBegin(GL_POINTS)  # Begin plotting points
    while theta <= 2 * math.pi:  # Loop from 0 to 2π
        x = xc + r * math.cos(theta)  # Calculate x using polar coordinates
        y = yc + r * math.sin(theta)  # Calculate y using polar coordinates
        glVertex2f(x, y)  # Plot the point
        theta += angle_step  # Increment angle
    glEnd()  # End plotting points

def main():
    """
    Main function to initialize GLFW and render the circle.
    """
    # Initialize GLFW
    if not glfw.init():
        return

    # Create a windowed mode window and its OpenGL context
    window = glfw.create_window(500, 500, "Circle Drawing Using Polar Coordinates", None, None)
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
        glColor3f(1.0, 1.0, 1.0)  # Set circle color (white)
        glPointSize(2.0)  # Set point size
        polar_circle_drawing()  # Draw the circle

        # Swap front and back buffers
        glfw.swap_buffers(window)

        # Poll for and process events
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()
