import streamlit as st

from board_logic import Board
from game_management import game_management
from movement_validation import MovementValidation
from alpha_beta_ai import AlphaBetaAI

ROWS = 8
COLS = 8
AI_COLOR = "beige"
PLAYER_COLOR = "brown"

CAMEL = "#C19A6B"
BEIGE = "#EADCC8"
ESPRESSO = "#3E2F24"
SELECTED = "#8A6A43"
PIECE_COLOR = {"brown": "#4A382B", "beige": "#F6EEE1"}

DIFFICULTY = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}
ALGORITHM = {"alpha_beta": "Alpha-Beta", "minimax": "Minimax"}
FIRST = {"you": "You", "ai": "AI"}

st.set_page_config(page_title="Checkers", page_icon="♟️", layout="centered")


def create_game():
    board = Board()
    movement = MovementValidation(board)
    ai = AlphaBetaAI(AI_COLOR, depth=4)
    return game_management(board, ai, movement)


ss = st.session_state
if "game" not in ss:
    ss.game = create_game()
    ss.selected = None
    ss.moves = []
    ss.locked = False
    ss.started = False


def clear_selection():
    ss.selected = None
    ss.moves = []
    ss.locked = False


def start_game():
    first = PLAYER_COLOR if ss.first == "you" else AI_COLOR
    ss.game.start_new_game(first_player=first)
    clear_selection()
    ss.started = True


def valid_moves(piece):
    movement = ss.game.movement
    if movement.has_any_capture(piece.color):
        return movement.get_capture_moves(piece)
    return movement.get_valid_moves(piece)


def on_square(row, col):
    game = ss.game
    if not ss.started or game.game_state != "playing":
        return
    if game.current_player != PLAYER_COLOR:
        return

    if (row, col) in ss.moves:
        piece = game.board.get_piece(*ss.selected)
        game.make_move(piece, row, col)
        if game.chain_piece is not None:
            p = game.chain_piece
            ss.selected = (p.row, p.col)
            ss.moves = game.movement.get_capture_moves(p)
            ss.locked = True
        else:
            clear_selection()
    elif not ss.locked:
        piece = game.board.get_piece(row, col)
        ss.selected = None
        ss.moves = []
        if piece is not None and piece.color == PLAYER_COLOR:
            ss.selected = (row, col)
            ss.moves = valid_moves(piece)


def square_label_and_color(game, row, col):
    """Return (label, text_color, background) for one square."""
    dark = (row + col) % 2 == 1
    bg = CAMEL if dark else BEIGE
    if ss.selected == (row, col):
        bg = SELECTED

    piece = game.board.get_piece(row, col)
    if piece is not None:
        return ("♛" if piece.king else "●", PIECE_COLOR[piece.color], bg)
    if (row, col) in ss.moves:
        return ("•", ESPRESSO, bg)
    return ("\u00a0", ESPRESSO, bg)


def inject_css(rules):
    base = f"""
    .stApp {{ background: {ESPRESSO}; }}
    h1, h2, h3, p, label, span, div[data-testid="stMarkdownContainer"] {{ color: {BEIGE}; }}
    .st-key-board,
    .st-key-board [data-testid="stVerticalBlock"],
    .st-key-board [data-testid="stHorizontalBlock"],
    .st-key-board [data-testid="stLayoutWrapper"] {{ gap: 0 !important; row-gap: 0 !important; }}
    .st-key-board [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; }}
    .st-key-board [data-testid="stColumn"],
    .st-key-board [data-testid="column"] {{
        min-width: 0 !important; flex: 1 1 0 !important; width: auto !important;
    }}
    .st-key-board [data-testid="stColumn"] > div,
    .st-key-board [data-testid="column"] > div {{ width: 100% !important; }}
    div[class*="st-key-sq_"],
    div[class*="st-key-sq_"] [data-testid="stButton"] {{
        width: 100% !important; min-width: 0 !important;
    }}
    div[class*="st-key-sq_"] button {{
        width: 100% !important; aspect-ratio: 1 / 1; height: auto !important;
        min-height: 0 !important; padding: 0 !important;
        border: none !important; border-radius: 0 !important; line-height: 1;
    }}
    div[class*="st-key-sq_"] button p {{
        font-size: min(9vw, 72px) !important; line-height: 1 !important;
    }}
    """
    st.markdown(f"<style>{base}{rules}</style>", unsafe_allow_html=True)


game = ss.game

st.markdown("<h1 style='text-align:center'>CHECKERS</h1>", unsafe_allow_html=True)

with st.expander("Settings", expanded=not ss.started):
    st.radio("Algorithm", list(ALGORITHM), key="algorithm",
             format_func=ALGORITHM.get, horizontal=True)
    st.radio("Difficulty", list(DIFFICULTY), key="difficulty", index=1,
             format_func=DIFFICULTY.get, horizontal=True)
    st.radio("First move (next new game)", list(FIRST), key="first",
             format_func=FIRST.get, horizontal=True)
    st.button("NEW GAME", on_click=start_game, use_container_width=True)

state = game.get_game_state() if ss.started else "not_started"

if not ss.started:
    st.info("Press NEW GAME to start.")
elif state == "finished":
    winner = game.get_winner()
    if winner is None:
        st.success("It's a draw!")
    else:
        who = "You" if winner == PLAYER_COLOR else "AI"
        st.success(f"Winner: {who} ({winner.capitalize()})")
else:
    turn = "Your turn" if game.current_player == PLAYER_COLOR else "AI is thinking..."
    st.markdown(f"<h3 style='text-align:center'>{turn}</h3>", unsafe_allow_html=True)

st.markdown(
    f"<p style='text-align:center'>Brown (you): <b>{game.brown_score}</b>"
    f" &nbsp;&nbsp; Beige (AI): <b>{game.beige_score}</b></p>",
    unsafe_allow_html=True,
)

# ---- board ----
rules = []
with st.container(key="board"):
    for r in range(ROWS):
        cols = st.columns(COLS, gap="small")
        for c in range(COLS):
            label, color, bg = square_label_and_color(game, r, c)
            key = f"sq_{r}_{c}"
            rules.append(
                f".st-key-{key} button {{ background: {bg} !important; }}"
                f".st-key-{key} button p {{ color: {color} !important; }}"
            )
            cols[c].button(label, key=key, on_click=on_square, args=(r, c))

inject_css("".join(rules))

# ---- AI turn (after the board is drawn, so the player's move is visible) ----
if ss.started and state == "playing" and game.current_player == AI_COLOR:
    with st.spinner("AI is thinking..."):
        moved = game.play_ai_turn(algorithm=ss.algorithm, difficulty=ss.difficulty)
    clear_selection()
    if not moved:
        game.check_game_over()
    if moved or game.game_state == "finished":
        st.rerun()
