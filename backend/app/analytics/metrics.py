from statistics import mean


def avg(values):
    samples = [v for v in values if v is not None]
    return round(mean(samples), 1) if samples else None


def confidence(samples, games):
    if not samples or not games:
        return "none"
    if samples >= 40 and games >= 20:
        return "high"
    return "medium" if samples >= 10 and games >= 5 else "low"


def events(observations):
    """Count distinct contributing games, ignoring unmeasured decisions."""
    observations = [(game, flag) for game, flag in observations if flag is not None]
    return rate(
        (flag for _, flag in observations),
        games=len({game for game, _ in observations}),
    )


def rate(flags, games=None):
    values = [bool(v) for v in flags if v is not None]
    hits = sum(values)
    games = len(values) if games is None else games
    return {
        "confidence": confidence(len(values), games),
        "games": games,
        "hits": hits,
        "total": len(values),
        "pct": round(100 * hits / len(values), 1) if values else None,
    }


def won(game):
    return game["result"] == ("1-0" if game["user_color"] == "white" else "0-1")


def blunder(m):
    return m["quality"] == "blunder" if m.get("quality") else None


def speed(g):
    if g.get("base") is None:
        return "unknown"
    seconds = g["base"] + 40 * g["increment"]
    return (
        "bullet"
        if seconds < 180
        else "blitz"
        if seconds < 600
        else "rapid"
        if seconds < 1800
        else "classical"
    )


def pressure(g, move):
    clock = move.get("clock_before")
    if clock is None or not g.get("base"):
        return None
    return clock <= max(2 * g["increment"], g["base"] * 0.1)
