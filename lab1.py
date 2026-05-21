import random
import math

N = 8

# початкове випадкове рішення
def random_solution():
    return [random.randint(0, N-1) for _ in range(N)]

# оцінка кількості конфліктів
def conflicts(board):
    count = 0
    for i in range(N):
        for j in range(i+1, N):
            if board[i] == board[j]:
                count += 1
            if abs(board[i] - board[j]) == abs(i - j):
                count += 1
    return count

# випадкова зміна рішення
def neighbor(board):
    new_board = board.copy()
    col = random.randint(0, N-1)
    row = random.randint(0, N-1)
    new_board[col] = row
    return new_board

# вивід дошки
def print_board(board):
    for i in range(N):
        for j in range(N):
            if board[j] == i:
                print("Q", end=" ")
            else:
                print(".", end=" ")
        print()

# алгоритм відпалу
def simulated_annealing():

    current = random_solution()
    current_cost = conflicts(current)

    T = 100
    cooling = 0.99

    while T > 0.1 and current_cost > 0:

        new = neighbor(current)
        new_cost = conflicts(new)

        delta = new_cost - current_cost

        if delta < 0 or random.random() < math.exp(-delta / T):
            current = new
            current_cost = new_cost

        T *= cooling

    return current


solution = simulated_annealing()

print("Рішення:", solution)
print("Конфлікти:", conflicts(solution))

print("\nШахова дошка:")
print_board(solution)