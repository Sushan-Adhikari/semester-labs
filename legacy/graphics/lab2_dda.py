import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# Line coordinates
x1, y1 = 50, 50
x2, y2 = 400, 300

# Line drawing using DDA algorithm
def dda_line(x1, y1, x2, y2):
    # Calculating the difference
    dx = x2 - x1
    dy = y2 - y1
    # Number of steps needed
    steps = max(abs(dx), abs(dy))
    # Calculates the increment per step
    x_inc = dx / steps
    y_inc = dy / steps
    # Initialize starting point
    x, y = x1, y1

    glBegin(GL_POINTS)
    for _ in range(int(steps) + 1):
        # Normalize to the coordinate system [-1, 1] for OpenGL
        glVertex2f((x - 250) / 250.0, (y - 250) / 250.0)
        x += x_inc
        y += y_inc
    glEnd()

def main():
    # Pygame initialization
    pygame.init()
    screen = pygame.display.set_mode((500, 500), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("DDA Line Drawing")
    
    # Setting up the OpenGL view
    glClearColor(0.0, 0.0, 0.0, 1.0)  # Setting background color to black
    glColor3f(1.0, 1.0, 1.0)  # Setting line color to white
    glPointSize(2.0)  # Setting point size
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-1, 1, -1, 1)  # Setting coordinate system from [-1, 1]
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                running = False
        glClear(GL_COLOR_BUFFER_BIT)  # Clears the screen
        dda_line(x1, y1, x2, y2)  # Draw the line
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()
