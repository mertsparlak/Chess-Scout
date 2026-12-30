from app.main import _process_pgn_analysis
from test_import import pgn
import pytest
from app.analytics.stockfish_eval import StockfishEvaluator

def test_game_examples_and_mate():
    raw=pgn(moves='1. f3 e5 2. g4 Qh4#', result='0-1')+pgn(black="Carl",moves='1. f3 e5 2. g4 Qh4#', result='0-1')
    e=StockfishEvaluator()
    if not e.engine: pytest.skip("Stockfish unavailable")
    e.close()
    r=_process_pgn_analysis(raw,"Alex")["profile"]["critical"]
    m=next(m for m in r["examples"] if m["san"]=="g4")
    assert "mate_one" in m["tags"] and m["played"]=="Qh4#"
    assert m["best"] and m["reply"]=="Qh4#" and m["games"]==2
    assert r["motifs"]["mate_one"]["hits"]==2
    assert r["missed_mate"]["total"]==0
