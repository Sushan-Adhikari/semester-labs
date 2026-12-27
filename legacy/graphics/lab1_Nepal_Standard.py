# Import necessary modules from OpenGL (for graphics rendering), GLUT (for window handling), 
# GLU (OpenGL utility functions), and GLFW (for window management and input)
from OpenGL.GL import *   # OpenGL functions
from OpenGL.GLUT import * # OpenGL Utility Toolkit
from OpenGL.GLU import *  # OpenGL Utility Library
from math import *        # Math functions for calculations (like sine and cosine)
from glfw.GLFW import *   # GLFW library for window and input handling

# This function draws a circle on the screen using OpenGL
def draw_circle(x, y, r, num_segments):
    glBegin(GL_TRIANGLE_STRIP)  # Start drawing with a triangle strip, which is a set of connected triangles
    glColor3f(1, 0, 0)          # Set the color to red (RGB values: 1, 0, 0)

    # Loop to generate points around the circle's edge
    for i in range(num_segments + 1):  # num_segments controls the smoothness of the circle
        theta = 2.0 * 3.1415926 * i / num_segments  # Calculate the angle for each point (in radians)
        outer_x = x + r * cos(theta)  # Calculate the x-coordinate of the point on the outer circle
        outer_y = y + r * sin(theta)  # Calculate the y-coordinate of the point on the outer circle
        inner_x = x + (r - 0.1) * cos(theta)  # Calculate x of a slightly smaller inner circle (for ring effect)
        inner_y = y + (r - 0.1) * sin(theta)  # Calculate y of a slightly smaller inner circle

        # Draw a pair of points: one from the outer circle and one from the inner circle
        glVertex2f(outer_x, outer_y)  # Outer point
        glVertex2f(inner_x, inner_y)  # Inner point

    glEnd()  # Finish drawing

# This function contains the logic to draw several shapes on the screen
def draw():
    glClearColor(1, 1, 1, 1)  # Set the background color to white (RGBA values: 1, 1, 1, 1)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)  # Clear the screen (both color and depth)

    glLoadIdentity()  # Reset the current matrix to the identity matrix (no transformations applied)

    # Draw a larger red rectangle made of two vertical red strips (scaled by a factor of 1.5)
    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 0, 0)  # Set color to red
    glVertex2f(-0.3, 0)  # Bottom-left corner of the first strip
    glVertex2f(-0.3, 0.6)  # Top-left corner (scaled up)
    glVertex2f(-0.15, 0)  # Bottom-right corner (scaled up)
    glVertex2f(-0.15, 0.6)  # Top-right corner
    glEnd()  # Finish drawing the first strip

    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 0, 0)  # Same color: red
    glVertex2f(0.15, 0)  # Bottom-left corner of the second strip (scaled up)
    glVertex2f(0.15, 0.6)  # Top-left corner (scaled up)
    glVertex2f(0.3, 0)  # Bottom-right corner
    glVertex2f(0.3, 0.6)  # Top-right corner (scaled up)
    glEnd()  # Finish drawing the second strip

    # Draw a larger triangle connecting the two strips at the top
    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 0, 0)  # Red color
    glVertex2f(0.15, 0)  # Bottom-right corner (scaled up)
    glVertex2f(-0.3, 0.6)  # Top-left corner of the left strip
    glVertex2f(0.3, 0)  # Bottom-right corner of the right strip
    glVertex2f(-0.15, 0.6)  # Top-right corner of the left strip
    glEnd()  # Finish drawing the triangle

    # Draw a larger horizontal red rectangle across the screen (connecting the two vertical strips)
    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 0, 0)  # Red color
    glVertex2f(0.6675, 0.2025)  # Right side, bottom (scaled up)
    glVertex2f(-0.6675, 0.2025)  # Left side, bottom
    glVertex2f(0.6675, 0.3975)  # Right side, top (scaled up)
    glVertex2f(-0.6675, 0.3975)  # Left side, top
    glEnd()  # Finish drawing the rectangle

    glFlush()  # Ensure all OpenGL commands are executed

    CENTER  = (0, 0.3)  # Adjusted center of the circle, slightly higher on the screen
    draw_circle(*CENTER, 0.675, 100)  # Draw the circle with 100 segments (smoothness) and a larger radius of 0.675

    # Draw a larger white rectangle above the circle (right half)
    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 1, 1)  # Set the color to white
    glVertex2f(0.675, 0.39)  # Bottom-right corner (scaled up)
    glVertex2f(0.3, 0.39)  # Bottom-left corner
    glVertex2f(0.675, 0.57)  # Top-right corner (scaled up)
    glVertex2f(0.3, 0.57)  # Top-left corner
    glEnd()  # Finish drawing the rectangle

    # Draw a larger white rectangle below the circle (left half)
    glBegin(GL_TRIANGLE_STRIP)
    glColor3f(1, 1, 1)  # Set the color to white
    glVertex2f(-0.675, 0.21)  # Bottom-left corner (scaled up)
    glVertex2f(-0.3, 0.21)  # Bottom-right corner
    glVertex2f(-0.675, 0.03)  # Top-left corner (scaled up)
    glVertex2f(-0.3, 0.03)  # Top-right corner
    glEnd()  # Finish drawing the rectangle

# Main function that sets up the window and starts the drawing process
def main():
    if not glfwInit():  # Initialize the GLFW library (for window and input handling)
        return  # If initialization fails, exit the function

    # Create a window with a width and height of 800 pixels (larger window), titled "Scaled Rectangle"
    window = glfwCreateWindow(800, 800, "lab1", None, None)
    if not window:  # If the window creation fails, exit the function
        glfwTerminate()  # Terminate the GLFW instance
        return  # Exit the function

    glfwMakeContextCurrent(window)  # Make the created window the current OpenGL context
    gluOrtho2D(-1.5, 1.5, -1.5, 1.5)  # Set the coordinate system for 2D drawing (-1.5 to 1.5 for both axes)

    glfwSwapInterval(1)  # Set the swap interval for buffer swapping (controls frame rate)
    
    # Main loop that keeps the window open and responsive
    while not glfwWindowShouldClose(window):  # Keep running while the window is not closed
        glfwPollEvents()  # Process any events (like keyboard or mouse input)
        draw()  # Call the draw function to render shapes
        glfwSwapBuffers(window)  # Swap the front and back buffers to display the rendered image

    glfwTerminate()  # Terminate the GLFW instance after the window is closed

# Entry point of the script: run the main function if the script is executed
if __name__ == "__main__":
    main()
