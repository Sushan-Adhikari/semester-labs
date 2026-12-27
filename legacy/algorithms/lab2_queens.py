import itertools
import time
import matplotlib.pyplot as plt
import numpy as np

class NQueensSolver:
    @staticmethod
    def is_safe(board, row, col, n):
        """Check if a queen can be placed on board[row][col]"""
        # Check row on left side
        for i in range(col):
            if board[row][i] == 1:
                return False
        
        # Check upper diagonal on left side
        for i, j in zip(range(row, -1, -1), range(col, -1, -1)):
            if board[i][j] == 1:
                return False
        
        # Check lower diagonal on left side
        for i, j in zip(range(row, n, 1), range(col, -1, -1)):
            if board[i][j] == 1:
                return False
        
        return True

    @staticmethod
    def backtracking_n_queens(n):
        """
        N-Queens solution using Backtracking
        Returns all possible solutions
        """
        def solve(board, col):
            # Base case: If all queens are placed, save the solution
            if col >= n:
                solutions.append([''.join(['Q' if x == 1 else '.' for x in row]) for row in board])
                return

            # Try placing queen in each row of this column
            for row in range(n):
                if NQueensSolver.is_safe(board, row, col, n):
                    # Place the queen
                    board[row][col] = 1
                    
                    # Recur to place rest of the queens
                    solve(board, col + 1)
                    
                    # Backtrack
                    board[row][col] = 0

        solutions = []
        # Initialize board
        board = [[0 for _ in range(n)] for _ in range(n)]
        solve(board, 0)
        return solutions

    @staticmethod
    def brute_force_n_queens(n):
        """
        N-Queens solution using Brute Force
        Returns all possible solutions
        """
        def is_valid_solution(arrangement):
            # Check for diagonal and row conflicts
            for i in range(n):
                for j in range(i+1, n):
                    # Check diagonal
                    if abs(arrangement[i] - arrangement[j]) == abs(i - j):
                        return False
            return True

        solutions = []
        # Generate all possible arrangements
        for arrangement in itertools.permutations(range(n)):
            if is_valid_solution(arrangement):
                # Convert to board representation
                solution = []
                for row in range(n):
                    board_row = ['.' * arrangement[row] + 'Q' + '.' * (n - arrangement[row] - 1)]
                    solution.append(board_row[0])
                solutions.append(solution)
        
        return solutions

    @staticmethod
    def visualize_n_queens_solutions():
        """
        Visualize 8-Queens solutions on chess boards
        """
        plt.figure(figsize=(20, 10))
        
        # Get solutions for 8-Queens
        solutions = NQueensSolver.backtracking_n_queens(8)
        
        # Take first two solutions
        solutions_to_show = solutions[:2]
        
        for n, solution in enumerate(solutions_to_show, 1):
            # Create subplot
            plt.subplot(1, 2, n)
            
            # Create chessboard pattern
            board = np.zeros((8, 8))
            for i in range(8):
                for j in range(8):
                    board[i, j] = (i + j) % 2
            
            plt.imshow(board, cmap='binary', interpolation='nearest')
            plt.title(f'8-Queens Solution {n}')
            
            # Mark queen positions
            for row_idx, row_str in enumerate(solution):
                queen_col = row_str.index('Q')
                plt.plot(queen_col, row_idx, 'ro', markersize=10)
            
            plt.xticks([])
            plt.yticks([])
        
        plt.tight_layout()
        plt.show()

def compare_n_queens_approaches():
    """
    Compare Backtracking and Brute Force N-Queens solutions
    """
    plt.figure(figsize=(15, 10))
    
    # Time complexity comparison
    board_sizes = [4, 5, 6, 7, 8]
    backtracking_times = []
    brute_force_times = []
    solution_counts = []
    
    for n in board_sizes:
        # Backtracking timing
        start_time = time.time()
        backtracking_solutions = NQueensSolver.backtracking_n_queens(n)
        backtracking_time = time.time() - start_time
        backtracking_times.append(backtracking_time)
        
        # Brute Force timing
        start_time = time.time()
        brute_force_solutions = NQueensSolver.brute_force_n_queens(n)
        brute_force_time = time.time() - start_time
        brute_force_times.append(brute_force_time)
        
        # Track solution count
        solution_counts.append(len(backtracking_solutions))

    # Time complexity comparison
    plt.figure(figsize=(8, 6))
    plt.plot(board_sizes, backtracking_times, marker='o', label='Backtracking')
    plt.plot(board_sizes, brute_force_times, marker='o', label='Brute Force')
    plt.title('N-Queens: Time Complexity Comparison')
    plt.xlabel('Board Size')
    plt.ylabel('Time (seconds)')
    plt.legend()
    plt.tight_layout()
    plt.show()

    # Solution count
    plt.figure(figsize=(8, 6))
    plt.bar(board_sizes, solution_counts)
    plt.title('Number of Valid N-Queens Solutions')
    plt.xlabel('Board Size')
    plt.ylabel('Solution Count')
    plt.tight_layout()
    plt.show()

    # Comparative analysis subplot
    plt.figure(figsize=(8, 6))
    speedup = [bf/bt if bf > 0 else 0 for bf, bt in zip(brute_force_times, backtracking_times)]
    plt.bar(board_sizes, speedup)
    plt.title('Backtracking vs Brute Force N-Queens Speedup')
    plt.xlabel('Board Size')
    plt.ylabel('Brute Force Time / Backtracking Time')
    plt.tight_layout()
    plt.show()

def main():
    # Run both visualizations
    compare_n_queens_approaches()
    NQueensSolver.visualize_n_queens_solutions()

if __name__ == "__main__":
    main()