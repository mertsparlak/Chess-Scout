import chess
from app.analytics.tactical_detector import TacticalDetector as T


def test_no_inherited_pin_or_fake_trade():
    b = chess.Board()
    for san in ["e4", "e5", "Nf3", "Nc6", "Bb5", "d6", "O-O", "Nf6"]:
        b.push_san(san)
    assert not T.detect_patterns(b, b.parse_san("h3"))["is_pin"]
    b = chess.Board("4k3/8/8/8/8/8/4q3/4Q1K1 w - - 0 1")
    assert not T.detect_patterns(b, b.parse_san("Qxe2+"))["is_queen_trade"]


def test_new_pin_fork_and_skewer():
    for fen, san, key in [
        ("4k3/8/2n5/8/8/8/8/4KB2 w - - 0 1", "Bb5", "is_pin"),
        ("3k4/4q3/8/8/3N4/8/8/6K1 w - - 0 1", "Nc6+", "is_fork"),
        ("8/8/8/4k2q/8/8/8/2R3K1 w - - 0 1", "Rc5+", "is_skewer"),
        ("4k3/8/8/8/8/8/4B3/4R1K1 w - - 0 1", "Bf3+", "is_discovered"),
    ]:
        b = chess.Board(fen)
        assert T.detect_patterns(b, b.parse_san(san))[key]
