import chess
import streamlit as st

import engine
from board_view import chess_board
from game import COMPUTER, FRIEND, captured, opening_name, san_moves, start_game

game = st.session_state.game
board = game.board

ENDINGS = {
    chess.Termination.CHECKMATE: "Checkmate",
    chess.Termination.STALEMATE: "Stalemate",
    chess.Termination.INSUFFICIENT_MATERIAL: "Not enough pieces left to checkmate",
    chess.Termination.FIFTY_MOVES: "Fifty moves without a capture or pawn move",
    chess.Termination.SEVENTYFIVE_MOVES: "Seventy-five moves without a capture or pawn move",
    chess.Termination.THREEFOLD_REPETITION: "The same position came up three times",
    chess.Termination.FIVEFOLD_REPETITION: "The same position came up five times",
}


@st.cache_data(show_spinner=False, max_entries=2000)
def quick_look(fen: str) -> tuple[int, str | None]:
    score, move = engine.analyse(chess.Board(fen), seconds=0.4)
    return score, move.uci() if move else None


@st.dialog("New game")
def new_game_dialog():
    opponent = st.segmented_control(
        "Opponent",
        [COMPUTER, FRIEND],
        default=game.opponent,
        required=True,
        width="stretch",
    )
    level, side = game.level, "White"
    if opponent == COMPUTER:
        level = st.segmented_control(
            "Level",
            list(engine.LEVELS),
            default=game.level,
            required=True,
            width="stretch",
        )
        side = st.segmented_control(
            "Your pieces",
            ["White", "Random", "Black"],
            default="White",
            required=True,
            width="stretch",
        )
    else:
        st.caption("Take turns on this device. White moves first.")
    if st.button("Start game", type="primary", width="stretch"):
        start_game(opponent, level, side)
        st.rerun()


def show_hint():
    uci = quick_look(board.fen())[1]
    game.hint = chess.Move.from_uci(uci) if uci else None


def resign():
    game.resigned = game.human if game.opponent == COMPUTER else board.turn


def flip():
    game.flipped = not game.flipped


def open_review():
    st.session_state.review_pgn = game.pgn()
    st.session_state.review_ply = 0


def player_line(color: chess.Color):
    taken, lead = captured(board, color)
    active = board.turn == color and not game.over
    icon = ":material/play_arrow:" if active else ":material/person:"
    line = f"{icon} **{game.player_name(color)}**"
    if game.opponent == COMPUTER:
        line += f" · {'White' if color else 'Black'}"
    if taken:
        line += f" {taken}"
    if lead > 0:
        line += f" +{lead}"
    st.markdown(line)


def status_message():
    if game.over:
        if game.resigned is not None:
            winner, reason = not game.resigned, "Resignation"
        else:
            winner = game.outcome.winner
            reason = ENDINGS.get(game.outcome.termination, "Game over")
        if winner is None:
            st.info(f"**Draw.** {reason}.", icon=":material/handshake:")
        elif game.opponent == FRIEND:
            st.success(
                f"**{game.player_name(winner)} wins!** {reason}.",
                icon=":material/trophy:",
            )
        elif winner == game.human:
            st.success(f"**You win!** {reason}.", icon=":material/trophy:")
        else:
            st.error(f"**You lost.** {reason}.", icon=":material/flag:")
        return
    if game.computer_to_move:
        text = "Computer is thinking…"
    elif game.opponent == COMPUTER:
        text = "Your move"
    else:
        text = f"{game.player_name(board.turn)} to move"
    st.subheader(f"{text}{' · check!' if board.is_check() else ''}")


board_column, panel = st.columns([5, 3], gap="large")

with panel:
    if st.button(
        "New game", icon=":material/add:", type="primary", width="stretch", key="new"
    ):
        new_game_dialog()

    status_message()

    moves = san_moves(board)
    with st.container(border=True):
        st.markdown(f"**{opening_name(moves) or 'Moves'}**")
        with st.container(height=230, border=False, autoscroll=True):
            if moves:
                rows = ["| | White | Black |", "|---|---|---|"]
                for i in range(0, len(moves), 2):
                    reply = moves[i + 1] if i + 1 < len(moves) else ""
                    rows.append(f"| {i // 2 + 1}. | {moves[i]} | {reply} |")
                st.markdown("\n".join(rows))
            else:
                st.caption(
                    "Drag a piece, or click it and then click a square. "
                    "The moves will be listed here."
                )

    can_play = not game.over and not game.computer_to_move
    with st.grid(2, min_column_width=120, gap="small"):
        st.button(
            "Undo",
            icon=":material/undo:",
            on_click=game.undo,
            disabled=not game.can_undo or game.computer_to_move,
            width="stretch",
        )
        st.button(
            "Hint",
            icon=":material/lightbulb:",
            on_click=show_hint,
            disabled=not can_play,
            width="stretch",
        )
        st.button(
            "Flip board", icon=":material/swap_vert:", on_click=flip, width="stretch"
        )
        st.button(
            "Resign",
            icon=":material/flag:",
            on_click=resign,
            disabled=not can_play or not moves,
            width="stretch",
        )
        if st.button(
            "Review game",
            icon=":material/query_stats:",
            on_click=open_review,
            disabled=not moves,
            width="stretch",
        ):
            st.switch_page("app_pages/review.py")
        st.download_button(
            "Save game",
            game.pgn(),
            file_name="chess-game.pgn",
            mime="application/x-chess-pgn",
            icon=":material/download:",
            on_click="ignore",
            disabled=not moves,
            width="stretch",
        )
    show_score = st.toggle(
        "Show who is winning",
        key="show_score",
        persist_state="session",
        help="Adds a bar beside the board. More white means White is doing better.",
    )

with board_column:
    bottom = not game.flipped
    player_line(not bottom)
    board_slot = st.container()
    player_line(bottom)

chance, score = None, ""
if show_score:
    value = quick_look(board.fen())[0]
    if game.over and game.result != "1/2-1/2":
        value = engine.MATE if game.result == "1-0" else -engine.MATE
    elif game.over:
        value = 0
    chance, score = engine.win_chance(value), engine.score_text(value)

with board_slot:
    chess_board(
        board,
        key="play_board",
        game_id=game.id,
        revision=game.revision,
        on_move=game.push if can_play else None,
        flipped=game.flipped,
        arrow=game.hint,
        white_chance=chance,
        score=score,
    )

# The board is already on screen, so the computer can take its time here.
if game.computer_to_move:
    game.push(engine.choose_move(board, game.level))
    st.rerun()
