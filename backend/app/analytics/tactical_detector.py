"""Candidate motifs describe what the mover creates. Vulnerability is assessed on replies."""

import chess

VALUES = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 100,
}


def attacked(board, square, color):
    return board.attacks(square) & chess.SquareSet(board.occupied_co[color])


def skewers(board, square):
    if board.piece_type_at(square) not in (chess.BISHOP, chess.ROOK, chess.QUEEN):
        return False
    enemy = board.turn
    for front in attacked(board, square, enemy):
        cleared = board.copy(stack=False)
        cleared.remove_piece_at(front)
        for back in attacked(cleared, square, enemy):
            if (
                chess.between(square, back) & chess.BB_SQUARES[front]
                and VALUES[board.piece_type_at(front)]
                > VALUES[board.piece_type_at(back)]
            ):
                return True
    return False


def after_mates(board, reply):
    b = board.copy(stack=False)
    b.push(reply)
    return b.is_checkmate()


class TacticalDetector:
    @staticmethod
    def detect_patterns(board, move):
        after = board.copy(stack=False)
        after.push(move)
        enemy = after.turn
        dest = move.to_square
        targets = attacked(after, dest, enemy)
        pin = any(
            after.is_pinned(enemy, sq) and not board.is_pinned(enemy, sq)
            for sq in targets
            if sq != after.king(enemy)
        )
        discovered = False
        for sq in chess.SquareSet(
            (after.bishops | after.rooks | after.queens) & after.occupied_co[board.turn]
        ):
            if sq == dest or board.piece_at(sq) != after.piece_at(sq):
                continue
            revealed = attacked(after, sq, enemy) - attacked(board, sq, enemy)
            if any(
                chess.between(sq, target) & chess.BB_SQUARES[move.from_square]
                for target in revealed
            ):
                discovered = True
                break
        takes_queen = board.piece_type_at(dest) == chess.QUEEN and board.is_capture(
            move
        )
        exchanges = (
            takes_queen
            and board.piece_type_at(move.from_square) == chess.QUEEN
            and any(reply.to_square == dest for reply in after.legal_moves)
        )
        return {
            "is_capture": board.is_capture(move),
            "is_queen_trade": exchanges,
            "is_fork": sum(after.piece_type_at(sq) != chess.PAWN for sq in targets)
            >= 2,
            "is_pin": pin,
            "is_discovered": discovered,
            "is_skewer": skewers(after, dest),
        }

    @staticmethod
    def annotate(game, records):
        for m in records:
            board = chess.Board(m["fen_before"])
            move = board.parse_uci(m["uci"])
            created = TacticalDetector.detect_patterns(board, move)
            m["created"] = created
            board.push(move)
            following = game["moves"][m["ply"] + 1 :]
            played = following[0]["uci"] if following else None
            m["played_reply"] = played
            m["patterns"] = {
                "is_capture": created["is_capture"],
                "is_queen_trade": bool(
                    created["is_queen_trade"]
                    and played
                    and chess.Move.from_uci(played).to_square == move.to_square
                ),
            }
            if m["reply"] and m["quality"] in ("mistake", "blunder"):
                reply = board.parse_uci(m["reply"])
                threats = TacticalDetector.detect_patterns(board, reply)
                if after_mates(board, reply):
                    continue
                m["patterns"].update(
                    {
                        k: v
                        for k, v in threats.items()
                        if k not in ("is_capture", "is_queen_trade")
                    }
                )
