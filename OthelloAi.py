import tkinter as tk
from tkinter import messagebox
import math

CELL_SIZE = 70
BOARD_SIZE = 8
WINDOW_SIZE = CELL_SIZE * BOARD_SIZE

# 0 = empty, 1 = white, -1 = black


def is_valid_move(board, row, col, turn):
    if row < 0 or row >= 8 or col < 0 or col >= 8:
        return False

    if board[row][col] != 0:
        return False

    directions = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1)
    ]

    for dr, dc in directions:
        r = row + dr
        c = col + dc
        found_opponent = False

        while 0 <= r < 8 and 0 <= c < 8 and board[r][c] == -turn:
            found_opponent = True
            r += dr
            c += dc

        if found_opponent and 0 <= r < 8 and 0 <= c < 8 and board[r][c] == turn:
            return True

    return False


def get_valid_moves(board, turn):
    moves = []
    for i in range(8):
        for j in range(8):
            if is_valid_move(board, i, j, turn):
                moves.append((i, j))
    return moves


def apply_move(board, row, col, turn):
    if not is_valid_move(board, row, col, turn):
        return False

    directions = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),           (0, 1),
        (1, -1),  (1, 0),  (1, 1)
    ]

    for dr, dc in directions:
        r = row + dr
        c = col + dc
        temp = []

        while 0 <= r < 8 and 0 <= c < 8 and board[r][c] == -turn:
            temp.append((r, c))
            r += dr
            c += dc

        if len(temp) > 0 and 0 <= r < 8 and 0 <= c < 8 and board[r][c] == turn:
            for x, y in temp:
                board[x][y] = turn

    board[row][col] = turn
    return True


def count_pieces(board):
    white = 0
    black = 0

    for row in board:
        for cell in row:
            if cell == 1:
                white += 1
            elif cell == -1:
                black += 1

    return white, black


def has_valid_move(board, turn):
    for i in range(8):
        for j in range(8):
            if is_valid_move(board, i, j, turn):
                return True
    return False


def is_terminal(board):
    return not has_valid_move(board, 1) and not has_valid_move(board, -1)


def copy_board(board):
    return [row[:] for row in board]


def evaluate(board, ai_turn):
    weights = [
        [100, -20, 10,  5,  5, 10, -20, 100],
        [-20, -50, -2, -2, -2, -2, -50, -20],
        [10,   -2, -1, -1, -1, -1,  -2,  10],
        [5,    -2, -1, -1, -1, -1,  -2,   5],
        [5,    -2, -1, -1, -1, -1,  -2,   5],
        [10,   -2, -1, -1, -1, -1,  -2,  10],
        [-20, -50, -2, -2, -2, -2, -50, -20],
        [100, -20, 10,  5,  5, 10, -20, 100]
    ]

    score = 0

    for i in range(8):
        for j in range(8):
            if board[i][j] == ai_turn:
                score += weights[i][j]
            elif board[i][j] == -ai_turn:
                score -= weights[i][j]

    white, black = count_pieces(board)

    if ai_turn == 1:
        score += 2 * (white - black)
    else:
        score += 2 * (black - white)

    my_moves = len(get_valid_moves(board, ai_turn))
    opp_moves = len(get_valid_moves(board, -ai_turn))
    score += 5 * (my_moves - opp_moves)

    return score


def minimax(board, depth, turn, ai_turn, maximizing_player):
    if depth == 0 or is_terminal(board):
        return evaluate(board, ai_turn)

    moves = get_valid_moves(board, turn)

    if not moves:
        return minimax(board, depth - 1, -turn, ai_turn, not maximizing_player)

    if maximizing_player:
        best_score = -math.inf

        for row, col in moves:
            new_board = copy_board(board)
            apply_move(new_board, row, col, turn)
            score = minimax(new_board, depth - 1, -turn, ai_turn, False)
            best_score = max(best_score, score)

        return best_score

    else:
        best_score = math.inf

        for row, col in moves:
            new_board = copy_board(board)
            apply_move(new_board, row, col, turn)
            score = minimax(new_board, depth - 1, -turn, ai_turn, True)
            best_score = min(best_score, score)

        return best_score


def best_move(board, turn, depth):
    moves = get_valid_moves(board, turn)

    if not moves:
        return None

    best_score = -math.inf
    best = None

    for row, col in moves:
        new_board = copy_board(board)
        apply_move(new_board, row, col, turn)
        score = minimax(new_board, depth - 1, -turn, turn, False)

        if score > best_score:
            best_score = score
            best = (row, col)

    return best


class OthelloGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Othello")

        self.board = [[0 for _ in range(8)] for _ in range(8)]
        self.board[3][3] = -1
        self.board[3][4] = 1
        self.board[4][3] = 1
        self.board[4][4] = -1

        self.human_turn = 1      # white
        self.ai_turn = -1        # black
        self.turn = 1
        self.ai_depth = 3
        self.skip_count = 0

        self.status_label = tk.Label(root, text="White's turn", font=("Arial", 14))
        self.status_label.pack(pady=8)

        self.canvas = tk.Canvas(root, width=WINDOW_SIZE, height=WINDOW_SIZE, bg="darkgreen")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.handle_click)

        self.score_label = tk.Label(root, text="", font=("Arial", 12))
        self.score_label.pack(pady=8)

        self.draw_board()
        self.update_status()

    def draw_board(self):
        self.canvas.delete("all")

        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                x1 = j * CELL_SIZE
                y1 = i * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                self.canvas.create_rectangle(x1, y1, x2, y2, outline="black", fill="#1f8b4c")

                if self.board[i][j] == 1:
                    self.canvas.create_oval(x1 + 8, y1 + 8, x2 - 8, y2 - 8, fill="white", outline="black")
                elif self.board[i][j] == -1:
                    self.canvas.create_oval(x1 + 8, y1 + 8, x2 - 8, y2 - 8, fill="black", outline="white")

        # optional valid move markers for human turn only
        if self.turn == self.human_turn:
            for row, col in get_valid_moves(self.board, self.human_turn):
                cx = col * CELL_SIZE + CELL_SIZE // 2
                cy = row * CELL_SIZE + CELL_SIZE // 2
                self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill="yellow", outline="yellow")

    def update_status(self):
        white, black = count_pieces(self.board)
        self.score_label.config(text=f"White: {white}    Black: {black}")

        if is_terminal(self.board):
            if white > black:
                msg = f"Game Over\nWhite wins\nWhite: {white}  Black: {black}"
            elif black > white:
                msg = f"Game Over\nBlack wins\nWhite: {white}  Black: {black}"
            else:
                msg = f"Game Over\nDraw\nWhite: {white}  Black: {black}"

            self.status_label.config(text="Game Over")
            messagebox.showinfo("Othello", msg)
            return

        if self.turn == 1:
            self.status_label.config(text="White's turn")
        else:
            self.status_label.config(text="Black's turn")

    def handle_click(self, event):
        if self.turn != self.human_turn:
            return

        col = event.x // CELL_SIZE
        row = event.y // CELL_SIZE

        if not (0 <= row < 8 and 0 <= col < 8):
            return

        if apply_move(self.board, row, col, self.turn):
            self.turn = -self.turn
            self.draw_board()
            self.process_turns()
        else:
            self.status_label.config(text="Invalid move. White's turn")

    def process_turns(self):
        while True:
            if is_terminal(self.board):
                self.draw_board()
                self.update_status()
                return

            if not has_valid_move(self.board, self.turn):
                if self.turn == 1:
                    messagebox.showinfo("Othello", "White has no valid move. Turn skipped.")
                else:
                    messagebox.showinfo("Othello", "Black has no valid move. Turn skipped.")

                self.skip_count += 1
                self.turn = -self.turn

                if self.skip_count == 2:
                    self.draw_board()
                    self.update_status()
                    return
            else:
                self.skip_count = 0

                if self.turn == self.ai_turn:
                    move = best_move(self.board, self.ai_turn, self.ai_depth)
                    if move is not None:
                        row, col = move
                        apply_move(self.board, row, col, self.ai_turn)
                        self.turn = -self.turn
                        self.draw_board()
                        continue
                    else:
                        self.turn = -self.turn
                        continue

                break

        self.draw_board()
        self.update_status()


def main():
    root = tk.Tk()
    app = OthelloGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()