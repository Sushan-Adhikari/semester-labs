from OpenGL.GL import *  # Import OpenGL core functions
from OpenGL.GLUT import *  # Import OpenGL Utility Toolkit for windowing
from OpenGL.GLU import *  # Import OpenGL Utility functions
import math

# Global variables
initial_vertices = [[-0.2, -0.2], [0.2, -0.2], [0.0, 0.2]]  # Initial triangle vertices
transformed_vertices = initial_vertices.copy()  # Transformed vertices
transformation_matrix = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]  # Identity matrix


# Function to apply transformations using the homogeneous coordinate system
def apply_transformation():
    global transformed_vertices, transformation_matrix
    transformed_vertices = []  # Reset the list
    for vertex in initial_vertices:
        # Convert vertex to homogeneous coordinates
        homogeneous_vertex = [vertex[0], vertex[1], 1]
        # Apply the transformation matrix
        transformed = [
            sum(homogeneous_vertex[j] * transformation_matrix[i][j] for j in range(3))
            for i in range(3)
        ]
        # Convert back to Cartesian coordinates
        transformed_vertices.append([transformed[0], transformed[1]])


# Function to display the shapes
def display():
    glClear(GL_COLOR_BUFFER_BIT)  # Clear the screen

    # Draw the initial triangle in green
    glColor3f(0.0, 1.0, 0.0)  # Set color to green
    glBegin(GL_POLYGON)
    for vertex in initial_vertices:
        glVertex2f(vertex[0], vertex[1])  # Plot vertices
    glEnd()

    # Draw the transformed triangle in red
    glColor3f(1.0, 0.0, 0.0)  # Set color to red
    glBegin(GL_POLYGON)
    for vertex in transformed_vertices:
        glVertex2f(vertex[0], vertex[1])  # Plot transformed vertices
    glEnd()

    glFlush()  # Flush OpenGL commands


# Transformation functions
def translate(tx, ty):
    global transformation_matrix
    # Translation matrix
    t_matrix = [[1, 0, tx], [0, 1, ty], [0, 0, 1]]
    # Multiply with the current transformation matrix
    transformation_matrix = multiply_matrices(transformation_matrix, t_matrix)
    apply_transformation()


def rotate(angle_degrees):
    global transformation_matrix
    # Convert angle to radians
    angle_radians = math.radians(angle_degrees)
    # Rotation matrix
    r_matrix = [
        [math.cos(angle_radians), -math.sin(angle_radians), 0],
        [math.sin(angle_radians), math.cos(angle_radians), 0],
        [0, 0, 1],
    ]
    # Multiply with the current transformation matrix
    transformation_matrix = multiply_matrices(transformation_matrix, r_matrix)
    apply_transformation()


def scale(sx, sy):
    global transformation_matrix
    # Scaling matrix
    s_matrix = [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]
    # Multiply with the current transformation matrix
    transformation_matrix = multiply_matrices(transformation_matrix, s_matrix)
    apply_transformation()


# Helper function to multiply matrices
def multiply_matrices(m1, m2):
    return [
        [sum(m1[i][k] * m2[k][j] for k in range(3)) for j in range(3)] for i in range(3)
    ]


# Menu function for user input
def menu():
    print("\nChoose a transformation:")
    print("1. Translate")
    print("2. Rotate")
    print("3. Scale")
    print("4. Exit")
    choice = int(input("Enter your choice (1-4): "))

    if choice == 1:
        tx = float(input("Enter translation factor in X: "))
        ty = float(input("Enter translation factor in Y: "))
        translate(tx, ty)
    elif choice == 2:
        angle = float(input("Enter rotation angle (in degrees): "))
        rotate(angle)
    elif choice == 3:
        sx = float(input("Enter scaling factor in X: "))
        sy = float(input("Enter scaling factor in Y: "))
        scale(sx, sy)
    elif choice == 4:
        print("Exiting program.")
        exit(0)
    else:
        print("Invalid choice! Try again.")

    # Update the display after applying transformation
    glutPostRedisplay()


# Idle function to prompt user for input
def idle():
    menu()


# Initialize OpenGL and run the program
def main():
    glutInit()  # Initialize GLUT
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB)  # Single buffer and RGB color mode
    glutInitWindowSize(500, 500)  # Set window size
    glutCreateWindow(b"Interactive 2D Transformations")  # Create window with title
    glClearColor(0.0, 0.0, 0.0, 1.0)  # Set background color to black
    glOrtho(-1, 1, -1, 1, -1, 1)  # Set the coordinate system
    glutDisplayFunc(display)  # Set display callback function
    glutIdleFunc(idle)  # Set idle callback function to handle user input
    glutMainLoop()  # Enter GLUT main loop


if __name__ == "__main__":
    main()
