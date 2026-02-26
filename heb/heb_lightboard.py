import sys
import numpy as np
# import pandas as pd
# from sklearn import ...
first_line: bool = True
light_board: list[list[any,any]] = []
n: int = 0
m: int = 0
input_lines: int = 0

# Flatten the 2D matrix to a 1D array
def flatten_board_to_binary(board: list[list[str,str]]) -> list[int]:
  new_board = [1 if light == 'O' else 0 for row in board for light in row]
  return new_board

# Create an n*m by n*m adjacency matrix
# 1 = light is toggled
# 0 = light is left unchanged
# e.g. row 1 = light 1, row 10 = light 10
def create_adjacency_matrix(n: int, m: int) -> list[int]:
  size = n * m
  adjacency_matrix = np.zeros((size, size), dtype=int)
  
  for row in range(n):
    for col in range(m):
      i = row * m + col  # Calculate current light index using the col offset to shift since each row is a flattened board/list
      # Check the current position and the 4 adjacent positions, Down, Up, Right, Left
      # each pair is an offset
      for delta_x, delta_y in [(0,0), (0,1), (0,-1), (1,0), (-1,0)]:
        new_x, new_y = row + delta_x, col + delta_y # get the new coordinates
        # Check if new coordinates are inbounds/valid
        if 0 <= new_x < n and 0 <= new_y < m:
          j = new_x * m + new_y # Calculate the affected light index, assign 1
          adjacency_matrix[i, j] = 1
  
  return adjacency_matrix

# Use Gaussian Elimination with mod 2 division
# mod 2 ensures we can have only two states for each light, therefore mimicking a switch which can only be on (1) or off (0)
# returns the optimal solution as a list of 1's and 0's
# Sources:
# 1. https://www.youtube.com/watch?v=T0PRiF7X__g&t=4s
# 2. Google search
def gf2(adjacency_matrix: list[list[int,int]], board: list[int]) -> list[int]:
  n = len(adjacency_matrix)
  board = np.array(board)
  
  # Turn the board into a column and append to end/right side of the adjacent_matrix
  full_matrix = np.hstack((adjacency_matrix, board.reshape(-1, 1)))
  
  # Perform forward elimination
  pivot_row = 0
  for col in range(n):
    if pivot_row >= n: break
    
    # Find the row with a 1 in the current column
    current_row = np.argmax(full_matrix[pivot_row:, col]) + pivot_row
    if full_matrix[current_row, col] == 0: continue # Skip, column is already all zeroes
        
    # Swap the rows, moving the row with a 1 in the current column up
    full_matrix[[pivot_row, current_row]] = full_matrix[[current_row, pivot_row]]
        
    # Toggle all values in the current col, but not in the pivot row
    # this eliminates variables in the equations
    for i in range(n):
      if i != pivot_row and full_matrix[i, col] == 1:
        full_matrix[i] ^= full_matrix[pivot_row] # XOR
    
    pivot_row += 1 # Advance to the next light
        
  return full_matrix[:, -1] # Return the final column as the solution

# Verify the solution, check if Ax = b as the logical reverse of x = inverse(A)b
# A = adjacency_matrix
# x = solution candidate
# b = initial board state
def verify_solution(adjacency_matrix: list[list[int,int]], board: list[int], solution: list[int]) -> bool:
  # Check if Ax = b
  board = np.array(board)
  solution = np.array(solution)
  verification = (np.matmul(adjacency_matrix, solution) % 2)
  #print('v',verification)
  #print('board',board)
  if np.array_equal(verification, board):
    return True
  else:
    return False

# Read input lines
# First line is n m dimensions of the board
# Each subsequent line contains . or O for specifying off an on.
# e.g.
# 3 4
# ..O.
# ....
# ....
# This would be the intial board state.
# Flipping any switch/light flips the state of all adjacent lights up, down, left, and right.
# Return the number of switches/moves it takes to turn off all lights
# if no solution is possible return -1
for line in sys.stdin:
  if (first_line):
    n, m = line.strip().split(' ')
    n = int(n)
    m = int(m)
    first_line = False
  else:
    line = line.strip()
    # Check length of the line
    if (len(line) != m):
      raise ValueError(f" Input length incorrect, expected: {m}, received: {len(line)}")

    light_board.append(list(line))
    input_lines += 1
    if (input_lines == n):
      
      max_turns: int = n * m

      # After all the input is read we have the starting matrix/board
      # Flatten the initial light_board to prep for linear calculations
      light_board = flatten_board_to_binary(light_board)

      # Next create an adjacency matrix (n*m by n*m) showing how each switch toggles any other lights by position
      # 1 = light is toggled
      # 0 = light is left unchanged
      adjacency_matrix = create_adjacency_matrix(n, m)
      #print(adjacency_matrix)

      # Perform Gaussian Elimination
      solution: list[int] = gf2(adjacency_matrix, light_board)
      #print(solution)
    
      # Verify the solution. Perform a final check to make sure Ax = b. 
      # gf2() will always return some result, but we still have to do a final check
      verify = verify_solution(adjacency_matrix, light_board, solution)
      
      # Count 1's in result, if greater than max turns - print "-1"
      if (verify):
        total_turns: int = sum(solution)
        if(total_turns > max_turns):
          print(-1)
        else:
          print(f"Solved in {total_turns} moves.")
      else:
        print(-1)

  
  #print(line, end="")