import random

def is_safe(board, row, col, N):
    """Checks if it's safe to place a queen at board[row][col]."""
    # Check the column above
    for i in range(row):
        if board[i][col] == 1:
            return False

    # Check upper-left diagonal
    for i, j in zip(range(row, -1, -1), range(col, -1, -1)):
        if board[i][j] == 1:
            return False

    # Check upper-right diagonal
    for i, j in zip(range(row, -1, -1), range(col, N)):
        if board[i][j] == 1:
            return False

    return True

def solve_nqueens_util(board, row, N, solutions):
    """Recursive helper function for solving N-Queens using backtracking."""
    if row == N:
        solutions.append([row[:] for row in board])
        return True

    for col in range(N):
        if is_safe(board, row, col, N):
            board[row][col] = 1  # Place the queen
            
            if solve_nqueens_util(board, row + 1, N, solutions):
               pass
            
            board[row][col] = 0  # Backtrack: Remove the queen
    return False

def solve_nqueens_backtrack(N):
    """Solves N-Queens with backtracking."""
    board = [[0 for _ in range(N)] for _ in range(N)]
    solutions = []
    solve_nqueens_util(board, 0, N, solutions)
    return solutions


def is_safe_las_vegas(board, row, col, N):
    """Checks if it's safe to place a queen at board[row][col]."""
    # Check the column above
    for i in range(row):
        if board[i][col] == 1:
            return False

    # Check upper-left diagonal
    for i, j in zip(range(row, -1, -1), range(col, -1, -1)):
        if board[i][j] == 1:
            return False

    # Check upper-right diagonal
    for i, j in zip(range(row, -1, -1), range(col, N)):
        if board[i][j] == 1:
            return False

    return True

def solve_nqueens_las_vegas(N,max_attempts=1000):
    """Solves N-Queens using a Las Vegas algorithm."""
    solutions = []

    attempts = 0

    while len(solutions) < 92 and attempts < max_attempts:
      attempts+=1
      board = [[0 for _ in range(N)] for _ in range(N)]
      
      
      
      row = 0
      while row < N:
        possible_cols = [col for col in range(N) if is_safe_las_vegas(board,row,col,N)]
        if not possible_cols:
          for i in range(row):
            board[i] = [0 for _ in range(N)] # reset to 0
          row = 0
          break
          
        col = random.choice(possible_cols)
        board[row][col] = 1
        row+=1
      
      if row == N:
        
        solutions.append([row[:] for row in board])
    return solutions


def print_board(board, file):
    for row in board:
        file.write(" ".join(str(x) for x in row) + "\n")
    file.write("\n")

def solve_nqueens(N, approach="backtracking"):
    """Solves N-Queens using specified approach"""
    if approach == "backtracking":
       solutions = solve_nqueens_backtrack(N)
    elif approach == "lasvegas":
        solutions = solve_nqueens_las_vegas(N)
    else:
        raise ValueError("Invalid approach. Choose 'backtracking' or 'lasvegas'.")
    return solutions

if __name__ == "__main__":
    N = 8  # N value for N-Queens
    approaches = ["backtracking","lasvegas"] # the approaches
    
    for approach in approaches:
        solutions = solve_nqueens(N, approach=approach)
        filename = f"8_queens_solutions_{approach}.txt"
        
        with open(filename, "w") as f:
            f.write(f"8-Queens Solutions ({approach.capitalize()}):\n\n")
            for i, solution in enumerate(solutions):
                f.write(f"Solution {i+1}:\n")
                print_board(solution, f)
        
        print(f"Total Solutions Found ({approach.capitalize()}): {len(solutions)}")
        print(f"Solutions saved to {filename}")