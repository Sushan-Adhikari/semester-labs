import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Bresenham's line algorithm
def bresenham_line(x1, y1, x2, y2):
    """
    Implements Bresenham's line drawing algorithm.
    Converts pixel coordinates to normalized coordinates for rendering in OpenGL.
    """
    # Convert normalized coordinates (-1 to 1) to pixel space (0 to 500)
    x1, y1 = int((x1 + 1) * 250), int((y1 + 1) * 250)
    x2, y2 = int((x2 + 1) * 250), int((y2 + 1) * 250)

    # Calculate the differences and determine the direction of increments
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1

    # Case for slope |m| < 1
    if dx > dy:
        err = dx / 2.0
        while x1 != x2:
            # Normalize the pixel coordinates back to OpenGL's -1 to 1 range
            glVertex2f((x1 / 250.0) - 1, (y1 / 250.0) - 1)
            err -= dy
            if err < 0:
                y1 += sy
                err += dx
            x1 += sx
        # Plot the last point
        glVertex2f((x2 / 250.0) - 1, (y2 / 250.0) - 1)
    # Case for slope |m| >= 1
    else:
        err = dy / 2.0
        while y1 != y2:
            # Normalize the pixel coordinates back to OpenGL's -1 to 1 range
            glVertex2f((x1 / 250.0) - 1, (y1 / 250.0) - 1)
            err -= dx
            if err < 0:
                x1 += sx
                err += dy
            y1 += sy
        # Plot the last point
        glVertex2f((x2 / 250.0) - 1, (y2 / 250.0) - 1)

# Wrapper to draw the line
def draw_line(x1, y1, x2, y2):
    """
    Wrapper function to draw a line using OpenGL points.
    """
    glBegin(GL_POINTS)
    bresenham_line(x1, y1, x2, y2)
    glEnd()

def main():
    """
    Main function to set up OpenGL, handle user input, and draw the line.
    """
    # Initialize Pygame and OpenGL
    pygame.init()
    screen = pygame.display.set_mode((500, 500), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Bresenham Line Drawing Algorithm")

    # OpenGL setup
    glClearColor(0.0, 0.0, 0.0, 1.0)  # Black background
    glColor3f(0.0, 1.0, 0.0)  # Green points
    glPointSize(2.0)  # Set point size for drawing
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-1, 1, -1, 1)  # Set normalized coordinate system (-1 to 1)

    # Get user input for line coordinates in pixel space
    print("Enter the starting and ending points of the line (in pixel coordinates 0-500):")
    x1 = int(input("Enter x1 (0 to 500): "))
    y1 = int(input("Enter y1 (0 to 500): "))
    x2 = int(input("Enter x2 (0 to 500): "))
    y2 = int(input("Enter y2 (0 to 500): "))

    # Normalize the pixel coordinates to -1 to 1 range for OpenGL
    x1 = (x1 / 250.0) - 1
    y1 = (y1 / 250.0) - 1
    x2 = (x2 / 250.0) - 1
    y2 = (y2 / 250.0) - 1

    running = True
    while running:
        # Handle events
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                running = False

        # Clear the screen and draw the line
        glClear(GL_COLOR_BUFFER_BIT)
        draw_line(x1, y1, x2, y2)
        pygame.display.flip()  # Swap the buffers to display the updated frame

    # Quit Pygame
    pygame.quit()

if __name__ == "__main__":
    main()
