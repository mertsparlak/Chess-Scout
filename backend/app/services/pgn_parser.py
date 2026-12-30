import io
import re
from collections import Counter
from datetime import datetime, timedelta
from urllib.parse import unquote

import chess.pgn


def timestamp(headers, date_key, time_key):
    try:
        return datetime.strptime(
            f"{headers[date_key]} {headers[time_key]}", "%Y.%m.%d %H:%M:%S"
        )
    except (KeyError, ValueError):
        return None


def opening_name(headers):
    label = headers.get("Opening")
    if label and label not in ("?", "Unknown"):
        return label
    url = headers.get("ECOUrl", "")
    if url.startswith("https://www.chess.com/openings/"):
        return unquote(url.split("/")[-1]).split("...")[0].replace("-", " ") or None
    return None


def read_moves(game, seconds, increment):
    board = game.board()
    start = seconds if board.ply() == 0 else None
    clocks = {chess.WHITE: start, chess.BLACK: start}
    moves = []
    for node in game.mainline():
        move = node.move
        color = board.turn
        before = clocks[color]
        after = node.clock()
        elapsed = node.emt()
        if (
            elapsed is None
            and before is not None
            and after is not None
            and increment is not None
        ):
            elapsed = max(0, before + increment - after)
        clocks[color] = after
        score = node.eval()
        info = {
            "fen_before": board.fen(),
            "san": board.san(move),
            "uci": move.uci(),
            "move_number": board.fullmove_number,
            "turn": "white" if color else "black",
            "clock_before": before,
            "clock_sec": after,
            "time_spent_sec": elapsed,
            "eval_cp": score.white().score() if score else None,
            "mate": score.white().mate() if score else None,
        }
        board.push(move)
        info["fen_after"] = board.fen()
        moves.append(info)
    return moves


class PGNParser:
    @staticmethod
    def parse_pgn_text(pgn_text, target_username=None):
        return PGNParser.read(pgn_text, target_username)[0]

    @staticmethod
    def read(pgn_text, target_username=None):
        stream = io.StringIO(pgn_text)
        target = (target_username or "").strip().casefold()
        games, skipped = [], Counter()
        seen = set()
        while (game := chess.pgn.read_game(stream)) is not None:
            h = dict(game.headers)
            white, black = h["White"].strip(), h["Black"].strip()
            if h.get("Variant", "").lower() not in (
                "",
                "standard",
                "chess",
                "normal",
                "from position",
            ):
                skipped["variant"] += 1
                continue
            if game.errors or not game.board().is_valid():
                skipped["invalid"] += 1
                continue
            if h["Result"] not in ("1-0", "0-1", "1/2-1/2"):
                skipped["unfinished"] += 1
                continue
            if not game.variations:
                skipped["empty"] += 1
                continue
            if white.casefold() == black.casefold() or (
                not target and white in ("", "?")
            ):
                skipped["ambiguous"] += 1
                continue
            target = target or white.casefold()
            if target not in (white.casefold(), black.casefold()):
                skipped["other_player"] += 1
                continue

            tc = h.get("TimeControl", "?")
            match = re.fullmatch(r"(\d+)(?:\+(\d+))?", tc)
            base = int(match[1]) if match else None
            inc = int(match[2] or 0) if match else None
            moves = read_moves(game, base, inc)
            start = timestamp(h, "UTCDate", "UTCTime")
            end = timestamp(h, "EndDate", "EndTime")
            if (
                start
                and not end
                and all(m["time_spent_sec"] is not None for m in moves)
            ):
                end = start + timedelta(seconds=sum(m["time_spent_sec"] for m in moves))
            uid = h.get("Link") or h.get("Site", "")
            if not uid.startswith("https://"):
                uid = (
                    white,
                    black,
                    h["Result"],
                    tc,
                    start,
                    moves[0]["fen_before"],
                    tuple(m["uci"] for m in moves),
                )
            if uid in seen:
                skipped["duplicate"] += 1
                continue
            seen.add(uid)
            games.append(
                {
                    "headers": h,
                    "white": white,
                    "black": black,
                    "result": h["Result"],
                    "eco": h.get("ECO")
                    if re.fullmatch("[A-E][0-9]{2}", h.get("ECO", ""))
                    else None,
                    "opening": opening_name(h),
                    "time_control": tc,
                    "base": base,
                    "increment": inc,
                    "start": start,
                    "end": end,
                    "user_color": "white" if target == white.casefold() else "black",
                    "total_moves": len(moves),
                    "moves": moves,
                }
            )
        return games, dict(skipped)
