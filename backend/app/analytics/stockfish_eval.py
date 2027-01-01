"""All position records are White POV. Loss and chance changes use the mover's POV."""

import math
import os
import shutil
import statistics

import chess
import chess.engine


def chances(position):
    if position.get("mate") is not None:
        return 100.0 if position["mate"] > 0 else 0.0
    cp = position.get("score_cp")
    if cp is not None:
        return 100 / (1 + math.exp(-0.00368208 * min(1000, max(-1000, cp))))


def assess(before, after, white):
    sign = 1 if white else -1
    a, b = before["score_cp"], after["score_cp"]
    p, q = chances(before), chances(after)
    measured = p is not None and q is not None
    cpl = max(0, sign * (a - b)) if a is not None and b is not None else None
    loss = max(0, sign * (p - q)) if measured else None
    accuracy = quality = None
    if measured:
        # Lichess win-chance mapping incl. the engine uncertainty allowance.
        accuracy = max(
            0,
            min(
                100,
                103.1668100711649 * math.exp(-0.04354415386754 * loss) - 2.16692474019,
            ),
        )
        quality = (
            "blunder"
            if loss >= 15
            else "mistake"
            if loss >= 8
            else "inaccuracy"
            if loss >= 4
            else "good"
        )
    return {
        "eval_before_cp": a,
        "eval_after_cp": b,
        "mate_before": before.get("mate"),
        "mate_after": after.get("mate"),
        "cpl": cpl,
        "accuracy": accuracy,
        "chance_before": p if white or p is None else 100 - p,
        "chance_after": q if white or q is None else 100 - q,
        "loss": loss,
        "quality": quality,
        "sources": [before["source"], after["source"]],
        "best_move_uci": before.get("best_move_uci"),
        "best_move_san": before.get("best_move_san"),
        "reply": after.get("best_move_uci"),
        "line": after.get("line", []),
    }


def game_accuracy(records):
    valid = [
        m
        for m in records
        if m.get("accuracy") is not None and m.get("weight") is not None
    ]
    if not valid:
        return None
    weighted = sum(m["accuracy"] * m["weight"] for m in valid) / sum(
        m["weight"] for m in valid
    )
    return (weighted + statistics.harmonic_mean(m["accuracy"] for m in valid)) / 2


def position(cp=None, mate=None, source="missing", **kwargs):
    return dict(
        score_cp=cp, mate=mate, is_mate=mate is not None, source=source, **kwargs
    )


class StockfishEvaluator:
    def __init__(self, stockfish_path=None, depth=12, start=True):
        self.depth = depth
        path = os.path.join(
            os.path.dirname(__file__), "..", "..", "bin", "stockfish.exe"
        )
        self.stockfish_path = stockfish_path or (
            path if os.path.exists(path) else shutil.which("stockfish")
        )
        self.engine = None
        self.cache = {}
        if start and self.stockfish_path:
            try:
                self.engine = chess.engine.SimpleEngine.popen_uci(self.stockfish_path)
            except (OSError, chess.engine.EngineError, TimeoutError):
                pass

    def evaluate_position(self, board, player_color=chess.WHITE):
        outcome = board.outcome()
        if outcome:
            if outcome.winner is None:
                return position(0, source="terminal")
            return position(
                mate=1 if outcome.winner == player_color else -1, source="terminal"
            )
        if not self.engine:
            return position()
        # Include game history for repetition-sensitive evaluations.
        key = (board.root().fen(), tuple(board.move_stack), player_color)
        if key not in self.cache:
            try:
                info = self.engine.analyse(board, chess.engine.Limit(depth=self.depth))
                score = info["score"].pov(player_color)
                pv = info.get("pv", [])
                self.cache[key] = position(
                    score.score(),
                    score.mate(),
                    "stockfish",
                    best_move_uci=pv[0].uci() if pv else None,
                    best_move_san=board.san(pv[0]) if pv else None,
                    line=[m.uci() for m in pv[:6]],
                )
            except (chess.engine.EngineError, TimeoutError, OSError, KeyError):
                return position()
        return self.cache[key]

    def evaluate_move(self, fen_before, played_move_uci):
        board = chess.Board(fen_before)
        before = self.evaluate_position(board)
        move = board.parse_uci(played_move_uci)
        capture = board.is_capture(move)
        board.push(move)
        return dict(
            assess(before, self.evaluate_position(board), not board.turn),
            patterns={"is_capture": capture},
        )

    def analyze(self, game):
        moves = game["moves"]
        board = chess.Board(moves[0]["fen_before"])
        positions = [self.evaluate_position(board)]
        for m in moves:
            board.push_uci(m["uci"])
            value = self.evaluate_position(board)
            if value["source"] == "missing" and (
                m["eval_cp"] is not None or m["mate"] is not None
            ):
                value = position(m["eval_cp"], m["mate"], "pgn")
            positions.append(value)

        # One trailing window per ply; repeat the first complete window at the start.
        win = [chances(p) for p in positions]
        width = min(8, max(2, len(moves) // 10))
        records = []
        for i, m in enumerate(moves):
            if m["turn"] != game["user_color"]:
                continue
            end = max(width, i + 2)
            window = win[end - width : end]
            weight = (
                None if None in window else min(12, max(0.5, statistics.pstdev(window)))
            )
            result = assess(positions[i], positions[i + 1], m["turn"] == "white")
            result["critical_decision"] = (
                i > 0
                and chances(positions[i - 1]) is not None
                and win[i] is not None
                and abs(win[i] - win[i - 1]) >= 8
            ) or result["quality"] in ("mistake", "blunder")
            records.append(
                dict(
                    m,
                    **result,
                    weight=weight,
                    ply=i,
                    patterns={
                        "is_capture": chess.Board(m["fen_before"]).is_capture(
                            chess.Move.from_uci(m["uci"])
                        )
                    },
                )
            )
        return records

    def close(self):
        if self.engine:
            try:
                self.engine.quit()
            except (chess.engine.EngineError, TimeoutError, OSError):
                self.engine.close()
            self.engine = None
