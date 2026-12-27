from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import time

# Global variables
angle = 0  # Rotation angle for the blades
speed = 1  # Speed of rotation

# Function to draw the windmill base and blades
def draw_windmill():
    glClear(GL_COLOR_BUFFER_BIT)  # Clear the screen

    # Draw the windmill base
    glColor3f(0.5, 0.35, 0.05)  # Brown color
    glBegin(GL_POLYGON)
    glVertex2f(-0.1, -0.6)
    glVertex2f(0.1, -0.6)
    glVertex2f(0.1, 0.0)
    glVertex2f(-0.1, 0.0)
    glEnd()

    # Draw the windmill blades
    glPushMatrix()  # Save the current state of transformations
    glTranslatef(0.0, 0.0, 0.0)  # Translate to pivot point
    glRotatef(angle, 0.0, 0.0, 1.0)  # Rotate around the pivot

    # Draw four blades
    for i in range(4):
        glColor3f(0.8, 0.8, 0.8)  # Light gray color for blades
        glBegin(GL_POLYGON)
        glVertex2f(-0.02, 0.0)
        glVertex2f(0.02, 0.0)
        glVertex2f(0.02, 0.4)
        glVertex2f(-0.02, 0.4)
        glEnd()
        glRotatef(90, 0.0, 0.0, 1.0)  # Rotate to the next blade position

    glPopMatrix()  # Restore the previous transformation state
    glFlush()  # Flush OpenGL commands

# Timer function for animation
def update(value):
    global angle
    angle += speed * 5  # Increase angle based on speed
    if angle >= 360:  # Reset angle after full rotation
        angle -= 360
    glutPostRedisplay()  # Request screen update
    glutTimerFunc(50, update, 0)  # Call the timer function again

# Keyboard function to change speed
def keyboard(key, x, y):
    global speed
    if key == b'1':  # Speed 1
        speed = 1
    elif key == b'2':  # Speed 2
        speed = 2

# Initialize OpenGL and run the program
def main():
    glutInit()
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB)
    glutInitWindowSize(500, 500)
    glutCreateWindow(b"Windmill Simulation")
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glOrtho(-1, 1, -1, 1, -1, 1)
    glutDisplayFunc(draw_windmill)
    glutKeyboardFunc(keyboard)
    glutTimerFunc(50, update, 0)
    glutMainLoop()

if __name__ == "__main__":
    main()
