import tkinter as tk
from tkinter import messagebox
from board_logic import Board
from game_management import game_management
from movement_validation import MovementValidation
from alpha_beta_ai import AlphaBetaAI
# SETTINGS
SIZE = 100
MAX_SIZE = 100
MIN_SIZE = 36
RESERVED_HEIGHT = 310
ROWS = 8
COLS = 8
AI_COLOR = "beige"
PLAYER_COLOR = "brown"
# COLORS (Camel + Beige + Espresso)
CAMEL = "#C19A6B"
BEIGE = "#EADCC8"
ESPRESSO = "#3E2F24"
BG = ESPRESSO
TEXT = BEIGE
FRAME = "#8A6A43"
LIGHT_SQUARE = BEIGE
DARK_SQUARE = CAMEL
SELECTED = "#8A6A43"
MOVE_DOT = BEIGE
MOVE_DOT_OUTLINE = ESPRESSO
BUTTON = CAMEL
BUTTON_ACTIVE = "#D4B186"
BUTTON_TEXT = ESPRESSO
MENU_PANEL = BEIGE
PANEL_TEXT = ESPRESSO
SEGMENT_OFF = "#DCCBB0"
PIECE_FILL = {"brown": "#4A382B", "beige": BEIGE}
PIECE_OUTLINE = {"brown": "#1F1610", "beige": "#8A6A43"}
PIECE_INNER = {"brown": "#5E4838", "beige": "#F6EEE1"}
KING_COLOR = {"brown": BEIGE, "beige": ESPRESSO}
DISPLAY_NAME = {"brown": "Brown", "beige": "Beige"}
DIFFICULTY_OPTIONS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]
ALGORITHM_OPTIONS = [("alpha_beta", "Alpha-Beta"), ("minimax", "Minimax")]
FIRST_OPTIONS = [("you", "You"), ("ai", "AI")]
# CREATE GAME
def create_game():
    board = Board()
    movement = MovementValidation()
    movement.board = board
    ai = None
    if AI_COLOR is not None:
        ai = AlphaBetaAI(AI_COLOR, depth=4)
    return game_management(board, ai, movement)
# GUI CLASS
class CheckersGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("CHECKERS GAME")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        global SIZE
        available = self.root.winfo_screenheight() - RESERVED_HEIGHT
        SIZE = max(MIN_SIZE, min(MAX_SIZE, available // ROWS))
        self.game = create_game()
        self.playing = False
        self.in_menu = False
        self.menu_items = []
        self.selected = None
        self.moves = []
        self.job = None
        self.locked = False
        self.difficulty_var = tk.StringVar(value="medium")
        self.algorithm_var = tk.StringVar(value="alpha_beta")
        self.first_var = tk.StringVar(value="you")

        # TITLE

        tk.Label(
            self.root,
            text="CHECKERS",
            font=("Arial", 25, "bold"),
            bg=BG,
            fg=TEXT
        ).pack(pady=(6, 2))

        # GAME INFORMATION

        self.label = tk.Label(
            self.root,
            text="",
            font=("Arial", 14, "bold"),
            bg=BG,
            fg=TEXT
        )
        self.label.pack(pady=5)

        # BOARD

        board_frame = tk.Frame(
            self.root,
            bg=FRAME,
            padx=10,
            pady=10
        )
        board_frame.pack(padx=10, pady=10)
        self.canvas = tk.Canvas(
            board_frame,
            width=SIZE * COLS,
            height=SIZE * ROWS,
            highlightthickness=0,
            bg=DARK_SQUARE
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.click)

        # SCORE

        self.score_label = tk.Label(
            self.root,
            text=self.score_text(),
            font=("Arial", 13, "bold"),
            bg=BG,
            fg=TEXT
        )
        self.score_label.pack(pady=(5, 0))
        # --------------------------
        # BUTTONS
        # --------------------------
        buttons = tk.Frame(
            self.root,
            bg=BG
        )
        buttons.pack(pady=8)
        for text, command in (
            ("Main Menu", self.menu),
        ):
            tk.Button(
                buttons,
                text=text,
                width=12,
                command=command,
                bg=BUTTON,
                fg=BUTTON_TEXT,
                activebackground=BUTTON_ACTIVE,
                activeforeground=BUTTON_TEXT,
                relief="flat",
                font=("Arial", 10, "bold")
            ).pack(side="left", padx=5)
        self.menu()
    # HELPERS
    def score_text(self):
        return (
            f"{DISPLAY_NAME['brown']}: {self.game.brown_score}       "
            f"{DISPLAY_NAME['beige']}: {self.game.beige_score}"
        )
    def game_in_progress(self):
        return self.game.game_state == "playing"
    # RESET
    def reset(self):
        if self.job is not None:
            try:
                self.root.after_cancel(self.job)
            except tk.TclError:
                pass
        self.job = None
        self.selected = None
        self.moves = []
        self.locked = False
    # MAIN MENU
    def menu(self):
        self.reset()
        self.playing = False
        self.in_menu = True
        self.label.config(
            text="Main Menu"
        )
        self.score_label.config(
            text=self.score_text()
        )
        self.draw_menu()
    def draw_squares(self, selected=None):
        for row in range(ROWS):
            for col in range(COLS):
                if (row, col) == selected:
                    color = SELECTED
                elif (row + col) % 2 == 1:
                    color = DARK_SQUARE
                else:
                    color = LIGHT_SQUARE
                x = col * SIZE
                y = row * SIZE
                self.canvas.create_rectangle(
                    x, y,
                    x + SIZE, y + SIZE,
                    fill=color,
                    outline=""
                )
    def menu_button(self, text, y, action):
        width = SIZE * COLS
        x1 = width / 2 - SIZE * 2.0
        x2 = width / 2 + SIZE * 2.0
        y1 = y - SIZE * 0.3
        y2 = y + SIZE * 0.3
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=BUTTON,
            outline=FRAME,
            width=2
        )
        self.canvas.create_text(
            width / 2,
            y,
            text=text,
            fill=BUTTON_TEXT,
            font=("Arial", max(10, int(SIZE * 0.26)), "bold")
        )
        self.menu_items.append(((x1, y1, x2, y2), action))
    def menu_choice(self, label, y, options, variable):
        width = SIZE * COLS
        self.canvas.create_text(
            SIZE * 0.75,
            y,
            text=label,
            fill=PANEL_TEXT,
            anchor="w",
            font=("Arial", max(9, int(SIZE * 0.2)), "bold")
        )
        left = SIZE * 2.7
        right = width - SIZE * 0.75
        step = (right - left) / len(options)
        for index, (value, text) in enumerate(options):
            x1 = left + index * step
            x2 = x1 + step
            y1 = y - SIZE * 0.25
            y2 = y + SIZE * 0.25
            selected = variable.get() == value
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=ESPRESSO if selected else SEGMENT_OFF,
                outline=FRAME,
                width=2
            )
            self.canvas.create_text(
                (x1 + x2) / 2,
                y,
                text=text,
                fill=BEIGE if selected else PANEL_TEXT,
                font=("Arial", max(8, int(SIZE * 0.18)), "bold")
            )
            self.menu_items.append(
                (
                    (x1, y1, x2, y2),
                    lambda v=variable, val=value: self.set_choice(v, val)
                )
            )
    def set_choice(self, variable, value):
        variable.set(value)
        self.draw_menu()
    def draw_menu(self):
        self.canvas.delete("all")
        self.menu_items = []
        self.draw_squares()
        width = SIZE * COLS
        self.canvas.create_rectangle(
            SIZE * 0.35, SIZE * 0.3,
            width - SIZE * 0.35, SIZE * 7.7,
            fill=MENU_PANEL,
            outline=FRAME,
            width=4
        )
        self.canvas.create_text(
            width / 2,
            SIZE * 1.0,
            text="CHECKERS",
            fill=PANEL_TEXT,
            font=("Arial", max(18, int(SIZE * 0.55)), "bold")
        )
        if self.game_in_progress():
            self.menu_button("RESUME GAME", SIZE * 2.0, self.resume)
            self.menu_button("NEW GAME", SIZE * 2.8, self.start)
        else:
            self.menu_button("NEW GAME", SIZE * 2.4, self.start)
        if AI_COLOR is not None:
            self.menu_choice(
                "Algorithm", SIZE * 3.7,
                ALGORITHM_OPTIONS, self.algorithm_var
            )
            self.menu_choice(
                "Difficulty", SIZE * 4.3,
                DIFFICULTY_OPTIONS, self.difficulty_var
            )
            self.menu_choice(
                "First move", SIZE * 4.9,
                FIRST_OPTIONS, self.first_var
            )
        self.menu_button("EXIT", SIZE * 5.7, self.root.destroy)
        self.canvas.create_text(
            width / 2,
            SIZE * 6.6,
            text="First move applies to the next new game",
            fill=PANEL_TEXT,
            font=("Arial", max(8, int(SIZE * 0.17)))
        )
    def menu_click(self, event):
        for (x1, y1, x2, y2), action in self.menu_items:
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                action()
                return
    # START / RESUME GAME
    def start(self):
        self.reset()
        self.in_menu = False
        try:
            first = "brown" if self.first_var.get() == "you" else "beige"
            if AI_COLOR is None:
                first = "brown"
            self.game.start_new_game(first_player=first)
            self.playing = True
            self.after_turn()
        except Exception as error:
            self.playing = False
            messagebox.showerror(
                "Game Error",
                str(error)
            )
    def resume(self):
        if not self.game_in_progress():
            self.start()
            return
        self.reset()
        self.in_menu = False
        self.playing = True
        chain_piece = self.game.chain_piece
        if chain_piece is not None:
            self.selected = (chain_piece.row, chain_piece.col)
            self.moves = self.game.movement.get_capture_moves(chain_piece)
            self.locked = True
        self.after_turn()
    # VALID MOVES
    def valid_moves(self, piece):
        movement = self.game.movement
        if movement.has_any_capture(piece.color):
            return movement.get_capture_moves(piece)
        return movement.get_valid_moves(piece)
    # DRAW BOARD
    def draw(self):
        self.canvas.delete("all")
        # Draw squares
        self.draw_squares(self.selected)
        # Draw pieces
        for piece in self.game.board.get_all_pieces():
            x = piece.col * SIZE
            y = piece.row * SIZE
            fill = PIECE_FILL[piece.color]
            outline = PIECE_OUTLINE[piece.color]
            inner = PIECE_INNER[piece.color]
            self.canvas.create_oval(
                x + SIZE * 0.1, y + SIZE * 0.1,
                x + SIZE * 0.9, y + SIZE * 0.9,
                fill=fill,
                outline=outline,
                width=3
            )
            self.canvas.create_oval(
                x + SIZE * 0.23, y + SIZE * 0.23,
                x + SIZE * 0.77, y + SIZE * 0.77,
                fill=inner,
                outline=outline,
                width=1
            )
            if piece.king:
                self.canvas.create_text(
                    x + SIZE / 2,
                    y + SIZE / 2,
                    text="♛",
                    fill=KING_COLOR[piece.color],
                    font=("Arial", max(12, int(SIZE * 0.38)), "bold")
                )
        # Draw possible moves
        for row, col in self.moves:
            x = col * SIZE
            y = row * SIZE
            self.canvas.create_oval(
                x + SIZE * 0.36, y + SIZE * 0.36,
                x + SIZE * 0.64, y + SIZE * 0.64,
                fill=MOVE_DOT,
                outline=MOVE_DOT_OUTLINE,
                width=2
            )
        # Update information
        self.label.config(
            text=f"Current Turn: {DISPLAY_NAME[self.game.get_current_player()]}"
        )
        self.score_label.config(
            text=self.score_text()
        )
    # MOUSE CLICK
    def click(self, event):
        if self.in_menu:
            self.menu_click(event)
            return
        if not self.playing:
            return
        player = self.game.get_current_player()
        if AI_COLOR is not None and player == AI_COLOR:
            return
        row = event.y // SIZE
        col = event.x // SIZE
        if not (0 <= row < ROWS and 0 <= col < COLS):
            return
        try:
            # --------------------------
            # MOVE SELECTED PIECE
            # --------------------------
            if (row, col) in self.moves:
                piece = self.game.board.get_piece(
                    *self.selected
                )
                result = self.game.make_move(
                    piece, row, col
                )
                if not result:
                    self.draw()
                    return
                if self.game.chain_piece is not None:
                    piece = self.game.chain_piece
                    self.selected = (
                        piece.row,
                        piece.col
                    )
                    self.moves = (
                        self.game.movement.get_capture_moves(piece)
                    )
                    self.locked = True
                else:
                    self.selected = None
                    self.moves = []
                    self.locked = False
                self.after_turn()
            # --------------------------
            # SELECT PIECE
            # --------------------------
            elif not self.locked:
                piece = self.game.board.get_piece(
                    row, col
                )
                self.selected = None
                self.moves = []
                if piece and piece.color == player:
                    self.selected = (row, col)
                    self.moves = self.valid_moves(piece)
                self.draw()
        except Exception as error:
            messagebox.showerror(
                "Move Error",
                str(error)
            )
            self.draw()
    # AFTER TURN
    def after_turn(self):
        self.draw()
        if self.game.check_game_over():
            self.playing = False
            self.game_over(
                self.game.get_winner()
            )
            return
        if (
            AI_COLOR is not None
            and self.game.get_current_player() == AI_COLOR
        ):
            self.job = self.root.after(
                400,
                self.ai_turn
            )
    # AI TURN
    def ai_turn(self):
        self.job = None
        if not self.playing:
            return
        try:
            moved = self.game.play_ai_turn(
                algorithm=self.algorithm_var.get(),
                difficulty=self.difficulty_var.get()
            )
            if not moved:
                self.game.check_game_over()
            self.after_turn()
        except Exception as error:
            self.playing = False
            messagebox.showerror(
                "AI Error",
                str(error)
            )
    # GAME OVER
    def game_over(self, winner):
        scores = (
            f"{DISPLAY_NAME['brown']}: {self.game.brown_score}\n"
            f"{DISPLAY_NAME['beige']}: {self.game.beige_score}"
        )
        if winner is None:
            text = "It's a Draw!\n" + scores
        else:
            text = f"Winner: {DISPLAY_NAME[winner]}\n" + scores
        if messagebox.askyesno(
            "Game Over",
            text + "\n\nPlay again?"
        ):
            self.start()
        else:
            self.menu()
# RUN
def run():
    app = CheckersGUI()
    app.root.mainloop()
if __name__ == "__main__":
    run()
