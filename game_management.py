class game_management:
    DRAW_LIMIT = 100

    def __init__(self, board, ai, movement):

        self.board = board
        self.ai_player = "beige"
        self.player = "brown"
        self.game_state = "not_started"
        self.winner = None
        self.ai = ai
        self.movement = movement
        self.current_player = self.ai_player
        self.chain_piece = None
        self.beige_score = 0
        self.brown_score = 0
        self.turns_without_capture = 0

    def start_new_game(self, first_player=None):

        self.game_state = "playing"
        self.winner = None
        self.current_player = first_player or self.ai_player
        self.board.create_initial_board()
        self.movement.board = self.board
        self.beige_pieces = self.board.get_all_pieces("beige")
        self.brown_pieces = self.board.get_all_pieces("brown")
        self.chain_piece = None
        self.beige_score = 0
        self.brown_score = 0
        self.turns_without_capture = 0

    def switch_turn(self):

        if self.current_player == self.ai_player:
            self.current_player = self.player
        else:
            self.current_player = self.ai_player

    def get_current_player(self):

        return self.current_player

    def get_opponent(self, color):

        if color == "beige":
            return "brown"

        return "beige"

    def check_game_over(self):

        if self.game_state == "finished":
            return True

        beige_pieces = self.board.get_all_pieces("beige")
        brown_pieces = self.board.get_all_pieces("brown")

        if len(beige_pieces) == 0 and len(brown_pieces) == 0:
            self.winner = None
            self.game_state = "finished"
            return True

        if len(beige_pieces) == 0:
            self.winner = "brown"
            self.game_state = "finished"
            return True

        if len(brown_pieces) == 0:
            self.winner = "beige"
            self.game_state = "finished"
            return True

        if self.chain_piece is None:

            moves = self.movement.get_all_valid_moves(self.current_player)

            if len(moves) == 0:
                self.winner = self.get_opponent(self.current_player)
                self.game_state = "finished"
                return True

        if self.turns_without_capture >= self.DRAW_LIMIT:
            self.winner = None
            self.game_state = "finished"
            return True

        self.game_state = "playing"
        self.winner = None

        return False

    def play_ai_turn(self, algorithm="alpha_beta", difficulty="medium"):
        
        if self.game_state != "playing" or self.current_player != self.ai_player:
            return False

        move = self.ai.choose_move( self.board,algorithm=algorithm, difficulty=difficulty)

        new_board = self.ai.best_board

        if move is None or new_board is None:
            self.check_game_over()
            return False

        old_beige = len(self.board.get_all_pieces("beige"))
        old_brown = len(self.board.get_all_pieces("brown"))

        new_beige = len(new_board.get_all_pieces("beige"))
        new_brown = len(new_board.get_all_pieces("brown"))

        captured_brown = old_brown - new_brown
        captured_beige = old_beige - new_beige

        self.beige_score += captured_brown
        self.brown_score += captured_beige

        if captured_brown + captured_beige > 0:
            self.turns_without_capture = 0
        else:
            self.turns_without_capture += 1

        self.board = new_board
        self.movement.board = new_board

        self.beige_pieces = new_board.get_all_pieces("beige")
        self.brown_pieces = new_board.get_all_pieces("brown")

        self.chain_piece = None
        self.switch_turn()
        self.check_game_over()
        return True

    def make_capture(self, piece, to_row, to_col):

        if piece is None:
            return False

        middle_row = (piece.row + to_row) // 2
        middle_col = (piece.col + to_col) // 2

        captured_piece = self.board.get_piece(middle_row, middle_col)

        if captured_piece is None:
            return False

        self.board.remove_piece(captured_piece)
        self.calc_score(captured_piece.color)
        self.board.move_piece(piece, to_row, to_col)

        self.chain_piece = None
        self.turns_without_capture = 0
        self.switch_turn()
        self.check_game_over()
        return True

    def make_multi_capture(self, piece, to_row, to_col):

        if piece is None:
            return False

        middle_row = (piece.row + to_row) // 2
        middle_col = (piece.col + to_col) // 2

        captured_piece = self.board.get_piece(middle_row, middle_col)

        if captured_piece is None:
            return False

        self.board.remove_piece(captured_piece)
        self.calc_score(captured_piece.color)
        self.board.move_piece(piece, to_row, to_col)

        self.chain_piece = piece
        self.turns_without_capture = 0
        return True

    def make_move(self, piece, to_row, to_col):

        if self.game_state != "playing":
            return False

        if piece is None or piece.color != self.current_player:
            return False

        if self.chain_piece is not None and piece is not self.chain_piece:
            return False

        if not self.movement.is_valid_move(piece, to_row, to_col):
            return False

        if (to_row, to_col) in self.movement.get_capture_moves(piece):

            more_captures = self.movement.get_multi_capture_moves( piece, to_row, to_col )

            if more_captures:
                return self.make_multi_capture(piece, to_row, to_col)

            return self.make_capture(piece, to_row, to_col)

        self.board.move_piece(piece, to_row, to_col)
        self.turns_without_capture += 1
        self.switch_turn()
        self.check_game_over()
        return True

    def get_game_state(self):

        if self.game_state == "playing":
            self.check_game_over()

        return self.game_state

    def calc_score(self, captured_color):

        if captured_color == "beige":
            self.brown_score += 1
        elif captured_color == "brown":
            self.beige_score += 1

        return {
            "beige": self.beige_score,
            "brown": self.brown_score
        }

    def get_winner(self):

        if self.game_state == "finished":
            return self.winner

        return None