def get_directions(piece):
    if piece.king:
        return [(-1, -1), (-1, 1), (1, -1), (1, 1)]

    if piece.color == "beige":
        return [(1, -1), (1, 1)]

    return [(-1, -1), (-1, 1)]

def get_simple_moves(board, piece):
    moves = []

    for d_row, d_col in get_directions(piece):
        row = piece.row + d_row
        col = piece.col + d_col

        if board.is_inside(row, col) and board.get_piece(row, col) is None:
            moves.append((row, col))

    return moves

def get_capture_moves(board, piece):
   
    moves = []

    for d_row, d_col in get_directions(piece):
        mid_row = piece.row + d_row
        mid_col = piece.col + d_col
        to_row = piece.row + 2 * d_row
        to_col = piece.col + 2 * d_col


        if not board.is_inside(to_row, to_col):
            continue

        middle = board.get_piece(mid_row, mid_col)

        if (
            middle is not None
            and middle.color != piece.color
            and board.get_piece(to_row, to_col) is None
        ):
            moves.append((to_row, to_col))

    return moves

def get_valid_moves(board, piece):

    return get_capture_moves(board, piece) + get_simple_moves(board, piece)


def has_any_capture(board, color):
    for piece in board.get_all_pieces(color):
        if get_capture_moves(board, piece):
            return True

    return False


def get_all_valid_moves(board, color):
    
    must_capture = has_any_capture(board, color)

    result = []

    for piece in board.get_all_pieces(color):
        if must_capture:
            moves = get_capture_moves(board, piece)
        else:
            moves = get_simple_moves(board, piece)

        if moves:
            result.append((piece, moves))

    return result

def get_multi_capture_moves(board, piece, to_row, to_col):
   
    if piece is None:
        return []
    if (
        abs(to_row - piece.row) != 2
        or abs(to_col - piece.col) != 2
    ):
        return []

    if (to_row, to_col) not in get_capture_moves(board, piece):
        return []

    sim_board = board.clone()
    sim_piece = sim_board.get_piece(piece.row, piece.col)
    was_king = sim_piece.king

    mid_row = (piece.row + to_row) // 2
    mid_col = (piece.col + to_col) // 2

    sim_board.remove_piece(sim_board.get_piece(mid_row, mid_col))
    sim_board.move_piece(sim_piece, to_row, to_col)

    if sim_piece.king and not was_king:
        return []

    return get_capture_moves(sim_board, sim_piece)

class MovementValidation:

    def __init__(self, board=None):
        self.board = board

    def get_simple_moves(self, piece):
        return get_simple_moves(self.board, piece)

    def get_capture_moves(self, piece):
        return get_capture_moves(self.board, piece)

    def get_valid_moves(self, piece):
        return get_valid_moves(self.board, piece)

    def has_any_capture(self, color):
        return has_any_capture(self.board, color)

    def get_all_valid_moves(self, color):
        return get_all_valid_moves(self.board, color)

    def get_multi_capture_moves(self, piece, to_row, to_col):
        return get_multi_capture_moves(self.board, piece, to_row, to_col)

    def is_valid_move(self, piece, to_row, to_col):
        if piece is None:
            return False

        if self.has_any_capture(piece.color):
            allowed = self.get_capture_moves(piece)
        else:
            allowed = self.get_simple_moves(piece)

        return (to_row, to_col) in allowed


