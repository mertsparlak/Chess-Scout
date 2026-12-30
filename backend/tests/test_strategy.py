from app.analytics.counter_strategy import CounterStrategyGenerator
from app.main import _process_pgn_analysis
from test_import import pgn


def test_sparse_and_evidence_only():
    g = pgn(moves="1. f3 e5 2. g4 Qh4#", result="0-1")
    r = _process_pgn_analysis(g, "Alex")
    assert r["gm_similarity"] is None
    s = r["counter_strategy"]
    assert not s["dos"] and not s["donts"]
    assert "Usta" not in str(s)
    profile = r["profile"]
    edge = profile["tree"]["white"]["root"][0]
    edge["sample"].update(hits=7, total=10, pct=70)
    s = CounterStrategyGenerator.generate_strategy(profile)
    assert "7/10" in str(s["plans"]) and "f3" in str(s["plans"])
    assert s["plans"][0]["side"] == "black"


def test_holdout_is_chronological():
    from app.analytics.openings import backtest
    from app.services.pgn_parser import PGNParser

    raw = "".join(
        pgn(
            black="B" + str(i),
            moves="1. d4 d5" if i == 9 else "1. e4 e5",
            extra=f'[UTCDate "2023.01.{i + 1:02d}"]\n[UTCTime "12:00:00"]\n',
        )
        for i in reversed(range(10))
    )
    sample = backtest(PGNParser.parse_pgn_text(raw, "Alex"))
    assert (sample["hits"], sample["total"]) == (1, 2)
