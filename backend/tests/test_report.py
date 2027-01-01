import pytest
from app import main
from app.analytics.feature_extractor import book_exit
from app.analytics.stockfish_eval import StockfishEvaluator
from fastapi.testclient import TestClient
from test_import import pgn


def test_no_engine_no_claims(monkeypatch):
    monkeypatch.setattr(
        main, "StockfishEvaluator", lambda **kwargs: StockfishEvaluator(start=False)
    )
    c = TestClient(main.app)
    missing = c.post(
        "/api/analyze/pgn", json={"pgn_text": pgn(), "target_username": "unknown"}
    )
    assert missing.status_code == 400
    r = c.post("/api/analyze/pgn", json={"pgn_text": pgn() + pgn()}).json()
    p = r["profile"]
    assert p["summary"]["measured"] == 0 and p["summary"]["acpl"] is None
    assert p["summary"]["skipped"] == {"duplicate": 1}
    assert p["summary"]["avg_accuracy_pct"] is None
    assert p["critical"]["examples"] == [] and p["time"]["unknown"]["low_acc"]["n"] == 0
    assert (
        c.post("/api/analyze/user", json={"username": "x", "max_games": -1}).status_code
        == 422
    )


def test_out_of_book_uses_matching_decisions():
    row = [
        {"ply": i * 2, "accuracy": 100 if i < 3 else 60, "weight": 1} for i in range(6)
    ]
    assert book_exit([({"book_ply": 6}, row)])["drop"] == 40
    assert book_exit([({"book_ply": 4}, row)])["drop"] is None


def test_defense_and_time():
    e = StockfishEvaluator()
    if not e.engine:
        pytest.skip("Engine not installed")
    e.close()
    game = pgn(
        moves="1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7#", extra='[TimeControl "180+0"]\n'
    )
    result = main._process_pgn_analysis(game, "Ben")["profile"]
    assert result["critical"]["mate_defense"]["total"] >= 1
    example = next(m for m in result["critical"]["examples"] if m["san"] == "Nf6")
    assert set(example["tags"]) == {"mate_one", "mate_threat"}
    assert result["time"]["blitz"]["normal_acc"]["n"] == 1
