import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Frequency input (you can modify these values)
frequencies = [15, 10, 30, 35, 10, 30, 25, 10, 4, 10]

# Set window dimensions
width, height = 600, 500

# Bresenham's line algorithm for plotting histogram
def bresenham_line(x1, y1, x2, y2):
    """
    Draw a line between two points using Bresenham's algorithm.
    """
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1

    if dx > dy:  # |m| < 1
        err = dx / 2.0
        while x1 != x2:
            glVertex2f(x1, y1)
            err -= dy
            if err < 0:
                y1 += sy
                err += dx
            x1 += sx
        glVertex2f(x2, y2)
    else:  # |m| >= 1
        err = dy / 2.0
        while y1 != y2:
            glVertex2f(x1, y1)
            err -= dx
            if err < 0:
                x1 += sx
                err += dy
            y1 += sy
        glVertex2f(x2, y2)

def draw_histogram(frequencies, bar_width=40):
    """
    Draw a histogram using Bresenham's algorithm for lines.
    """
    # Normalize frequencies to fit within the window height
    max_freq = max(frequencies)
    scale_factor = (height - 50) / max_freq

    # Calculate initial positions
    x_start = 50
    x_step = bar_width + 10

    # Draw lines for histogram
    glBegin(GL_POINTS)
    for i in range(len(frequencies) - 1):
        x1 = x_start + i * x_step
        y1 = int(frequencies[i] * scale_factor)
        x2 = x_start + (i + 1) * x_step
        y2 = int(frequencies[i + 1] * scale_factor)
        bresenham_line(x1, y1, x2, y2)
    glEnd()

def main():
    """
    Main function to initialize Pygame, OpenGL, and render the histogram.
    """
    pygame.init()
    screen = pygame.display.set_mode((width, height), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Line Histogram using Bresenham's Algorithm")

    # Set up OpenGL view
    glClearColor(0.0, 0.0, 0.0, 1.0)  # Background color
    glColor3f(1.0, 1.0, 1.0)  # Line color
    glPointSize(2.0)  # Point size
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, width, 0, height)

    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                running = False

        # Clear the screen
        glClear(GL_COLOR_BUFFER_BIT)
        
        # Draw the histogram
        draw_histogram(frequencies)

        # Update the display
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
