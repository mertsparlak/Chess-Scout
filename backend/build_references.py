"""Run from backend with a local directory containing the eight PGN files."""

import json
import random
import re
import sys
from pathlib import Path

from app.analytics.style import tendencies
from app.services.pgn_parser import PGNParser

PLAYERS = {
    "Carlsen": ("Magnus Carlsen", ["M", "Magnus"]),
    "Kasparov": ("Garry Kasparov", ["Gary", "G", "G."]),
    "Karpov": ("Anatoly Karpov", ["Anatoly", "Ana", "An"]),
    "Fischer": ("Bobby Fischer", ["Robert James"]),
    "Petrosian": ("Tigran Petrosian", ["Tigran V"]),
    "Nakamura": ("Hikaru Nakamura", ["Hikaru", "Hi", "H"]),
    "Morphy": ("Paul Morphy", ["Paul"]),
    "Tal": ("Mikhail Tal", ["Mihail"]),
}
SOURCE = "https://github.com/Dragjon/chessdatabase/tree/389bada908a5d33d1f5917bc9ecad60555af0006/chess-games"


def sample(path, aliases):
    rows = re.split(
        r'(?=^\[Event ")', path.read_text(encoding="latin1"), flags=re.MULTILINE
    )
    random.Random(42).shuffle(rows)
    by_side = {"white": [], "black": []}
    seen = set()
    for row in rows:
        match = re.search(
            r'^\[(White|Black) "('
            + path.stem
            + r", *("
            + "|".join(map(re.escape, aliases))
            + r') *)"\]',
            row,
            re.MULTILINE,
        )
        if not match or match[3].strip() not in aliases:
            continue
        side = match[1].lower()
        if len(by_side[side]) >= 60:
            continue
        games = PGNParser.parse_pgn_text(row, match[2])
        if not games or games[0]["total_moves"] < 20:
            continue
        g = games[0]
        key = tuple(m["uci"] for m in g["moves"])
        if key in seen or g["moves"][0]["fen_before"].split()[-1] != "1":
            continue
        seen.add(key)
        by_side[side].append(g)
        if min(map(len, by_side.values())) == 60:
            break
    assert min(map(len, by_side.values())) == 60, path
    return by_side["white"] + by_side["black"]


if __name__ == "__main__":
    result = {}
    for surname, (name, aliases) in PLAYERS.items():
        games = sample(Path(sys.argv[1]) / (surname + ".pgn"), aliases)
        years = sorted(
            g["headers"]["Date"][:4]
            for g in games
            if g["headers"]["Date"][:4].isdigit()
        )
        result[surname.lower()] = {
            "name": name,
            "games": len(games),
            "years": [years[0], years[-1]],
            "metrics": tendencies(games),
        }
        print(name, len(games), years[0], years[-1], flush=True)
    Path("app/analytics/references.json").write_text(
        json.dumps({"source": SOURCE, "players": result}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf8",
    )
