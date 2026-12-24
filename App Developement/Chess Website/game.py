"""Everything about the game being played, kept in st.session_state.game."""

import random
import uuid
from dataclasses import dataclass, field
from datetime import date

import chess
import chess.pgn
import streamlit as st

COMPUTER = "Computer"
FRIEND = "Friend"

SYMBOLS = {"p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛"}
START_COUNT = {"p": 8, "n": 2, "b": 2, "r": 2, "q": 1}
POINTS = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9}

OPENINGS = {
    "e4": "King's Pawn Opening",
    "d4": "Queen's Pawn Opening",
    "c4": "English Opening",
    "Nf3": "Réti Opening",
    "f4": "Bird's Opening",
    "b3": "Larsen's Opening",
    "e4 e5": "Open Game",
    "e4 e5 Nf3 Nc6": "King's Knight Opening",
    "e4 e5 Nf3 Nc6 Bb5": "Ruy Lopez",
    "e4 e5 Nf3 Nc6 Bb5 a6": "Ruy Lopez, Morphy Defence",
    "e4 e5 Nf3 Nc6 Bb5 Nf6": "Ruy Lopez, Berlin Defence",
    "e4 e5 Nf3 Nc6 Bc4": "Italian Game",
    "e4 e5 Nf3 Nc6 Bc4 Bc5": "Italian Game, Giuoco Piano",
    "e4 e5 Nf3 Nc6 Bc4 Nf6": "Italian Game, Two Knights Defence",
    "e4 e5 Nf3 Nc6 d4": "Scotch Game",
    "e4 e5 Nf3 Nc6 Nc3 Nf6": "Four Knights Game",
    "e4 e5 Nf3 Nf6": "Petrov's Defence",
    "e4 e5 Nf3 d6": "Philidor Defence",
    "e4 e5 Nc3": "Vienna Game",
    "e4 e5 Bc4": "Bishop's Opening",
    "e4 e5 f4": "King's Gambit",
    "e4 e5 d4": "Centre Game",
    "e4 c5": "Sicilian Defence",
    "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6": "Sicilian Defence, Najdorf",
    "e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6": "Sicilian Defence, Dragon",
    "e4 e6": "French Defence",
    "e4 c6": "Caro-Kann Defence",
    "e4 d5": "Scandinavian Defence",
    "e4 d6": "Pirc Defence",
    "e4 g6": "Modern Defence",
    "e4 Nf6": "Alekhine's Defence",
    "e4 Nc6": "Nimzowitsch Defence",
    "d4 d5": "Closed Game",
    "d4 d5 c4": "Queen's Gambit",
    "d4 d5 c4 dxc4": "Queen's Gambit Accepted",
    "d4 d5 c4 e6": "Queen's Gambit Declined",
    "d4 d5 c4 c6": "Slav Defence",
    "d4 d5 Bf4": "London System",
    "d4 d5 Nf3 Nf6 Bf4": "London System",
    "d4 Nf6 Bf4": "London System",
    "d4 Nf6": "Indian Defence",
    "d4 Nf6 c4 g6": "King's Indian Defence",
    "d4 Nf6 c4 g6 Nc3 d5": "Grünfeld Defence",
    "d4 Nf6 c4 e6 Nc3 Bb4": "Nimzo-Indian Defence",
    "d4 Nf6 c4 e6 Nf3 b6": "Queen's Indian Defence",
    "d4 Nf6 c4 c5": "Benoni Defence",
    "d4 f5": "Dutch Defence",
    "c4 e5": "English Opening, Reversed Sicilian",
}


@dataclass
class Game:
    opponent: str = COMPUTER
    level: str = "Easy"
    human: chess.Color = chess.WHITE  # Your side when playing the computer.
    board: chess.Board = field(default_factory=chess.Board)
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    revision: int = 0
    flipped: bool = False
    hint: chess.Move | None = None
    resigned: chess.Color | None = None

    @property
    def outcome(self) -> chess.Outcome | None:
        return self.board.outcome(claim_draw=True)

    @property
    def over(self) -> bool:
        return self.resigned is not None or self.outcome is not None

    @property
    def computer_to_move(self) -> bool:
        return (
            self.opponent == COMPUTER
            and self.board.turn != self.human
            and not self.over
        )

    @property
    def result(self) -> str:
        if self.resigned is not None:
            return "0-1" if self.resigned == chess.WHITE else "1-0"
        return self.outcome.result() if self.outcome else "*"

    @property
    def can_undo(self) -> bool:
        # When you play Black, the computer's first move has to stay.
        first = self.opponent == COMPUTER and self.human == chess.BLACK
        return len(self.board.move_stack) > first and self.resigned is None

    def push(self, move: chess.Move) -> None:
        self.board.push(move)
        self.hint = None
        self.revision += 1

    def undo(self) -> None:
        """Take back your last move, and the computer's reply to it."""
        if not self.can_undo:
            return
        self.board.pop()
        if self.opponent == COMPUTER and self.board.turn != self.human:
            self.board.pop()
        self.hint = None
        self.revision += 1

    def player_name(self, color: chess.Color) -> str:
        if self.opponent == FRIEND:
            return "White" if color else "Black"
        return "You" if color == self.human else f"Computer ({self.level})"

    def pgn(self) -> str:
        record = chess.pgn.Game.from_board(self.board)
        record.headers["Event"] = "Casual game"
        record.headers["Site"] = "?"
        record.headers["Date"] = date.today().strftime("%Y.%m.%d")
        record.headers["White"] = self.player_name(chess.WHITE)
        record.headers["Black"] = self.player_name(chess.BLACK)
        record.headers["Result"] = self.result
        return str(record)


def start_game(
    opponent: str = COMPUTER, level: str = "Easy", side: str = "White"
) -> None:
    if side == "Random":
        side = random.choice(["White", "Black"])
    human = side == "White" or opponent == FRIEND
    st.session_state.game = Game(opponent, level, human, flipped=not human)


def san_moves(board: chess.Board) -> list[str]:
    """Write the game's moves in normal chess notation."""
    replay, names = board.root(), []
    for move in board.move_stack:
        names.append(replay.san(move))
        replay.push(move)
    return names


def opening_name(moves: list[str]) -> str | None:
    """Find the longest known opening that the game started with."""
    for length in range(min(len(moves), 10), 0, -1):
        if name := OPENINGS.get(" ".join(moves[:length])):
            return name
    return None


def captured(board: chess.Board, color: chess.Color) -> tuple[str, int]:
    """Return the pieces `color` has captured, and its lead in points."""
    counts = {True: dict.fromkeys(POINTS, 0), False: dict.fromkeys(POINTS, 0)}
    for piece in board.piece_map().values():
        if piece.piece_type != chess.KING:
            counts[piece.color][piece.symbol().lower()] += 1
    enemy = counts[not color]
    # Promoted pawns still count as missing pawns, but were not captured.
    promoted = sum(max(0, enemy[p] - START_COUNT[p]) for p in "nbrq")
    taken = ""
    for piece in "qrbnp":
        missing = START_COUNT[piece] - enemy[piece]
        if piece == "p":
            missing -= promoted
        taken += SYMBOLS[piece] * max(0, missing)
    worth = {c: sum(POINTS[p] * n for p, n in counts[c].items()) for c in counts}
    return taken, worth[color] - worth[not color]
