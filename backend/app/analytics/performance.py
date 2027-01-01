import itertools
from collections import defaultdict

from .metrics import avg, blunder, events, pressure, rate, speed, won
from .stockfish_eval import chances

ADVANTAGE = chances({"score_cp": 200})


def sustained(values, predicate):
    return any(
        a is not None and b is not None and predicate(a) and predicate(b)
        for a, b in itertools.pairwise(values)
    )


def outcomes(pairs):
    bins = defaultdict(list)
    for g, row in pairs:
        values = [m["chance_before"] for m in row]
        win = won(g)
        loss = not win and g["result"] != "1/2-1/2"
        if sustained(values, lambda x: x >= ADVANTAGE):
            bins["conversion"].append(win)
            bins["throw"].append(loss)
        if sustained(values, lambda x: x <= 100 - ADVANTAGE):
            bins["comeback"].append(not loss)
        # First comparable decision after the opening. For short games, use the final decision.
        if (
            values
            and values[min(15, len(values) - 1)] is not None
            and abs(values[min(15, len(values) - 1)] - 50) <= 5
        ):
            bins["equal"].append(win)
        if any(
            m["chance_before"] is not None
            and m["chance_before"] >= ADVANTAGE
            and m.get("chance_after") is not None
            and m["chance_after"] < 55
            for m in row
        ):
            bins["missed"].append(True)
        elif any(
            m["chance_before"] is not None
            and m["chance_before"] >= ADVANTAGE
            and m.get("chance_after") is not None
            for m in row
        ):
            bins["missed"].append(False)
    return {
        k: rate(bins[k]) for k in ("conversion", "throw", "comeback", "equal", "missed")
    }


def time_data(pairs):
    buckets = defaultdict(list)
    for g, row in pairs:
        buckets[speed(g)].append((g, row))
    result = {}
    for key, games in buckets.items():
        groups = defaultdict(list)
        for i, (g, row) in enumerate(games):
            timeout = g["headers"].get("Termination", "").casefold()
            if timeout and timeout not in ("?", "unknown"):
                groups["flag"].append(
                    (
                        i,
                        not won(g)
                        and g["result"] != "1/2-1/2"
                        and any(
                            t in timeout
                            for t in (
                                "time forfeit",
                                "on time",
                                "timeout",
                                "out of time",
                            )
                        ),
                    )
                )
            for m in row:
                low = pressure(g, m)
                if low is not None:
                    groups["low" if low else "normal"].append((i, blunder(m)))
                if m["move_number"] in (10, 20) and m["clock_sec"] is not None:
                    groups["clock" + str(m["move_number"])].append(m["clock_sec"])
                if m.get("ply", 0) > 0 and m["clock_before"] is not None:
                    opp = g["moves"][m["ply"] - 1]["clock_sec"]
                    if opp is not None:
                        groups["lead"].append((i, m["clock_before"] > opp))
                elapsed = m["time_spent_sec"]
                if elapsed is not None and g.get("base"):
                    if elapsed <= 1:
                        groups["fast"].append((i, blunder(m)))
                    if elapsed >= max(g["base"] * 0.05, 2 * g["increment"], 3):
                        groups["slow"].append((i, blunder(m)))
                    if m.get("critical_decision"):
                        groups["critical_time"].append(elapsed)
                    if m["quality"] in ("mistake", "blunder"):
                        groups["error_time"].append(elapsed)

        def clock_accuracy(low, games=games):
            scores = [
                m["accuracy"]
                for g, row in games
                for m in row
                if pressure(g, m) is low and m.get("accuracy") is not None
            ]
            return {"value": avg(scores), "n": len(scores)}

        result[key] = {
            "normal_acc": clock_accuracy(False),
            "low_acc": clock_accuracy(True),
            "games": len(games),
            "rates": {
                k: events(groups[k])
                for k in ("low", "normal", "lead", "fast", "slow", "flag")
            },
            "seconds": {
                k: {"value": avg(groups[k]), "n": len(groups[k])}
                for k in ("clock10", "clock20", "error_time", "critical_time")
            },
        }
    return result


def performance(pairs):
    grouped = defaultdict(list)
    for g, row in pairs:
        grouped["speed:" + speed(g)].append((g, row))
        grouped["color:" + g["user_color"]].append((g, row))
        try:
            diff = int(g["headers"]["WhiteElo"]) - int(g["headers"]["BlackElo"])
        except (ValueError, KeyError):
            continue
        gap = diff if g["user_color"] == "white" else -diff
        grouped[
            "rating:" + ("lower" if gap > 100 else "higher" if gap < -100 else "peer")
        ].append((g, row))
    return {"all": outcomes(pairs), **{k: outcomes(v) for k, v in grouped.items()}}
