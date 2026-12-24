import json
from pathlib import Path

import chess
import streamlit as st

import engine
from board_view import chess_board


@st.cache_data
def load_puzzles() -> dict[str, list[dict]]:
    path = Path(__file__).parent.parent / "puzzles.json"
    return json.loads(path.read_text(encoding="utf-8"))


puzzles = load_puzzles()
state = st.session_state
solved: set[str] = state.solved


def load(number: int):
    """Set up one puzzle of the chosen kind."""
    kind = state.puzzle_kind
    number %= len(puzzles[kind])
    puzzle = puzzles[kind][number]
    state.puzzle = {
        "kind": kind,
        "number": number,
        "fen": puzzle["fen"],
        "first": puzzle["move"],
        "board": chess.Board(puzzle["fen"]),
        "left": int(kind),
        "revision": state.get("puzzle", {}).get("revision", 0) + 1,
        "message": None,
        "hint": None,
    }


def first_unsolved() -> int:
    kind = state.puzzle_kind
    for number, puzzle in enumerate(puzzles[kind]):
        if puzzle["fen"] not in solved:
            return number
    return 0


def answers() -> list[chess.Move]:
    """All the correct moves in the current position."""
    puzzle = state.puzzle
    if not puzzle["board"].move_stack:
        return [chess.Move.from_uci(puzzle["first"])]
    return engine.mating_moves(puzzle["board"], puzzle["left"])


def play(move: chess.Move):
    puzzle = state.puzzle
    puzzle["revision"] += 1
    board = puzzle["board"]
    if move not in answers():
        puzzle["message"] = ("wrong", board.san(move))
        return
    puzzle["hint"] = None
    board.push(move)
    puzzle["left"] -= 1
    if board.is_checkmate():
        puzzle["message"] = ("solved", "")
        solved.add(puzzle["fen"])
    else:
        board.push(engine.longest_defence(board, puzzle["left"]))
        puzzle["message"] = ("right", "")


def hint():
    state.puzzle["hint"] = answers()[0]


state.setdefault("puzzle_kind", "1")
if "puzzle" not in state:
    load(first_unsolved())

puzzle = state.puzzle
board = puzzle["board"]
kind, number = puzzle["kind"], puzzle["number"]
solver = chess.Board(puzzle["fen"]).turn
done = board.is_checkmate()

board_column, panel = st.columns([5, 3], gap="large")

with panel:
    st.segmented_control(
        "Checkmate in",
        list(puzzles),
        key="puzzle_kind",
        persist_state="session",
        format_func=lambda k: f"{k} move{'s' if k != '1' else ''}",
        required=True,
        on_change=lambda: load(first_unsolved()),
        width="stretch",
    )
    st.header(f"Puzzle {number + 1}")
    side = "White" if solver else "Black"
    left = puzzle["left"]
    if not done:
        st.markdown(
            f"**{side} to play.** Checkmate in {left} move{'s' if left > 1 else ''}."
        )

    status, detail = puzzle["message"] or (None, "")
    if status == "solved":
        st.success("**Checkmate!** Puzzle solved.", icon=":material/trophy:")
    elif status == "right":
        st.info("Correct. Now finish it.", icon=":material/check:")
    elif status == "wrong":
        st.warning(
            f"{detail} doesn't force checkmate in time. Try again.",
            icon=":material/close:",
        )

    st.button(
        "Next puzzle",
        icon=":material/arrow_forward:",
        type="primary" if done else "secondary",
        on_click=load,
        args=(number + 1,),
        width="stretch",
    )
    with st.grid(2, min_column_width=120, gap="small"):
        st.button(
            "Hint",
            icon=":material/lightbulb:",
            on_click=hint,
            disabled=done,
            width="stretch",
        )
        st.button(
            "Start over",
            icon=":material/replay:",
            on_click=load,
            args=(number,),
            disabled=not board.move_stack,
            width="stretch",
        )

    total = len(puzzles[kind])
    count = sum(p["fen"] in solved for p in puzzles[kind])
    st.progress(count / total, text=f"{count} of {total} solved")

with board_column:
    chess_board(
        board,
        key="puzzle_board",
        game_id=f"{kind}-{number}",
        revision=puzzle["revision"],
        on_move=None if done else play,
        flipped=not solver,
        arrow=puzzle["hint"],
    )
