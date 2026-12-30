from app.services.pgn_parser import PGNParser


def pgn(white="Alex", black="Ben", result="1-0", moves="1. e4 e5", extra=""):
    return f'[White "{white}"]\n[Black "{black}"]\n[Result "{result}"]\n{extra}\n{moves} {result}\n\n'


def test_exact_target_and_skip_reasons():
    raw = (
        pgn("Alex2020", "Alex")
        + pgn("Alex2020")
        + pgn(result="*")
        + pgn(moves="")
        + pgn(extra='[Variant "Crazyhouse"]\n')
        + pgn(moves="1. e4 e5 2. Bh6")
    )
    games, skipped = PGNParser.read(raw, " alex ")
    assert [g["user_color"] for g in games] == ["black"]
    assert skipped == {
        "other_player": 1,
        "unfinished": 1,
        "empty": 1,
        "variant": 1,
        "invalid": 1,
    }


def test_target_inferred_once_and_fen_number():
    games = PGNParser.parse_pgn_text(pgn() + pgn("Ben", "Alex") + pgn("X", "Y"))
    assert [g["user_color"] for g in games] == ["white", "black"]
    setup = '[SetUp "1"]\n[FEN "4k3/8/8/8/8/8/3P4/4K3 b - - 0 31"]\n'
    g = PGNParser.parse_pgn_text(pgn(moves="31... Kd7", extra=setup), "Ben")[0]
    assert g["moves"][0]["move_number"] == 31


def test_clock_increment_missing_and_mate():
    moves = (
        "1. e4 {[%clk 0:02:58]} e5 {[%clk 0:02:51] [%eval #-2]} "
        "2. Nf3 {[%clk 0:02:55]} Nc6 3. Bb5 a6 {[%clk 0:02:50]}"
    )
    g = PGNParser.parse_pgn_text(pgn(moves=moves, extra='[TimeControl "180+2"]\n'))[0]
    m = g["moves"]
    assert (m[2]["clock_before"], m[2]["time_spent_sec"]) == (178, 5)
    assert m[5]["time_spent_sec"] is None
    assert m[1]["mate"] == -2
    assert g["eco"] is None


def test_repeated_export():
    games, skip = PGNParser.read(pgn() * 5)
    assert len(games) == 1 and skip == {"duplicate": 4}
