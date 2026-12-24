"""The interactive chessboard: drag, click or use the keyboard to move."""

import base64
from collections.abc import Callable
from pathlib import Path

import chess
import chess.svg
import streamlit as st

THEMES = {
    "Forest": ("#EDEFDC", "#5F8A5B"),
    "Walnut": ("#EED9B7", "#A9714B"),
    "Ocean": ("#DEE8EE", "#5C86A3"),
    "Slate": ("#D8DADF", "#737A8A"),
}

_HERE = Path(__file__).parent
_BOARD = st.components.v2.component(
    "chess_board",
    html="<div class='frame'></div>",
    css=(_HERE / "board.css").read_text(encoding="utf-8"),
    js=(_HERE / "board.js").read_text(encoding="utf-8"),
)


def _piece_image(symbol: str) -> str:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 45 45">'
        f"{chess.svg.PIECES[symbol]}</svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


PIECE_IMAGES = {symbol: _piece_image(symbol) for symbol in "PNBRQKpnbrqk"}


def chess_board(
    board: chess.Board,
    *,
    key: str,
    game_id: str,
    revision: int,
    on_move: Callable[[chess.Move], None] | None = None,
    flipped: bool = False,
    arrow: chess.Move | None = None,
    white_chance: float | None = None,
    score: str = "",
) -> None:
    """Draw the board. Leave out `on_move` to make it view-only.

    `revision` must change whenever a move is handled, even a rejected one,
    so that the browser puts the pieces back where they belong.
    """
    legal: dict[str, list[str]] = {}
    if on_move:
        for move in board.legal_moves:
            legal.setdefault(chess.square_name(move.from_square), []).append(
                move.uci()[2:]
            )

    last = board.peek() if board.move_stack else None
    sound = ""
    if last:
        previous = board.copy(stack=1)
        previous.pop()
        if board.is_game_over():
            sound = "end"
        elif board.is_check():
            sound = "check"
        else:
            sound = "capture" if previous.is_capture(last) else "move"

    def handle_move():
        event = st.session_state[key].move
        # Ignore clicks that belong to an older position.
        if not event or event["id"] != game_id or event["ply"] != board.ply():
            return
        try:
            move = chess.Move.from_uci(event["uci"])
        except ValueError:
            return
        if move in board.legal_moves:
            on_move(move)

    light, dark = THEMES[st.session_state.get("board_theme", "Forest")]
    king = board.king(board.turn)
    _BOARD(
        key=key,
        data={
            "id": game_id,
            "ply": board.ply(),
            "revision": revision,
            "pieces": {
                chess.square_name(sq): piece.symbol()
                for sq, piece in board.piece_map().items()
            },
            "images": PIECE_IMAGES,
            "legal": legal,
            "last": [chess.square_name(last.from_square), chess.square_name(last.to_square)]
            if last
            else [],
            "check": chess.square_name(king) if board.is_check() else None,
            "arrow": [chess.square_name(arrow.from_square), chess.square_name(arrow.to_square)]
            if arrow
            else [],
            "flipped": flipped,
            "light": light,
            "dark": dark,
            "sound": sound if st.session_state.get("sounds", True) else "",
            "chance": white_chance,
            "score": score,
        },
        on_move_change=handle_move if on_move else lambda: None,
    )
