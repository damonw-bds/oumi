def print_board(board):
    for row in board:
        print(" | ".join(row))
        print("---------")


def check_winner(board, player):
    # Check rows, columns, and diagonals
    for row in board:
        if all(cell == player for cell in row):
            return True
    for col in range(3):
        if all(board[row][col] == player for row in range(3)):
            return True
    if all(board[i][i] == player for i in range(3)):
        return True
    if all(board[i][2 - i] == player for i in range(3)):
        return True
    return False


def is_board_full(board):
    return all(cell != " " for row in board for cell in row)


def get_move(player, board):
    while True:
        move = input(f"{player}, enter a move (1-9): ")
        if not move.isdigit():
            print("Please enter a number from 1 to 9.")
            continue
        index = int(move) - 1
        if index < 0 or index > 8:
            print("Move must be between 1 and 9.")
            continue
        row, col = divmod(index, 3)
        if board[row][col] != " ":
            print("That space is already taken. Try again.")
            continue
        return row, col


def main():
    board = [[" " for _ in range(3)] for _ in range(3)]
    current_player = "X"

    print("Welcome to Tic-Tac-Toe!")
    print_board(board)

    while True:
        row, col = get_move(current_player, board)
        board[row][col] = current_player
        print_board(board)

        if check_winner(board, current_player):
            print(f"Player {current_player} wins!")
            break
        if is_board_full(board):
            print("It's a tie!")
            break

        current_player = "O" if current_player == "X" else "X"


if __name__ == "__main__":
    main()
