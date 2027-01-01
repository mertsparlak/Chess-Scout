from app.analytics.feature_extractor import FeatureExtractor as F
from app.services.pgn_parser import PGNParser
from test_import import pgn


def move(n, error=False):
    return {
        "move_number": n,
        "accuracy": 15 if error else 100,
        "weight": 1,
        "loss": 30 if error else 0,
        "cpl": 300 if error else 0,
        "quality": "blunder" if error else "good",
        "patterns": {},
    }


def test_phase_boundaries_and_empty():
    g = PGNParser.parse_pgn_text(pgn())[0]
    result = F.extract_player_profile(
        [g], "Alex", [[move(i, True) for i in [15, 16, 30, 31]]]
    )
    t = result["blunder_timing"]
    assert [t[k + "_blunders"] for k in ("opening", "midgame", "late")] == [1, 2, 1]
    zero = F.extract_player_profile([g], "Alex", [[move(1)]])
    assert zero["behavior"]["low"]["pct"] is None
    assert zero["blunder_timing"]["peak_phase"] == "Büyük hata gözlenmedi"


def test_chronology_and_comparable_games():
    def dated(day, time, result):
        return pgn(
            result=result,
            extra=f'[UTCDate "2023.01.{day}"]\n[UTCTime "{time}:00"]\n[TimeControl "180+0"]\n',
            moves="1. e4 {[%clk 0:02:59]} e5 {[%clk 0:02:58]}",
        )

    games = PGNParser.parse_pgn_text(
        dated("20", "14:00", "1-0")
        + dated("01", "14:05", "1-0")
        + dated("01", "14:00", "0-1")
    )
    p = F.extract_player_profile(games, "Alex", [[move(1)], [move(1, True)], [move(1)]])
    assert p["behavior"]["after_loss"]["hits"] == 1
    assert p["behavior"]["after_win"]["total"] == 0


def test_confidence_requires_independent_games():
    from app.analytics.metrics import rate

    assert rate([])["confidence"] == "none"
    assert rate([True] * 100, games=1)["confidence"] == "low"
    assert rate([False] * 20, games=10)["confidence"] == "medium"
    assert rate([False] * 50, games=50)["confidence"] == "high"
    g = PGNParser.parse_pgn_text(pgn())[0]
    p = F.extract_player_profile([g], "Alex", [[move(i) for i in range(1, 51)]])
    assert p["behavior"]["baseline"]["games"] == 1
    assert p["behavior"]["baseline"]["confidence"] == "low"


def test_cascade_excludes_incomplete_and_overlapping_windows():
    g = PGNParser.parse_pgn_text(pgn())[0]
    row = [move(i, i in (1, 2, 3, 5, 9)) for i in range(1, 10)]
    p = F.extract_player_profile([g], "Alex", [row])
    assert p["behavior"]["cascade"] == {
        "hits": 1,
        "total": 2,
        "pct": 50,
        "confidence": "low",
        "games": 1,
    }
