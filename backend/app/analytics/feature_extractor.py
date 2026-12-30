import itertools
from collections import Counter, defaultdict
from datetime import timedelta

from .metrics import avg, blunder, confidence, events, pressure, rate, won
from .stockfish_eval import game_accuracy


def timing(records):
    labels = ["Açılış · 1–15", "Orta oyun · 16–30", "Geç aşama · 31+"]
    groups = defaultdict(list)
    for m in records:
        n = m["move_number"]
        groups[0 if n <= 15 else 1 if n <= 30 else 2].append(
            (m["game_index"], blunder(m))
        )
    stats = [events(groups[i]) for i in range(3)]
    total = sum(s["hits"] for s in stats)
    peak = max(s["hits"] for s in stats)
    leaders = [labels[i] for i, s in enumerate(stats) if s["hits"] == peak]
    title = "Büyük hata gözlenmedi" if not total else " / ".join(leaders)
    if not any(s["total"] for s in stats):
        title = "Değerlendirme yok"
    data = {
        "peak_phase": title,
        "peak_description": "Aralıklar hamle numarasına göre ayrılır. Oranlar her aralıktaki değerlendirilen hamleler üzerinden hesaplanır.",
    }
    for key, s in zip(["opening", "midgame", "late"], stats):
        data[key + "_blunders"] = s["hits"]
        data[key + "_moves"] = s["total"]
        data[key + "_sample"] = s
        data[key + "_pct"] = s["pct"]
    return data


def behavior(pairs):
    groups = defaultdict(list)
    ordered = sorted(
        ((g, row) for g, row in pairs if g.get("start")), key=lambda p: p[0]["start"]
    )
    for (prev, _), (g, row) in itertools.pairwise(ordered):
        end = prev["end"]
        if (
            not end
            or not (prev["start"] <= end <= g["start"] <= end + timedelta(minutes=30))
            or g["time_control"] != prev["time_control"]
            or g.get("base") is None
        ):
            continue
        key = (
            "after_win"
            if won(prev)
            else "after_draw"
            if prev["result"] == "1/2-1/2"
            else "after_loss"
        )
        groups[key].extend((id(g), blunder(m)) for m in row)
    for g, row in pairs:
        next_window = 0
        for i, m in enumerate(row):
            groups["baseline"].append((id(g), blunder(m)))
            if m["patterns"].get("is_capture"):
                groups["captures"].append((id(g), blunder(m)))
            low = pressure(g, m)
            if low is not None:
                groups["low" if low else "normal"].append((id(g), blunder(m)))
            if i >= next_window and m["quality"] in ("mistake", "blunder"):
                window = row[i + 1 : i + 4]
                if len(window) == 3 and all(v.get("quality") for v in window):
                    groups["cascade"].append((id(g), any(blunder(v) for v in window)))
                    next_window = i + 4
    return {
        k: events(groups[k])
        for k in (
            "captures",
            "cascade",
            "after_win",
            "after_loss",
            "baseline",
            "low",
            "normal",
        )
    }


def book_exit(pairs):
    samples = []
    for g, row in pairs:
        last = g.get("book_ply")
        if last is None:
            continue
        before = [m for m in row if m["ply"] < last][-5:]
        after = [m for m in row if m["ply"] >= last][:5]
        if min(len(before), len(after)) < 3:
            continue
        a, b = game_accuracy(before), game_accuracy(after)
        if a is not None and b is not None:
            samples.append((a, b))
    return {
        "games": len(samples),
        "before": avg(a for a, b in samples),
        "after": avg(b for a, b in samples),
        "drop": avg(a - b for a, b in samples),
        "confidence": confidence(len(samples), len(samples)),
    }


def repertoire(pairs):
    counts = {"white": Counter(), "black": Counter()}
    groups = defaultdict(list)
    for g, row in pairs:
        side = g["user_color"]
        name = g.get("opening") or g.get("eco")
        if not name:
            continue
        counts[side][name] += 1
        early = [m for m in row if m["move_number"] <= 15 and m.get("cpl") is not None]
        if early:
            groups[(side, g.get("eco"), name)].append(
                (won(g), avg(m["cpl"] for m in early))
            )
    lines = [
        {
            "eco": eco,
            "name": name,
            "color": side,
            "games_played": len(vals),
            "confidence": confidence(len(vals), len(vals)),
            "acpl": avg(v for _, v in vals),
            "win_rate_pct": rate(w for w, _ in vals)["pct"],
        }
        for (side, eco, name), vals in groups.items()
    ]
    lines.sort(key=lambda x: (x["games_played"] < 3, -x["acpl"]))
    return {
        **{
            side + "_top": [
                {
                    "name": name,
                    "count": n,
                    "share": rate(
                        [True] * n + [False] * (sum(counts[side].values()) - n)
                    ),
                }
                for name, n in counts[side].most_common(3)
            ]
            for side in counts
        },
        "weakest_openings": lines[:3],
    }


class FeatureExtractor:
    @staticmethod
    def extract_player_profile(games, target_username, eval_data):
        pairs = list(zip(games, eval_data, strict=True))
        for index, (g, row) in enumerate(pairs):
            for i, m in enumerate(row):
                m["game_index"] = index
                m.setdefault("move_number", i + 1)
                m.setdefault("patterns", {})
        records = [m for row in eval_data for m in row]
        measured = [m for m in records if m.get("quality")]
        b = behavior(pairs)
        t = timing(records)
        wins = rate(won(g) for g in games)
        draws = sum(g["result"] == "1/2-1/2" for g in games)
        acpl = avg(m.get("cpl") for m in measured)
        games_acc = [game_accuracy(row) for row in eval_data]
        covered = sum(x is not None for x in games_acc)
        mistakes = [m for m in measured if blunder(m)]
        motifs = {
            key + "_blunders": sum(
                bool(m["patterns"].get("is_" + key)) for m in mistakes
            )
            for key in ("capture", "fork", "pin", "discovered", "skewer")
        }
        motifs["queen_trades_accepted"] = sum(
            bool(m["patterns"].get("is_queen_trade")) for m in records
        )
        games_seen = sum(any(m.get("quality") for m in row) for row in eval_data)
        sources = Counter(s for m in records for s in m.get("sources", []))
        return {
            "summary": {
                "total_games": len(games),
                "wins": wins["hits"],
                "draws": draws,
                "losses": len(games) - wins["hits"] - draws,
                "win_rate_pct": wins["pct"],
                "acpl": acpl,
                "avg_accuracy_pct": avg(games_acc),
                "blunders_per_game": round(len(mistakes) / games_seen, 2)
                if games_seen
                else None,
                "accuracy_games": covered,
                "moves": len(records),
                "measured": len(measured),
                "cp_moves": sum(m.get("cpl") is not None for m in measured),
                "mate_moves": sum(
                    m.get("mate_before") is not None or m.get("mate_after") is not None
                    for m in measured
                ),
                "sources": dict(sources),
                "sample": wins,
                "accuracy_confidence": confidence(covered, covered),
            },
            "book_exit": book_exit(pairs),
            "behavior": b,
            "blunder_timing": t,
            "tactical_weaknesses": motifs,
            "repertoire": repertoire(pairs),
            "scores": {k: v["pct"] for k, v in b.items()},
        }
