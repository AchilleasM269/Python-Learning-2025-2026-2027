import io

import chess
import chess.pgn
import streamlit as st

import engine
from board_view import chess_board

MAX_MOVES = 300  # Half-moves, so one review can't run for ages.
SAMPLE = """[White "Paul Morphy"]
[Black "Duke Karl / Count Isouard"]
[Result "1-0"]

1. e4 e5 2. Nf3 d6 3. d4 Bg4 4. dxe5 Bxf3 5. Qxf3 dxe5 6. Bc4 Nf6 7. Qb3 Qe7
8. Nc3 c6 9. Bg5 b5 10. Nxb5 cxb5 11. Bxb5+ Nbd7 12. O-O-O Rd8 13. Rxd7 Rxd7
14. Rd1 Qe6 15. Bxd7+ Nxd7 16. Qb8+ Nxb8 17. Rd8# 1-0"""

state = st.session_state


def read_game(text: str) -> chess.pgn.Game | None:
    """Read a PGN game. Returns None if it is empty or has mistakes."""
    record = chess.pgn.read_game(io.StringIO(text.strip()))
    if record is None or record.errors or not list(record.mainline_moves()):
        return None
    return record


@st.cache_data(show_spinner=False, max_entries=50)
def study(pgn: str) -> list[dict]:
    """Score every position of the game."""
    record = read_game(pgn)
    board = record.board()
    moves = list(record.mainline_moves())
    progress = st.progress(0.0, text="Studying the game…")
    results = []
    for ply in range(len(moves) + 1):
        score, best = engine.analyse(board, seconds=0.25)
        results.append(
            {
                "score": score,
                "best": best.uci() if best else None,
                "best_san": board.san(best) if best else None,
            }
        )
        progress.progress((ply + 1) / (len(moves) + 1), text="Studying the game…")
        if ply < len(moves):
            board.push(moves[ply])
    progress.empty()
    return results


def judge(before: dict, after: dict, played: chess.Move, white: bool) -> str | None:
    """Name a move by how much winning chance it threw away."""
    if before["best"] == played.uci():
        return None
    change = engine.win_chance(before["score"]) - engine.win_chance(after["score"])
    lost = change if white else -change
    if lost >= 25:
        return "Blunder"
    if lost >= 14:
        return "Mistake"
    if lost >= 8:
        return "Inaccuracy"
    return None


def load_text(text: str):
    record = read_game(text)
    if record is None:
        state.review_error = "That isn't a complete PGN game. Check the text and try again."
    elif len(list(record.mainline_moves())) > MAX_MOVES:
        state.review_error = f"That game is too long. The limit is {MAX_MOVES // 2} moves."
    else:
        state.review_pgn = str(record)
        state.review_ply = 0


def load_from_box():
    load_text(state.review_text)


def load_from_file():
    if state.review_file:
        load_text(state.review_file.getvalue().decode("utf-8", errors="replace"))


def close_game():
    del state.review_pgn


def step(amount: int, last: int):
    state.review_ply = min(max(state.review_ply + amount, 0), last)


if error := state.pop("review_error", None):
    st.error(error, icon=":material/error:")

if "review_pgn" not in state:
    st.header("Review a game")
    st.write("See who was winning after each move, and which moves changed the game.")
    with st.container(border=True, width=720):
        st.file_uploader(
            "Open a saved game (PGN)",
            type=["pgn", "txt"],
            key="review_file",
            on_change=load_from_file,
        )
        st.text_area(
            "Or paste one here",
            key="review_text",
            height=140,
            placeholder="1. e4 e5 2. Nf3 Nc6 …",
        )
        with st.container(horizontal=True):
            st.button("Review game", type="primary", on_click=load_from_box)
            st.button(
                "Try a famous game",
                icon=":material/auto_stories:",
                on_click=load_text,
                args=(SAMPLE,),
            )
    st.stop()

record = read_game(state.review_pgn)
moves = list(record.mainline_moves())
last = len(moves)
white, black = record.headers.get("White", "?"), record.headers.get("Black", "?")

heading, close = st.columns([5, 1], vertical_alignment="center")
heading.subheader(f"{white} vs {black} · {record.headers.get('Result', '*')}")
close.button(
    "Close game", icon=":material/close:", on_click=close_game, width="stretch"
)

results = study(state.review_pgn)

# Replay the game to name each move and find the turning points.
replay = record.board()
start_white = replay.turn
labels, verdicts = ["Start"], [None]
for i, move in enumerate(moves):
    dots = "." if replay.turn else "…"
    labels.append(f"{replay.fullmove_number}{dots} {replay.san(move)}")
    verdicts.append(judge(results[i], results[i + 1], move, replay.turn))
    replay.push(move)

state.setdefault("review_ply", 0)
state.review_ply = min(state.review_ply, last)

board_column, panel = st.columns([5, 3], gap="large")

with panel:
    with st.container(horizontal=True, wrap=False):
        for icon, amount in (
            ("first_page", -last),
            ("chevron_left", -1),
            ("chevron_right", 1),
            ("last_page", last),
        ):
            st.button(
                "",
                icon=f":material/{icon}:",
                key=f"review_{icon}",
                on_click=step,
                args=(amount, last),
                shortcut={"chevron_left": "Left", "chevron_right": "Right"}.get(icon),
                width="stretch",
            )
    ply = st.select_slider(
        "Move",
        range(last + 1),
        key="review_ply",
        persist_state="session",
        format_func=lambda p: labels[p],
    )

    if ply:
        verdict, before = verdicts[ply], results[ply - 1]
        if verdict:
            st.warning(
                f"**{labels[ply]}: {verdict.lower()}.** "
                f"{before['best_san']} was better (see the arrow).",
                icon=":material/error:",
            )
        elif before["best"] == moves[ply - 1].uci():
            st.success(f"**{labels[ply]}** is the best move.", icon=":material/star:")
        else:
            st.info(f"**{labels[ply]}** is a good move.", icon=":material/check:")

    chances = [round(engine.win_chance(r["score"]), 1) for r in results]
    st.markdown("**White's winning chance**")
    st.echarts_chart(
        {
            "grid": {"left": 44, "right": 32, "top": 12, "bottom": 28},
            "tooltip": {"trigger": "axis"},
            "xAxis": {
                "type": "category",
                "data": labels,
                "boundaryGap": False,
                "axisLabel": {"hideOverlap": True},
            },
            "yAxis": {
                "min": 0,
                "max": 100,
                "interval": 50,
                "axisLabel": {"formatter": "{value}%"},
            },
            "series": [
                {
                    "name": "White's winning chance (%)",
                    "type": "line",
                    "data": chances,
                    "showSymbol": False,
                    "lineStyle": {"width": 2},
                    "areaStyle": {"opacity": 0.15},
                    "markLine": {
                        "symbol": "none",
                        "silent": True,
                        "animation": False,
                        "label": {"show": False},
                        "data": [{"xAxis": ply}],
                    },
                }
            ],
        },
        height=190,
        alt=f"White's winning chance goes from {chances[0]:.0f}% to {chances[-1]:.0f}%",
    )

    summary = {
        name: [0, 0] for name in ("Inaccuracy", "Mistake", "Blunder")
    }
    for i, verdict in enumerate(verdicts[1:]):
        if verdict:
            summary[verdict][(i % 2 == 0) != start_white] += 1
    names = {"Inaccuracy": "Inaccuracies", "Mistake": "Mistakes", "Blunder": "Blunders"}
    st.table(
        {
            "": list(names.values()),
            "White": [summary[n][0] for n in names],
            "Black": [summary[n][1] for n in names],
        },
        hide_index=True,
        alt="Inaccuracies, mistakes and blunders made by each side",
    )
    with st.expander("All moves"):
        st.dataframe(
            {
                "Move": labels[1:],
                "White's chance (%)": chances[1:],
                "Verdict": [v or "" for v in verdicts[1:]],
            },
            hide_index=True,
            alt="Every move with White's winning chance after it",
        )

position = record.board()
for move in moves[:ply]:
    position.push(move)

better = results[ply - 1]["best"] if ply and verdicts[ply] else None
with board_column:
    chess_board(
        position,
        key="review_board",
        game_id="review",
        revision=ply,
        arrow=chess.Move.from_uci(better) if better else None,
        white_chance=chances[ply],
        score=engine.score_text(results[ply]["score"]),
    )
