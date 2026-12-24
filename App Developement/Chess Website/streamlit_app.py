"""Chess website. Start it with:  streamlit run streamlit_app.py"""

import streamlit as st

from board_view import THEMES
from game import start_game

st.set_page_config(page_icon=":material/chess:", layout="wide")

if "game" not in st.session_state:
    start_game()
if "solved" not in st.session_state:
    st.session_state.solved = set()

page = st.navigation(
    [
        st.Page(
            "app_pages/play.py",
            title="Play",
            icon=":material/chess:",
            default=True,
            help="Play against the computer, or against a friend on this device.",
        ),
        st.Page(
            "app_pages/puzzles.py",
            title="Puzzles",
            icon=":material/extension:",
            help="Find the checkmate in one, two or three moves.",
        ),
        st.Page(
            "app_pages/review.py",
            title="Review",
            icon=":material/query_stats:",
            help="Step through a game and see where it was won or lost.",
        ),
    ],
    position="top",
)

with st.sidebar:
    st.subheader("Board settings")
    st.selectbox("Board colours", list(THEMES), key="board_theme", persist_state="session")
    st.toggle("Sounds", value=True, key="sounds", persist_state="session")

page.run()
