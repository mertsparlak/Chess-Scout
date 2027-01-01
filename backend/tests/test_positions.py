import chess
import pytest
from app.analytics.positions import motif_tags
from app.analytics.stockfish_eval import StockfishEvaluator
from app.main import _process_pgn_analysis
from test_import import pgn


def test_game_examples_and_mate():
    raw = pgn(moves="1. f3 e5 2. g4 Qh4#", result="0-1") + pgn(
        black="Carl", moves="1. f3 e5 2. g4 Qh4#", result="0-1"
    )
    e = StockfishEvaluator()
    if not e.engine:
        pytest.skip("Stockfish unavailable")
    e.close()
    r = _process_pgn_analysis(raw, "Alex")["profile"]["critical"]
    m = next(m for m in r["examples"] if m["san"] == "g4")
    assert "mate_one" in m["tags"] and m["played"] == "Qh4#"
    assert m["best"] and m["reply"] == "Qh4#" and m["games"] == 2
    assert r["motifs"]["mate_one"]["hits"] == 2
    assert r["missed_mate"]["total"] == 0


@pytest.mark.parametrize(
    "fen,line,tag",
    [
        ("6k1/5ppp/8/8/8/8/8/4R1K1 w - - 0 1", ["e1e8"], "back_rank"),
        ("7k/4n3/2n3n1/8/8/8/8/K1R3R1 w - - 0 1", ["c1c6", "e7c6", "g1g6"], "overload"),
        ("6k1/8/2b5/1B6/8/8/8/K3R3 w - - 0 1", ["e1e8", "g8g7", "b5c6"], "zwischenzug"),
    ],
)
def test_motif_lines(fen, line, tag):
    board = chess.Board(fen)
    assert board.is_valid()
    for move in line:
        board.push_uci(move)
    m = {
        "fen_after": fen,
        "uci": "d7c6",
        "patterns": {"is_capture": tag == "zwischenzug"},
        "reply": line[0],
        "line": line,
        "mate_after": 1 if board.is_checkmate() else None,
        "chance_after": 0,
    }
    assert tag in motif_tags(m)
    if len(line) > 1:
        m["line"] = line[:2]
        assert tag not in motif_tags(m)
