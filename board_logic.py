ROWS = 8
COLS = 8


class Piece:
    def __init__(self, row, col, color, king=False):
        self.row = row
        self.col = col
        self.color = color
        self.king = king

    def make_king(self):
        self.king = True




class Board:
    def __init__(self):
        self.board = []
        self.create_initial_board()

    def create_initial_board(self):
        self.board = []
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    if row < 3:
                        self.board[row].append(Piece(row, col, "beige"))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, "brown"))
                    else:
                        self.board[row].append(None)
                else:
                    self.board[row].append(None)

    def is_inside(self, row, col):
        return 0 <= row < ROWS and 0 <= col < COLS

    def get_piece(self, row, col):
        if not self.is_inside(row, col):
            return None
        return self.board[row][col]

    def get_all_pieces(self, color=None):
        pieces = []
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece is not None:
                    if color is None or piece.color == color:
                        pieces.append(piece)
        return pieces

    def move_piece(self, piece, to_row, to_col):
        if piece is None:
            return False
        if not self.is_inside(to_row, to_col):
            return False
        if self.board[to_row][to_col] is not None:
            return False

        self.board[piece.row][piece.col] = None
        self.board[to_row][to_col] = piece
        piece.row = to_row
        piece.col = to_col

        if (piece.color == "beige" and to_row == ROWS - 1) or (
            piece.color == "brown" and to_row == 0
        ):
            self.promote_piece(piece)

        return True

    def remove_piece(self, piece):
        if piece is None:
            return False
        if self.is_inside(piece.row, piece.col):
            self.board[piece.row][piece.col] = None
            return True
        return False

    def promote_piece(self, piece):
        if piece is None:
            return False
        piece.make_king()
        return True

    def clone(self):
        new_board = Board()
        new_board.board = []
        for row in range(ROWS):
            new_board.board.append([])
            for col in range(COLS):
                piece = self.board[row][col]
                if piece is not None:
                    new_board.board[row].append(
                        Piece(piece.row, piece.col, piece.color, piece.king)
                    )
                else:
                    new_board.board[row].append(None)
        return new_board