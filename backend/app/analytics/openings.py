"""Position names from lichess-org/chess-openings (CC0), indexed by legal EPD."""

import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import chess

from .metrics import rate, won


def key(fen):
    return fen.rsplit(" ", 2)[0]


START = key(chess.STARTING_FEN)


@lru_cache
def book():
    with Path(__file__).with_name("openings.tsv").open(encoding="utf8") as f:
        return {
            k: (code, name)
            for k, code, name in (line.strip().split("\t") for line in f)
        }


def identify(game):
    game["book_ply"] = None
    if key(game["moves"][0]["fen_before"]) != START:
        return
    for i, m in reversed(list(enumerate(game["moves"][:48]))):
        match = book().get(key(m["fen_after"]))
        if match:
            game["eco"], game["opening"] = match
            game["book_ply"] = i + 1
            break


def link(game):
    for field in ("Link", "Site"):
        url = game["headers"].get(field, "")
        if url.startswith(("https://www.chess.com/game/", "https://lichess.org/")):
            return url.replace("lichess.org/game/", "lichess.org/")


def date(game):
    return game["start"].date().isoformat() if game.get("start") else None


def opening_tree(games):
    trees = {}
    for side in ("white", "black"):
        positions = defaultdict(lambda: defaultdict(list))
        for g in games:
            if g["user_color"] != side or key(g["moves"][0]["fen_before"]) != START:
                continue
            seen = set()
            for move in g["moves"][:24]:
                k = key(move["fen_before"])
                if k not in seen:
                    positions[k][move["uci"]].append((move, g))
                    seen.add(k)
        ids = {p: "root" if p == START else str(i) for i, p in enumerate(positions)}
        tree = {}
        for pos, choices in positions.items():
            total = sum(map(len, choices.values()))
            edges = []
            for uci, samples in sorted(choices.items(), key=lambda item: -len(item[1])):
                m, g = max(samples, key=lambda pair: date(pair[1]) or "")
                after = key(m["fen_after"])
                edges.append(
                    {
                        "san": m["san"],
                        "uci": uci,
                        "next": ids.get(after),
                        "fen": after,
                        "name": book().get(after, (None, None))[1],
                        "sample": rate(
                            [True] * len(samples) + [False] * (total - len(samples))
                        ),
                        "wins": sum(won(a) for _, a in samples),
                        "last": date(g),
                        "url": link(g),
                    }
                )
            tree[ids[pos]] = edges
        trees[side] = tree
    return trees


def repertoire_diversity(tree):
    # Effective number of choices on the player's turns, weighted by observations.
    entropy = total = 0
    for side, nodes in tree.items():
        todo = [("root", side == "white")]
        visited = set()
        while todo:
            node, own = todo.pop()
            if not node or node in visited:
                continue
            visited.add(node)
            edges = nodes.get(node, [])
            todo.extend((e["next"], not own) for e in edges)
            for edge in edges:
                r = edge["sample"]
                if own and r["total"] >= 3:
                    entropy -= r["hits"] * math.log2(r["hits"] / r["total"])
                    total += r["hits"]
    return round(2 ** (entropy / total), 2) if total else None


def backtest(games):
    """Predict the target's first move on the newest fifth from the older four fifths."""
    from collections import Counter

    dated = sorted(
        (
            g
            for g in games
            if g.get("start") and key(g["moves"][0]["fen_before"]) == START
        ),
        key=lambda g: g["start"],
    )
    split = len(dated) * 4 // 5
    counts = defaultdict(Counter)
    hits = []
    for i, g in enumerate(dated):
        side = g["user_color"]
        ply = int(side == "black")
        if len(g["moves"]) <= ply:
            continue
        m = g["moves"][ply]
        c = counts[(side, key(m["fen_before"]))]
        if i < split:
            c[m["uci"]] += 1
        elif c.total() >= 5:
            top = c.most_common(2)
            if len(top) == 1 or top[0][1] > top[1][1]:
                hits.append(top[0][0] == m["uci"])
    return rate(hits)
