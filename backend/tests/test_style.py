import chess
from app.analytics.style import endgame_type, passed, tendencies, endgames
from app.services.pgn_parser import PGNParser
from test_import import pgn

def test_endgame_material():
    assert endgame_type(chess.Board()) is None
    for rank,expected in [("8","pawn"),("r6R","rook"),("b6N","minor"),("q6Q","queen")]:
        b=chess.Board(f"4k3/8/{rank}/8/4P3/8/8/4K3 w - - 0 1")
        assert endgame_type(b)==expected
        assert chess.E4 in passed(b,chess.WHITE)
        b.set_piece_at(chess.D6,chess.Piece(chess.PAWN,chess.BLACK))
        assert chess.E4 not in passed(b,chess.WHITE)

def test_castle_and_visible_pawn_ending():
    g=PGNParser.parse_pgn_text(pgn(moves="1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. O-O"))[0]
    s=tendencies([g])
    assert s["short"]["hits"]==1 and s["long"]["hits"]==0
    assert s["development"]["hits"]==2
    g=PGNParser.parse_pgn_text(pgn(moves="1. e5 Kd7 2. Kd2",extra='[SetUp "1"]\n[FEN "4k3/8/8/8/4P3/8/8/4K3 w - - 0 1"]\n'))[0]
    row=[dict(m,chance_before=80,accuracy=90,weight=1) for m in g["moves"] if m["turn"]=="white"]
    assert endgames([(g,row)])["pawn"]["conversion"]["hits"]==1
