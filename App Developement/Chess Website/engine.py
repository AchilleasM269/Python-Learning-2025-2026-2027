"""A small chess engine: it picks moves, scores positions and solves mates.

It has no Streamlit code, so it can be tested or reused on its own.
Scores are in centipawns (100 = one pawn).
"""

import math
import random
import time

import chess

MATE = 100_000
MATE_ZONE = MATE - 1_000  # Any score beyond this means a forced checkmate.

VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# How each level thinks. "noise" makes easier levels misjudge positions.
LEVELS = {
    "Beginner": {"depth": 1, "seconds": 0.5, "noise": 130},
    "Easy": {"depth": 2, "seconds": 1.0, "noise": 45},
    "Medium": {"depth": 3, "seconds": 1.2, "noise": 0},
    "Hard": {"depth": 20, "seconds": 3.0, "noise": 0},
}

# Bonus for each square, seen from White's side with the 8th rank on top.
_TABLES = {
    chess.PAWN: """
        0 0 0 0 0 0 0 0
        50 50 50 50 50 50 50 50
        10 10 20 30 30 20 10 10
        5 5 10 25 25 10 5 5
        0 0 0 20 20 0 0 0
        5 -5 -10 0 0 -10 -5 5
        5 10 10 -20 -20 10 10 5
        0 0 0 0 0 0 0 0""",
    chess.KNIGHT: """
        -50 -40 -30 -30 -30 -30 -40 -50
        -40 -20 0 0 0 0 -20 -40
        -30 0 10 15 15 10 0 -30
        -30 5 15 20 20 15 5 -30
        -30 0 15 20 20 15 0 -30
        -30 5 10 15 15 10 5 -30
        -40 -20 0 5 5 0 -20 -40
        -50 -40 -30 -30 -30 -30 -40 -50""",
    chess.BISHOP: """
        -20 -10 -10 -10 -10 -10 -10 -20
        -10 0 0 0 0 0 0 -10
        -10 0 5 10 10 5 0 -10
        -10 5 5 10 10 5 5 -10
        -10 0 10 10 10 10 0 -10
        -10 10 10 10 10 10 10 -10
        -10 5 0 0 0 0 5 -10
        -20 -10 -10 -10 -10 -10 -10 -20""",
    chess.ROOK: """
        0 0 0 0 0 0 0 0
        5 10 10 10 10 10 10 5
        -5 0 0 0 0 0 0 -5
        -5 0 0 0 0 0 0 -5
        -5 0 0 0 0 0 0 -5
        -5 0 0 0 0 0 0 -5
        -5 0 0 0 0 0 0 -5
        0 0 0 5 5 0 0 0""",
    chess.QUEEN: """
        -20 -10 -10 -5 -5 -10 -10 -20
        -10 0 0 0 0 0 0 -10
        -10 0 5 5 5 5 0 -10
        -5 0 5 5 5 5 0 -5
        0 0 5 5 5 5 0 -5
        -10 5 5 5 5 5 0 -10
        -10 0 5 0 0 0 0 -10
        -20 -10 -10 -5 -5 -10 -10 -20""",
    chess.KING: """
        -30 -40 -40 -50 -50 -40 -40 -30
        -30 -40 -40 -50 -50 -40 -40 -30
        -30 -40 -40 -50 -50 -40 -40 -30
        -30 -40 -40 -50 -50 -40 -40 -30
        -20 -30 -30 -40 -40 -30 -30 -20
        -10 -20 -20 -20 -20 -20 -20 -10
        20 20 0 0 0 0 20 20
        20 30 10 0 0 10 30 20""",
}
_KING_ENDGAME = """
        -50 -40 -30 -20 -20 -30 -40 -50
        -30 -20 -10 0 0 -10 -20 -30
        -30 -10 20 30 30 20 -10 -30
        -30 -10 30 40 40 30 -10 -30
        -30 -10 30 40 40 30 -10 -30
        -30 -10 20 30 30 20 -10 -30
        -30 -30 0 0 0 0 -30 -30
        -50 -30 -30 -30 -30 -30 -30 -50"""


def _build(text: str, base: int) -> tuple[list[int], list[int]]:
    """Return (white, black) lists: piece value plus square bonus."""
    top_down = [int(n) + base for n in text.split()]
    white = [top_down[chess.square_mirror(sq)] for sq in chess.SQUARES]
    return white, top_down


_SCORES = {piece: _build(text, VALUES[piece]) for piece, text in _TABLES.items()}
_KING_END = _build(_KING_ENDGAME, 0)
_CENTRE_DISTANCE = [
    max(3 - chess.square_file(s), chess.square_file(s) - 4)
    + max(3 - chess.square_rank(s), chess.square_rank(s) - 4)
    for s in chess.SQUARES
]


class _OutOfTime(Exception):
    pass


def evaluate(board: chess.Board) -> int:
    """Score a position without looking ahead, for the side to move."""
    white, black = board.occupied_co[chess.WHITE], board.occupied_co[chess.BLACK]
    totals = [0, 0]  # White, Black
    for piece, squares in (
        (chess.PAWN, board.pawns),
        (chess.KNIGHT, board.knights),
        (chess.BISHOP, board.bishops),
        (chess.ROOK, board.rooks),
        (chess.QUEEN, board.queens),
    ):
        for side, own in enumerate((white, black)):
            table = _SCORES[piece][side]
            mask = squares & own
            if piece == chess.BISHOP and mask & (mask - 1):
                totals[side] += 30  # Having both bishops is worth a little extra.
            while mask:
                low = mask & -mask
                totals[side] += table[low.bit_length() - 1]
                mask ^= low

    heavy = (board.queens | board.rooks | board.knights | board.bishops).bit_count()
    endgame = heavy <= 6
    kings = _KING_END if endgame else _SCORES[chess.KING]
    white_king, black_king = board.king(chess.WHITE), board.king(chess.BLACK)
    score = totals[0] - totals[1] + kings[0][white_king] - kings[1][black_king]

    if endgame and abs(score) > 300:
        # The winner should chase the losing king to the edge and move closer.
        loser = black_king if score > 0 else white_king
        gap = chess.square_manhattan_distance(white_king, black_king)
        push = 10 * _CENTRE_DISTANCE[loser] + 4 * (14 - gap)
        score += push if score > 0 else -push

    return score if board.turn else -score


class _Search:
    def __init__(self, board: chess.Board, seconds: float):
        self.board = board.copy()
        self.deadline = time.perf_counter() + seconds
        self.nodes = 0
        self.table: dict = {}
        self.killers: dict[int, chess.Move] = {}

    def _tick(self):
        self.nodes += 1
        if self.nodes % 128 == 0 and time.perf_counter() > self.deadline:
            raise _OutOfTime

    def _order(self, moves, first=None, killer=None):
        board = self.board

        def rank(move):
            if move == first:
                return 1_000_000
            points = 0
            victim = board.piece_type_at(move.to_square)
            if victim:
                attacker = board.piece_type_at(move.from_square)
                points = 10_000 + 10 * VALUES[victim] - VALUES[attacker]
            if move.promotion:
                points += 9_000 + VALUES[move.promotion]
            if move == killer:
                points += 5_000
            return points

        return sorted(moves, key=rank, reverse=True)

    def quiet(self, alpha: int, beta: int, ply: int) -> int:
        """Keep trading pieces until the position is calm, then score it."""
        self._tick()
        board = self.board
        if board.is_check():
            moves = list(board.legal_moves)
            if not moves:
                return ply - MATE
            best = -MATE
        else:
            best = evaluate(board)
            if best >= beta:
                return best
            alpha = max(alpha, best)
            moves = list(board.generate_legal_captures())
        for move in self._order(moves):
            board.push(move)
            score = -self.quiet(-beta, -alpha, ply + 1)
            board.pop()
            if score > best:
                best = score
                alpha = max(alpha, score)
                if alpha >= beta:
                    break
        return best

    def search(self, depth: int, alpha: int, beta: int, ply: int) -> int:
        self._tick()
        board = self.board
        if board.halfmove_clock >= 4 and board.is_repetition(2):
            return 0
        if board.halfmove_clock >= 100 and any(board.legal_moves):
            return 0
        if board.is_insufficient_material():
            return 0
        in_check = board.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.quiet(alpha, beta, ply)

        key = board._transposition_key()
        saved = self.table.get(key)
        first = None
        if saved:
            old_depth, score, kind, first = saved
            # Mate scores depend on the distance from the root: never reuse them.
            if old_depth >= depth and abs(score) < MATE_ZONE:
                if (
                    kind == "exact"
                    or (kind == "low" and score >= beta)
                    or (kind == "high" and score <= alpha)
                ):
                    return score

        # If passing the turn is still good enough, a real move will be too.
        pieces = board.occupied_co[board.turn] & ~(board.pawns | board.kings)
        if depth >= 3 and not in_check and pieces and abs(beta) < MATE_ZONE:
            board.push(chess.Move.null())
            score = -self.search(depth - 3, -beta, -beta + 1, ply + 1)
            board.pop()
            if score >= beta:
                return beta

        moves = list(board.legal_moves)
        if not moves:
            return ply - MATE if in_check else 0
        start, best, best_move = alpha, -MATE, None
        ordered = self._order(moves, first, self.killers.get(ply))
        for index, move in enumerate(ordered):
            capture = board.is_capture(move)
            board.push(move)
            if index == 0:
                score = -self.search(depth - 1, -beta, -alpha, ply + 1)
            else:
                # Look at later, quieter moves less deeply at first.
                late = index > 3 and depth >= 3 and not capture and not in_check
                score = -self.search(depth - 1 - late, -alpha - 1, -alpha, ply + 1)
                if score > alpha and (late or score < beta):
                    score = -self.search(depth - 1, -beta, -alpha, ply + 1)
            board.pop()
            if score > best:
                best, best_move = score, move
                alpha = max(alpha, score)
                if alpha >= beta:
                    if not capture:
                        self.killers[ply] = move
                    break
        kind = "low" if best >= beta else "high" if best <= start else "exact"
        self.table[key] = (depth, best, kind, best_move)
        return best

    def root(self, max_depth: int) -> tuple[chess.Move, int]:
        """Search deeper and deeper until time runs out."""
        board = self.board
        moves = self._order(board.legal_moves)
        best_move, best_score = moves[0], evaluate(board)
        for depth in range(1, max_depth + 1):
            alpha, current = -MATE, None
            try:
                for move in moves:
                    board.push(move)
                    if current is None:
                        score = -self.search(depth - 1, -MATE, -alpha, 1)
                    else:
                        score = -self.search(depth - 1, -alpha - 1, -alpha, 1)
                        if score > alpha:
                            score = -self.search(depth - 1, -MATE, -alpha, 1)
                    board.pop()
                    if current is None:
                        alpha, current = score, move
                    elif score > alpha:
                        # Better than the old favourite, so it is safe to
                        # switch even if time runs out before we finish.
                        alpha, current = score, move
                        best_move = move
            except _OutOfTime:
                # Keep the last full search's score: a half-finished one may
                # only have seen a bad move and not the good answer to it.
                break
            best_move, best_score = current, alpha
            moves.remove(current)
            moves.insert(0, current)
            if abs(best_score) > MATE_ZONE:
                break
        return best_move, best_score

    def score_all(self, depth: int) -> list[tuple[int, chess.Move]]:
        """Score every legal move exactly (used by the easy levels)."""
        board, results = self.board, []
        for move in self._order(board.legal_moves):
            board.push(move)
            results.append((-self.search(depth - 1, -MATE, MATE, 1), move))
            board.pop()
        return results


def choose_move(board: chess.Board, level: str) -> chess.Move:
    """Pick the computer's move for a difficulty level."""
    config = LEVELS[level]
    if config["noise"]:
        scored = _Search(board, 60).score_all(config["depth"])
        return max(scored, key=lambda s: s[0] + random.gauss(0, config["noise"]))[1]
    # Vary the first few moves so that every game is different.
    if board.ply() < 6:
        scored = _Search(board, 60).score_all(2)
        top = max(score for score, _ in scored)
        return random.choice([m for score, m in scored if score >= top - 20])
    return _Search(board, config["seconds"]).root(config["depth"])[0]


def analyse(board: chess.Board, seconds: float = 0.3) -> tuple[int, chess.Move | None]:
    """Return (score from White's side, best move) for any position."""
    if board.is_checkmate():
        return (-MATE if board.turn else MATE), None
    if board.is_game_over():
        return 0, None
    move, score = _Search(board, seconds).root(20)
    return (score if board.turn else -score), move


def win_chance(score: int) -> float:
    """Turn a White-side score into White's winning chance, from 0 to 100."""
    if abs(score) > MATE_ZONE:
        return 100.0 if score > 0 else 0.0
    return 100 / (1 + math.exp(-0.0037 * score))


def score_text(score: int) -> str:
    """Format a White-side score: '+1.3', '-0.5' or 'M3'."""
    if abs(score) > MATE_ZONE:
        moves = (MATE - abs(score) + 1) // 2
        if not moves:
            return "1-0" if score > 0 else "0-1"
        return f"{'' if score > 0 else '-'}M{moves}"
    return f"{score / 100:+.1f}"


def mating_moves(board: chess.Board, moves: int) -> list[chess.Move]:
    """List every move that forces checkmate within `moves` moves."""
    return [m for m in list(board.legal_moves) if _forces_mate(board, m, moves)]


def _forces_mate(board: chess.Board, move: chess.Move, moves: int) -> bool:
    if moves == 1 and not board.gives_check(move):
        return False
    board.push(move)
    try:
        if board.is_checkmate():
            return True
        if moves == 1:
            return False
        replies = list(board.legal_moves)
        if not replies:
            return False  # Stalemate.
        return all(_can_mate_after(board, reply, moves - 1) for reply in replies)
    finally:
        board.pop()


def _can_mate_after(board: chess.Board, reply: chess.Move, moves: int) -> bool:
    board.push(reply)
    try:
        candidates = list(board.legal_moves)
        if moves > 1:
            candidates.sort(key=board.gives_check, reverse=True)
        return any(_forces_mate(board, m, moves) for m in candidates)
    finally:
        board.pop()


def longest_defence(board: chess.Board, moves: int) -> chess.Move:
    """Pick the losing side's reply that holds out for as long as possible."""
    replies = list(board.legal_moves)
    for reply in replies:
        if moves == 1 or not _can_mate_after(board, reply, moves - 1):
            return reply
    return replies[0]
