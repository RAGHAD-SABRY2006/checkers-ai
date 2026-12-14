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
FRAME = "#8A6A43"
PIECE_FILL = {"brown": "#4A382B", "beige": BEIGE}
PIECE_INNER = {"brown": "#5E4838", "beige": "#F6EEE1"}
PIECE_OUTLINE = {"brown": "#1F1610", "beige": "#8A6A43"}
KING_COLOR = {"brown": BEIGE, "beige": ESPRESSO}

DIFFICULTY = {"easy": "Easy", "medium": "Medium", "hard": "Hard"}
ALGORITHM = {"alpha_beta": "Alpha-Beta", "minimax": "Minimax"}
FIRST = {"you": "You", "ai": "AI"}

st.set_page_config(page_title="Checkers", page_icon="♛", layout="centered")

STATIC_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap');

.stApp { background: radial-gradient(circle at top, #4d3b2e 0%, %ESPRESSO% 65%); }
.stApp, .stApp p, .stApp label, .stApp h1, .stApp h3, .stApp button {
    font-family: 'Poppins', sans-serif;
}
.stApp p, .stApp label, .stApp span { color: %BEIGE%; }
header[data-testid="stHeader"] { background: transparent; }
footer, [data-testid="stToolbar"] { display: none !important; }

.title {
    text-align: center; color: %CAMEL% !important; font-weight: 700;
    letter-spacing: .3em; font-size: 2.2rem; margin: 0 0 .6rem 0;
}
.banner {
    max-width: 560px; margin: .4rem auto; text-align: center; font-weight: 700;
    background: %CAMEL%; padding: .55rem 1rem; border-radius: 999px;
    box-shadow: 0 4px 14px rgba(0,0,0,.3);
}
.banner, .banner * { color: %ESPRESSO% !important; }
.scores {
    display: flex; justify-content: center; gap: .6rem; flex-wrap: wrap;
    margin: .5rem 0 1rem 0;
}
.chip {
    background: rgba(234,220,200,.12); border: 1px solid rgba(234,220,200,.25);
    border-radius: 999px; padding: .25rem .95rem; font-size: .9rem;
}
.chip, .chip * { color: %BEIGE% !important; }

[data-testid="stExpander"] {
    background: rgba(234,220,200,.07); border: 1px solid rgba(234,220,200,.2);
    border-radius: 14px; max-width: 560px; margin: 0 auto .8rem auto;
}
.st-key-newgame, .st-key-newgame button { width: 100% !important; }
.st-key-newgame button {
    background: %CAMEL% !important; border: none !important;
    border-radius: 10px !important; font-weight: 700;
}
.st-key-newgame button p { color: %ESPRESSO% !important; font-weight: 700; }
.st-key-newgame button:hover { background: #D4B186 !important; }

.st-key-board {
    max-width: 560px; width: 100%; margin: 0 auto; padding: 0 !important;
    border: 10px solid %FRAME%; border-radius: 14px; overflow: hidden;
    background: %FRAME%; box-shadow: 0 12px 34px rgba(0,0,0,.5);
}
.st-key-board,
.st-key-board [data-testid="stVerticalBlock"],
.st-key-board [data-testid="stHorizontalBlock"],
.st-key-board [data-testid="stLayoutWrapper"] { gap: 0 !important; row-gap: 0 !important; }
.st-key-board [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; }
.st-key-board [data-testid="stColumn"],
.st-key-board [data-testid="column"] {
    min-width: 0 !important; flex: 1 1 0 !important; width: auto !important;
}
.st-key-board [data-testid="stColumn"] > div,
.st-key-board [data-testid="column"] > div { width: 100% !important; }

div[class*="st-key-sq_"],
div[class*="st-key-sq_"] [data-testid="stButton"] {
    width: 100% !important; min-width: 0 !important;
}
div[class*="st-key-sq_"] button {
    width: 100% !important; aspect-ratio: 1 / 1; height: auto !important;
    min-height: 0 !important; padding: 0 !important; border: none !important;
    border-radius: 0 !important; line-height: 1; box-shadow: none !important;
    outline: none !important; background-repeat: no-repeat !important;
}
div[class*="st-key-sq_"] button:hover { filter: brightness(1.08); }
div[class*="st-key-sq_"] button p {
    font-size: min(6.5vw, 44px) !important; line-height: 1 !important;
}
"""
for token, value in {
    "%ESPRESSO%": ESPRESSO, "%BEIGE%": BEIGE, "%CAMEL%": CAMEL, "%FRAME%": FRAME,
}.items():
    STATIC_CSS = STATIC_CSS.replace(token, value)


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


def square_style(game, row, col):
    """Return (label, glyph_color, bg_color, bg_image) for one square."""
    dark = (row + col) % 2 == 1
    bg = CAMEL if dark else BEIGE
    if ss.selected == (row, col):
        bg = FRAME

    piece = game.board.get_piece(row, col)
    if piece is not None:
        image = (
            "radial-gradient(circle closest-side, "
            f"{PIECE_INNER[piece.color]} 0 40%, "
            f"{PIECE_FILL[piece.color]} 40% 66%, "
            f"{PIECE_OUTLINE[piece.color]} 66% 72%, transparent 72%)"
        )
        label = "♛" if piece.king else "\u00a0"
        return label, KING_COLOR[piece.color], bg, image

    if (row, col) in ss.moves:
        image = (
            "radial-gradient(circle closest-side, "
            f"{BEIGE} 0 20%, {ESPRESSO} 20% 26%, transparent 26%)"
        )
        return "\u00a0", ESPRESSO, bg, image

    return "\u00a0", ESPRESSO, bg, "none"


game = ss.game

st.markdown("<h1 class='title'>CHECKERS</h1>", unsafe_allow_html=True)

with st.expander("Settings", expanded=not ss.started):
    st.radio("Algorithm", list(ALGORITHM), key="algorithm",
             format_func=ALGORITHM.get, horizontal=True)
    st.radio("Difficulty", list(DIFFICULTY), key="difficulty", index=1,
             format_func=DIFFICULTY.get, horizontal=True)
    st.radio("First move (next new game)", list(FIRST), key="first",
             format_func=FIRST.get, horizontal=True)
    st.button("NEW GAME", key="newgame", on_click=start_game)

state = game.get_game_state() if ss.started else "not_started"

if not ss.started:
    banner = "Press NEW GAME to start"
elif state == "finished":
    winner = game.get_winner()
    if winner is None:
        banner = "It's a draw!"
    else:
        who = "You win!" if winner == PLAYER_COLOR else "AI wins!"
        banner = f"{who} ({winner.capitalize()})"
elif game.current_player == PLAYER_COLOR:
    banner = "Your turn"
else:
    banner = "AI is thinking..."

st.markdown(f"<div class='banner'>{banner}</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='scores'>"
    f"<span class='chip'>You (Brown): <b>{game.brown_score}</b></span>"
    f"<span class='chip'>AI (Beige): <b>{game.beige_score}</b></span>"
    "</div>",
    unsafe_allow_html=True,
)

# ---- board ----
rules = []
with st.container(key="board"):
    for r in range(ROWS):
        cols = st.columns(COLS, gap="small")
        for c in range(COLS):
            label, color, bg, image = square_style(game, r, c)
            key = f"sq_{r}_{c}"
            rules.append(
                f".st-key-{key} button {{ background-color: {bg} !important;"
                f" background-image: {image} !important; }}"
                f".st-key-{key} button p {{ color: {color} !important; }}"
            )
            cols[c].button(label, key=key, on_click=on_square, args=(r, c))

st.markdown(f"<style>{STATIC_CSS}{''.join(rules)}</style>", unsafe_allow_html=True)

# ---- AI turn (after the board is drawn, so the player's move is visible) ----
if ss.started and state == "playing" and game.current_player == AI_COLOR:
    with st.spinner("AI is thinking..."):
        moved = game.play_ai_turn(algorithm=ss.algorithm, difficulty=ss.difficulty)
    clear_selection()
    if not moved:
        game.check_game_over()
    if moved or game.game_state == "finished":
        st.rerun()
