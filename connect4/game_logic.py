import copy
import math
import random

PLAYER_PIECE = 1
AI_PIECE = 2
EMPTY = 0
ROWS = 6
COLS = 7
WINDOW_LENGTH = 4

class Connect4:
    def __init__(self):
        self.rows = ROWS
        self.cols = COLS
        self.board = [[EMPTY for _ in range(self.cols)] for _ in range(self.rows)]

    def reset(self):
        self.board = [[EMPTY for _ in range(self.cols)] for _ in range(self.rows)]

    def make_move(self, col, piece, board=None):
        if board is None:
            board = self.board
        for r in range(self.rows-1, -1, -1):
            if board[r][col] == EMPTY:
                board[r][col] = piece
                return True
        return False

    def is_valid_location(self, col, board=None):
        if board is None:
            board = self.board
        return board[0][col] == EMPTY

    def get_next_open_row(self, col, board=None):
        if board is None:
            board = self.board
        for r in range(self.rows-1, -1, -1):
            if board[r][col] == EMPTY:
                return r
        return None

    def winning_move(self, piece, board=None):
        if board is None:
            board = self.board
        # Comprobación horizontal (misma fila, columnas consecutivas)
        for r in range(self.rows):
            for c in range(self.cols-3):
                if all(board[r][c+i] == piece for i in range(4)):
                    return True
        # Comprobación vertical (misma columna, filas consecutivas)
        for c in range(self.cols):
            for r in range(self.rows-3):
                if all(board[r+i][c] == piece for i in range(4)):
                    return True
        # Comprobación diagonal positiva (\)
        for r in range(self.rows-3):
            for c in range(self.cols-3):
                if all(board[r+i][c+i] == piece for i in range(4)):
                    return True
        # Comprobación diagonal negativa (/)
        for r in range(3, self.rows):
            for c in range(self.cols-3):
                if all(board[r-i][c+i] == piece for i in range(4)):
                    return True
        return False

    def get_valid_locations(self, board=None):
        if board is None:
            board = self.board
        return [c for c in range(self.cols) if self.is_valid_location(c, board)]

    def is_terminal_node(self, board=None):
        if board is None:
            board = self.board
        return self.winning_move(PLAYER_PIECE, board) or self.winning_move(AI_PIECE, board) or len(self.get_valid_locations(board)) == 0

    def evaluate_window(self, window, piece):
        score = 0
        opp_piece = PLAYER_PIECE if piece == AI_PIECE else AI_PIECE
        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2
        if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
            score -= 4
        return score

    def evaluate_position(self, board, piece):
        score = 0
        # Puntuar la columna central (tener fichas en el centro es ventajoso)
        center_array = [board[r][self.cols//2] for r in range(self.rows)]
        center_count = center_array.count(piece)
        score += center_count * 3
        # Evaluación horizontal
        for r in range(self.rows):
            row_array = [board[r][c] for c in range(self.cols)]
            for c in range(self.cols-3):
                window = row_array[c:c+WINDOW_LENGTH]
                score += self.evaluate_window(window, piece)
        # Evaluación vertical
        for c in range(self.cols):
            col_array = [board[r][c] for r in range(self.rows)]
            for r in range(self.rows-3):
                window = col_array[r:r+WINDOW_LENGTH]
                score += self.evaluate_window(window, piece)
        # Evaluación diagonal positiva (\)
        for r in range(self.rows-3):
            for c in range(self.cols-3):
                window = [board[r+i][c+i] for i in range(WINDOW_LENGTH)]
                score += self.evaluate_window(window, piece)
        # Evaluación diagonal negativa (/)
        for r in range(self.rows-3):
            for c in range(self.cols-3):
                window = [board[r+3-i][c+i] for i in range(WINDOW_LENGTH)]
                score += self.evaluate_window(window, piece)
        return score

    def minimax(self, board, depth, alpha, beta, maximizingPlayer):
        valid_locations = self.get_valid_locations(board)
        is_terminal = self.is_terminal_node(board)
        if depth == 0 or is_terminal:
            if is_terminal:
                if self.winning_move(AI_PIECE, board):
                    # Si la IA gana en este nodo terminal, devuelve una puntuación muy alta
                    return (None, 100000000000000)
                elif self.winning_move(PLAYER_PIECE, board):
                    # Si el jugador gana en este nodo terminal, devuelve una puntuación muy baja
                    return (None, -10000000000000)
                else: # Juego terminado, no hay más movimientos
                    # Empate: tablero lleno sin ganador
                    return (None, 0)
            else: # Profundidad es cero
                # Profundidad alcanzada: evaluar posición
                return (None, self.evaluate_position(board, AI_PIECE))
        if maximizingPlayer:
            # Jugador maximizador (IA)
            value = -math.inf
            best_col = random.choice(valid_locations)
            for col in valid_locations:
                row = self.get_next_open_row(col, board)
                temp_board = copy.deepcopy(board)
                temp_board[row][col] = AI_PIECE
                new_score = self.minimax(temp_board, depth-1, alpha, beta, False)[1]
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_col, value
        else: # Jugador minimizador (humano en la simulación)
            value = math.inf
            best_col = random.choice(valid_locations)
            for col in valid_locations:
                row = self.get_next_open_row(col, board)
                temp_board = copy.deepcopy(board)
                temp_board[row][col] = PLAYER_PIECE
                new_score = self.minimax(temp_board, depth-1, alpha, beta, True)[1]
                if new_score < value:
                    value = new_score
                    best_col = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return best_col, value

    # Ayudante: convertir/mostrar tablero (ya es lista anidada). Utilidad para depuración
    def print_board(self, board=None):
        if board is None:
            board = self.board
        for r in board:
            print(r)
# Prueba rápida del módulo
if __name__ == '__main__':
    g = Connect4()
    g.make_move(3, PLAYER_PIECE)
    g.make_move(3, AI_PIECE)
    g.print_board()