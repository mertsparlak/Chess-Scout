from statistics import mean


def avg(values):
    samples = [v for v in values if v is not None]
    return round(mean(samples), 1) if samples else None


def rate(flags):
    values = [bool(v) for v in flags if v is not None]
    hits = sum(values)
    return {"hits": hits, "total": len(values), "pct": round(100 * hits / len(values), 1) if values else None}


def won(game):
    return game["result"] == ("1-0" if game["user_color"] == "white" else "0-1")


def blunder(m):
    return m["quality"] == "blunder" if m.get("quality") else None


def speed(g):
    if g.get("base") is None:
        return "unknown"
    seconds = g["base"] + 40 * g["increment"]
    return "bullet" if seconds < 180 else "blitz" if seconds < 600 else "rapid" if seconds < 1800 else "classical"


def pressure(g, move):
    clock = move.get("clock_before")
    if clock is None or not g.get("base"):
        return None
    return clock <= max(2 * g["increment"], g["base"] * .1)
