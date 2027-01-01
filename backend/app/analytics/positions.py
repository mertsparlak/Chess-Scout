"""Engine lines and geometric motifs are evidence, not causal classifications."""

from collections import defaultdict

import chess

from .metrics import confidence, events
from .openings import date, key, link
from .tactical_detector import after_mates as checkmate


def matings(board):
    return [
        m for m in board.legal_moves if board.gives_check(m) and checkmate(board, m)
    ]


def motif_tags(m):
    tags = [
        name
        for name in ("fork", "pin", "skewer", "discovered")
        if m["patterns"].get("is_" + name)
    ]
    b = chess.Board(m["fen_after"])
    reply = b.parse_uci(m["reply"]) if m["reply"] else None
    if m["mate_after"] is not None and m["chance_after"] == 0:
        tags.append("mate_threat")
    if not reply:
        return tags
    if checkmate(b, reply):
        tags = ["mate_threat"]
        tags.append("mate_one")
        if chess.square_name(reply.to_square) in ("h2", "h7"):
            tags.append("h_file")
        if (
            chess.square_rank(b.king(not b.turn)) == (0 if b.turn == chess.BLACK else 7)
            and chess.square_rank(reply.to_square)
            == chess.square_rank(b.king(not b.turn))
            and b.piece_type_at(reply.from_square) in (chess.ROOK, chess.QUEEN)
        ):
            tags.append("back_rank")
        return tags
    if b.is_capture(reply) and not b.is_en_passant(reply):
        target = reply.to_square
        defenders = b.attackers(not b.turn, target)
        if not defenders:
            tags.append("loose")
        elif len(defenders) == 1:
            defender = next(iter(defenders))
            other = [
                sq
                for sq in b.attacks(defender)
                if sq != target
                and b.color_at(sq) == (not b.turn)
                and b.piece_type_at(sq) not in (chess.PAWN, chess.KING)
                and b.is_attacked_by(b.turn, sq)
                and len(b.attackers(not b.turn, sq)) == 1
            ]
            if other and len(m["line"]) >= 3:
                recapture = chess.Move.from_uci(m["line"][1])
                follow = chess.Move.from_uci(m["line"][2])
                if recapture.from_square == defender and follow.to_square in other:
                    tags.append("overload")
    # A forcing intermezzo before recovering the piece in the main variation.
    if (
        len(m["line"]) >= 3
        and m["patterns"]["is_capture"]
        and reply.to_square != chess.Move.from_uci(m["uci"]).to_square
        and (b.gives_check(reply) or b.is_capture(reply))
        and chess.Move.from_uci(m["line"][2]).to_square
        == chess.Move.from_uci(m["uci"]).to_square
    ):
        tags.append("zwischenzug")
    return tags


def critical_positions(pairs):
    examples, opportunities = [], []
    seen = defaultdict(set)
    seen_errors = defaultdict(set)
    eligible = []
    mate_defenses = []
    for i, (g, row) in enumerate(pairs):
        for m in row:
            k = key(m["fen_before"])
            seen[k].add(i)
            move = chess.Move.from_uci(m["uci"])
            board = chess.Board(m["fen_before"])
            missed = False
            if m["mate_before"] is not None and m["chance_before"] == 100:
                options = matings(board)
                if options:
                    missed = move not in options
                    opportunities.append((i, missed))
            # A threat is real if passing would allow mate and a legal defense exists.
            if m["quality"] and m["chance_before"] > 0 and not board.is_check():
                board.push(chess.Move.null())
                danger = bool(matings(board))
                board.pop()
                if danger:
                    mate_defenses.append(
                        (i, not bool(matings(chess.Board(m["fen_after"]))))
                    )
            if m["quality"] is None:
                continue
            eligible.append((i, m))
            if not missed and m["quality"] not in ("mistake", "blunder"):
                continue
            seen_errors[k].add(i)
            tags = motif_tags(m)
            if missed:
                tags.append("missed_mate")
            after = chess.Board(m["fen_after"])
            played = m["played_reply"]
            examples.append(
                {
                    "id": i,
                    "color": g["user_color"],
                    "number": m["move_number"],
                    "date": date(g),
                    "url": link(g),
                    "fen": m["fen_before"],
                    "after": m["fen_after"],
                    "san": m["san"],
                    "uci": m["uci"],
                    "best": m["best_move_san"],
                    "best_uci": m["best_move_uci"],
                    "reply": after.san(after.parse_uci(m["reply"]))
                    if m["reply"]
                    else None,
                    "played": after.san(after.parse_uci(played)) if played else None,
                    "line": after.variation_san(
                        [chess.Move.from_uci(u) for u in m["line"]]
                    ),
                    "loss": round(m["loss"], 1),
                    "chance_before": round(m["chance_before"], 1),
                    "chance_after": round(m["chance_after"], 1),
                    "tags": tags,
                    "position": k,
                }
            )
    motifs = {}
    for tag in sorted({tag for ex in examples for tag in ex["tags"]}):
        ids = {e["id"] for e in examples if tag in e["tags"]}
        motifs[tag] = events((i, i in ids) for i in {index for index, _ in eligible})
    for ex in examples:
        k = ex.pop("position")
        ex.update(
            games=len(seen_errors[k]),
            visits=len(seen[k]),
            confidence=confidence(len(seen[k]), len(seen[k])),
        )
    examples.sort(
        key=lambda ex: (ex["games"], "mate_one" in ex["tags"], ex["loss"]), reverse=True
    )
    return {
        "examples": examples,
        "motifs": motifs,
        "missed_mate": events(opportunities),
        "mate_defense": events(mate_defenses),
    }
