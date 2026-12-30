import chess
from app.analytics.style import endgame_type, endgames, engine_style, passed, tendencies
from app.services.pgn_parser import PGNParser
from test_import import pgn


def test_endgame_material():
    assert endgame_type(chess.Board()) is None
    for rank, expected in [
        ("8", "pawn"),
        ("r6R", "rook"),
        ("b6N", "minor"),
        ("q6Q", "queen"),
    ]:
        b = chess.Board(f"4k3/8/{rank}/8/4P3/8/8/4K3 w - - 0 1")
        assert endgame_type(b) == expected
        assert chess.E4 in passed(b, chess.WHITE)
        b.set_piece_at(chess.D6, chess.Piece(chess.PAWN, chess.BLACK))
        assert chess.E4 not in passed(b, chess.WHITE)


def test_castle_and_visible_pawn_ending():
    g = PGNParser.parse_pgn_text(pgn(moves="1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. O-O"))[0]
    s = tendencies([g])
    assert s["short"]["hits"] == 1 and s["long"]["hits"] == 0
    assert s["development"]["hits"] == 2
    g = PGNParser.parse_pgn_text(
        pgn(
            moves="1. e5 Kd7 2. Kd2",
            extra='[SetUp "1"]\n[FEN "4k3/8/8/8/4P3/8/8/4K3 w - - 0 1"]\n',
        )
    )[0]
    row = [
        dict(m, chance_before=80, accuracy=90, weight=1)
        for m in g["moves"]
        if m["turn"] == "white"
    ]
    assert endgames([(g, row)])["pawn"]["conversion"]["hits"] == 1


def test_queen_exchange_opportunities():
    accepted = pgn(moves="1. d4 d6 2. e4 e5 3. dxe5 dxe5 4. Qxd8+ Kxd8")
    declined = pgn(moves="1. d4 d6 2. e4 e5 3. dxe5 dxe5 4. Nf3")
    games = PGNParser.parse_pgn_text(accepted + declined)
    sample = tendencies(games)["queens"]
    assert (sample["hits"], sample["total"]) == (1, 2)
    pairs = [
        (
            g,
            [
                dict(
                    g["moves"][6],
                    loss=0,
                    chance_before=80,
                    chance_after=80,
                    played_reply=reply,
                    ply=6,
                )
            ],
        )
        for g, reply in zip(games, ["e8d8", None])
    ]
    trades = engine_style(pairs)["simplify"]
    assert (trades["hits"], trades["total"]) == (1, 2)


def test_sacrifice_requires_compensation():
    g = PGNParser.parse_pgn_text(
        pgn(moves="1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. Bxf7+ Kxf7 5. Ng5+")
    )[0]
    m = dict(
        g["moves"][6],
        loss=2,
        chance_before=51,
        chance_after=49,
        played_reply="e8f7",
        ply=6,
    )
    assert engine_style([(g, [m])])["sacrifice"]["hits"] == 1
    m.update(loss=25, chance_before=74)
    assert engine_style([(g, [m])])["sacrifice"]["hits"] == 0
    assert engine_style([(g, [m])])["simplify"]["total"] == 0
