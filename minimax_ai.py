import random
import movement_validation

def evaluate_board(board, ai_color):
    if ai_color == "brown":
        opp_color = "beige"
    else:
        opp_color = "brown"

    #material advantage 
    ai_pieces = board.get_all_pieces(ai_color)
    opp_pieces = board.get_all_pieces(opp_color)
    if len(ai_pieces) == 0:
        return -1000
    if len(opp_pieces) == 0:
        return 1000
    
    material_score = len(ai_pieces) - len(opp_pieces)

    #king advantage
    ai_kings = 0
    for piece in ai_pieces:
        if piece.king:
            ai_kings += 1

    opp_kings = 0
    for piece in opp_pieces:
        if piece.king:
            opp_kings += 1

    king_score = ai_kings - opp_kings

    #evaluation function
    king_weight = 2
    score = material_score + (king_weight * king_score)

    #progress
    ai_progress = 0
    for piece in ai_pieces:
        if not piece.king:
            if ai_color == "beige":
                piece_progress = piece.row
            else:
                piece_progress = 7 - piece.row

            ai_progress += piece_progress

    opp_progress = 0
    for piece in opp_pieces:
        if not piece.king:
            if opp_color == "beige":
                piece_progress = piece.row
            else:
                piece_progress = 7 - piece.row

            opp_progress += piece_progress

    progress_score = ai_progress - opp_progress
    progress_weight = 0.1
    
    score += progress_score * progress_weight

    #mobility
    ai_mobility = 0
    for piece, moves in movement_validation.get_all_valid_moves(board, ai_color):
        ai_mobility += len(moves)

    opp_mobility = 0
    for piece, moves in movement_validation.get_all_valid_moves(board, opp_color):
        opp_mobility += len(moves)

    mobility_score = ai_mobility - opp_mobility
    mobility_weight = 0.1
    score += mobility_score * mobility_weight


    #center control
    ai_center = 0
    for piece in ai_pieces:
        if 2 <= piece.row <= 5 and 2 <= piece.col <= 5:
            ai_center+=1


    opp_center = 0
    for piece in opp_pieces:
        if 2 <= piece.row <= 5 and 2 <= piece.col <= 5:
            opp_center+=1

    center_score = ai_center - opp_center
    center_weight = 0.5
    score += center_score * center_weight

    #back row protection
    ai_back = 0
    for piece in ai_pieces:
        if ai_color == "beige":
            if piece.row == 0:
                ai_back +=1
        else:
            if piece.row == 7:
                ai_back += 1

    opp_back = 0
    for piece in opp_pieces:
        if opp_color == "beige":
            if piece.row == 0:
                opp_back +=1
        else:
            if piece.row == 7:
                opp_back += 1


    back_row_score = ai_back - opp_back
    back_row_weight = 0.5
    score += back_row_score * back_row_weight

    return score


def finish_captures(board, piece, start_pos, successors):
    
    captures = movement_validation.get_capture_moves(board, piece)

    if not captures:
        move = (start_pos[0], start_pos[1], piece.row, piece.col)
        successors.append((move, board))
        return

    for next_row, next_col in captures:
        new_board = board.clone()
        new_piece = new_board.get_piece(piece.row, piece.col)
        was_king = new_piece.king

        mid_row = (new_piece.row + next_row) // 2
        mid_col = (new_piece.col + next_col) // 2
        captured_piece = new_board.get_piece(mid_row, mid_col)

        new_board.remove_piece(captured_piece)
        new_board.move_piece(new_piece, next_row, next_col)

        if new_piece.king and not was_king:
            move = (start_pos[0], start_pos[1], new_piece.row, new_piece.col)
            successors.append((move, new_board))
        else:
            finish_captures(new_board, new_piece, start_pos, successors)


def get_successors(board, color):
    successors = []
    all_moves = movement_validation.get_all_valid_moves(board, color)

    for piece, moves in all_moves:
        for destination in moves:
            new_board = board.clone()
            new_piece = new_board.get_piece(piece.row, piece.col)
            to_row, to_col = destination
            was_king = new_piece.king
            start_pos = (piece.row, piece.col)

            if abs(to_row - piece.row) != 2:
                new_board.move_piece(new_piece, to_row, to_col)
                successors.append(((start_pos[0], start_pos[1], to_row, to_col), new_board))
                continue

            mid_row = (piece.row + to_row) // 2
            mid_col = (piece.col + to_col) // 2
            captured_piece = new_board.get_piece(mid_row, mid_col)
            new_board.remove_piece(captured_piece)
            new_board.move_piece(new_piece, to_row, to_col)

            if new_piece.king and not was_king:
                successors.append(((start_pos[0], start_pos[1], to_row, to_col), new_board))
            else:
                finish_captures(new_board, new_piece, start_pos, successors)

    return successors


def minimax(board, depth, maximizing_player, ai_color):
    if depth == 0:
        return evaluate_board(board, ai_color)

    if maximizing_player:
        current_color = ai_color
    else:
        if ai_color == "beige":
            current_color = "brown"
        else:
            current_color = "beige"

    successors = get_successors(board, current_color)

    if not successors:
        if maximizing_player:
            return float('-inf')
        else:
            return float('inf')

    if maximizing_player:
        max_eval = float('-inf')

        for move, new_board in successors:
            eval_score = minimax(new_board, depth - 1, False, ai_color)
            max_eval = max(max_eval, eval_score)

        return max_eval

    else:
        min_eval = float('inf')

        for move, new_board in successors:
            eval_score = minimax(new_board, depth - 1, True, ai_color)
            min_eval = min(min_eval, eval_score)
        return min_eval


def get_best_successor_minimax(board, depth, ai_color):
    best_choices = []
    best_value = float('-inf')

    successors = get_successors(board, ai_color)

    if not successors:
        return None, None

    for move, new_board in successors:

        value = minimax(new_board, depth - 1, False, ai_color)
        if value > best_value:
            best_value = value
            best_choices = [(move, new_board)]
        elif value == best_value:
            best_choices.append((move, new_board))

    return random.choice(best_choices)


def get_best_move_minimax(board, depth, ai_color):
    move, _ = get_best_successor_minimax(board, depth, ai_color)
    return move