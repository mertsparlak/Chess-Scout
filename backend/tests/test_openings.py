from app.analytics.openings import identify, opening_tree
from app.services.pgn_parser import PGNParser
from test_import import pgn


def test_transpositions_separate_colors_and_book():
    games = PGNParser.parse_pgn_text(
        pgn(moves="1. d4 d5 2. Nf3 Nf6 3. c4")
        + pgn(moves="1. Nf3 d5 2. d4 Nf6 3. e3")
        + pgn("Ben", "Alex")
    )
    tree = opening_tree(games)
    w = tree["white"]
    assert len(w["root"]) == 2 and len(tree["black"]["root"]) == 1
    ids = []
    for edge in w["root"]:
        for _ in range(3):
            edge = w[edge["next"]][0]
        ids.append(edge["next"])
    assert ids[0] == ids[1]
    assert sorted(x["san"] for x in w[ids[0]]) == ["c4", "e3"]
    assert all(x["sample"]["pct"] == 50 for x in w[ids[0]])
    g = PGNParser.parse_pgn_text(pgn(moves="1. e4 c5 2. Nf3 d6"))[0]
    identify(g)
    assert "Sicilian" in g["opening"]
