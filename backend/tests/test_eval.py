import chess
import pytest
from app.analytics.stockfish_eval import StockfishEvaluator, assess, game_accuracy
from app.services.pgn_parser import PGNParser
from test_import import pgn


def point(cp, mate=None):
    return {"score_cp": cp, "mate": mate, "source": "stockfish", "best_move_uci": None}


def test_loss_direction_mate_and_win_probability():
    assert assess(point(20), point(-100), True)["cpl"] == 120
    assert assess(point(20), point(-100), False)["cpl"] == 0
    assert assess(point(-50), point(150), False)["cpl"] == 200
    assert assess(point(0), point(None, -1), True)["cpl"] is None
    assert assess(point(0), point(None, -1), True)["quality"] == "blunder"
    assert (
        assess(point(0), point(-200), True)["accuracy"]
        < assess(point(800), point(600), True)["accuracy"]
    )
    assert assess(point(0), point(0), True)["accuracy"] == 100
    assert game_accuracy(
        [{"accuracy": 100, "weight": 1}, {"accuracy": 50, "weight": 3}]
    ) == pytest.approx((62.5 + 200 / 3) / 2)


def test_terminal_without_engine_and_partial():
    e = StockfishEvaluator(start=False)
    board = chess.Board()
    for san in ["f3", "e5", "g4", "Qh4#"]:
        board.push_san(san)
    assert e.evaluate_position(board)["mate"] == -1
    game = PGNParser.parse_pgn_text(pgn(moves="1. e4 e5 2. Nf3"))[0]
    assert all(m["accuracy"] is None for m in e.analyze(game))
    game = PGNParser.parse_pgn_text(
        pgn(moves="1. e4 {[%eval 0.4]} e5 {[%eval 1.1]}"), "Ben"
    )[0]
    assert e.analyze(game)[0]["cpl"] == 70


def test_full_games_and_before(monkeypatch):
    e = StockfishEvaluator(start=False)
    ev = iter(
        [point(28)] + [point(-250 if i in (39, 61) else 10) for i in range(1, 81)]
    )
    monkeypatch.setattr(e, "evaluate_position", lambda board, **kw: next(ev))
    import random

    rng = random.Random(12)
    board = chess.Board()
    moves = []
    for _ in range(80):
        m = rng.choice(list(board.legal_moves))
        moves.append(board.san(m))
        board.push(m)
    game = PGNParser.parse_pgn_text(pgn(moves=" ".join(moves)))[0]
    data = e.analyze(game)
    assert len(data) == 40
    assert data[0]["eval_before_cp"] == 28
    assert data[19]["eval_before_cp"] == 10 and data[19]["eval_after_cp"] == -250
    assert [m["move_number"] for m in data if m["quality"] == "blunder"] == [20, 31]
