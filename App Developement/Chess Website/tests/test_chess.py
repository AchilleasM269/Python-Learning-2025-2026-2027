"""Run from the app folder with:  python -m unittest discover tests"""

import json
import sys
import unittest
from pathlib import Path

import chess
from streamlit.testing.v1 import AppTest

APP = Path(__file__).parent.parent
sys.path.insert(0, str(APP))

import engine
from game import COMPUTER, FRIEND, OPENINGS, Game, captured, opening_name, san_moves


class EngineTests(unittest.TestCase):
    def test_scores_are_symmetric(self):
        board = chess.Board("r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 0 1")
        self.assertEqual(engine.evaluate(chess.Board()), 0)
        self.assertEqual(engine.evaluate(board), engine.evaluate(board.mirror()))

    def test_finds_mate_and_formats_it(self):
        board = chess.Board("6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1")
        score, move = engine.analyse(board)
        self.assertEqual(move.uci(), "a1a8")
        self.assertEqual(engine.score_text(score), "M1")

    def test_every_level_plays_legal_moves(self):
        board = chess.Board("r1bq1rk1/pp2bppp/2n1pn2/2pp4/3P1B2/2PBPN2/PP1N1PPP/R2QK2R w KQ - 0 8")
        for level in engine.LEVELS:
            before = board.fen()
            self.assertIn(engine.choose_move(board, level), board.legal_moves)
            self.assertEqual(board.fen(), before)

    def test_running_out_of_time_keeps_a_sensible_score(self):
        board = chess.Board()
        for san in "e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3".split():
            board.push_san(san)
        for seconds in (0.05, 0.1, 0.2, 0.3, 0.5, 0.8):
            self.assertLess(abs(engine.analyse(board, seconds)[0]), 400)

    def test_finished_positions(self):
        mated = chess.Board("rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3")
        self.assertEqual(engine.score_text(engine.analyse(mated)[0]), "0-1")
        stalemate = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        self.assertEqual(engine.analyse(stalemate), (0, None))


class GameTests(unittest.TestCase):
    def test_openings_are_legal(self):
        for line in OPENINGS:
            board = chess.Board()
            for san in line.split():
                board.push_san(san)
            self.assertEqual(opening_name(san_moves(board)), OPENINGS[line])

    def test_undo(self):
        game = Game(FRIEND)
        game.push(chess.Move.from_uci("e2e4"))
        game.undo()
        self.assertFalse(game.board.move_stack)
        game = Game(COMPUTER)
        for uci in ("e2e4", "e7e5"):
            game.push(chess.Move.from_uci(uci))
        game.undo()
        self.assertFalse(game.board.move_stack)
        game = Game(COMPUTER, human=chess.BLACK)
        game.push(chess.Move.from_uci("e2e4"))
        self.assertFalse(game.can_undo)

    def test_captured_ignores_promotions(self):
        board = chess.Board()
        self.assertEqual(captured(board, chess.WHITE), ("", 0))
        for san in "e4 d5 exd5".split():
            board.push_san(san)
        self.assertEqual(captured(board, chess.WHITE), ("♟", 1))
        promoted = chess.Board("rnbqkbnr/ppppppp1/8/8/8/8/PPPPPPP1/RNBQKBNQ w Qkq - 0 1")
        self.assertEqual(captured(promoted, chess.BLACK)[0], "♜")


class PuzzleTests(unittest.TestCase):
    def test_short_puzzles_have_one_answer(self):
        puzzles = json.loads((APP / "puzzles.json").read_text(encoding="utf-8"))
        for kind in ("1", "2"):
            for puzzle in puzzles[kind]:
                found = engine.mating_moves(chess.Board(puzzle["fen"]), int(kind))
                self.assertEqual([m.uci() for m in found], [puzzle["move"]])

    def test_all_puzzles_can_be_finished(self):
        puzzles = json.loads((APP / "puzzles.json").read_text(encoding="utf-8"))
        for kind, group in puzzles.items():
            for puzzle in group:
                board, left = chess.Board(puzzle["fen"]), int(kind)
                board.push_uci(puzzle["move"])
                while not board.is_checkmate():
                    left -= 1
                    self.assertGreater(left, 0)
                    board.push(engine.longest_defence(board, left))
                    board.push(engine.mating_moves(board, left)[0])


class PageTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP / "streamlit_app.py"), default_timeout=60).run()
        self.assertFalse(self.app.exception)

    def click(self, label):
        next(b for b in self.app.button if b.label == label).click().run()
        self.assertFalse(self.app.exception)

    def test_computer_replies(self):
        self.app.session_state.game.push(chess.Move.from_uci("e2e4"))
        self.app.run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.session_state.game.board.ply(), 2)
        self.click("Hint")
        self.assertIsNotNone(self.app.session_state.game.hint)
        self.click("Undo")
        self.assertEqual(self.app.session_state.game.board.ply(), 0)

    def test_resign_shows_result(self):
        self.app.session_state.game.push(chess.Move.from_uci("e2e4"))
        self.app.run()
        self.click("Resign")
        self.assertIn("You lost", self.app.error[0].value)

    def test_puzzles(self):
        self.app.switch_page("app_pages/puzzles.py").run()
        self.assertFalse(self.app.exception)
        self.click("Hint")
        self.click("Next puzzle")
        self.assertEqual(self.app.session_state.puzzle["number"], 1)

    def test_review(self):
        self.app.switch_page("app_pages/review.py").run()
        self.app.text_area[0].set_value("not chess")
        self.click("Review game")
        self.assertTrue(self.app.error)
        self.app.text_area[0].set_value("1. f3 e5 2. g4 Qh4# 0-1")
        self.click("Review game")
        self.assertEqual(self.app.session_state.review_ply, 0)
        self.app.select_slider[0].set_value(3).run()
        self.assertFalse(self.app.exception)
        self.assertIn("blunder", self.app.warning[0].value)
        self.click("Close game")
        self.assertEqual(len(self.app.text_area), 1)


if __name__ == "__main__":
    unittest.main()
