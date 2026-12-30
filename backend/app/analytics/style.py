from collections import defaultdict

import chess

from .metrics import events, rate, avg, won
from .performance import ADVANTAGE, sustained
from .stockfish_eval import game_accuracy
from .tactical_detector import VALUES


def passed(board, color):
    result=set()
    for square in board.pieces(chess.PAWN,color):
        x,y = chess.square_file(square),chess.square_rank(square)
        if not any(abs(chess.square_file(p)-x)<=1 and (chess.square_rank(p)>y if color else chess.square_rank(p)<y)
                   for p in board.pieces(chess.PAWN,not color)):
            result.add(square)
    return result


def endgame_type(board):
    pieces = board.knights | board.bishops | board.rooks | board.queens
    if pieces.bit_count()>4:
        return None
    if not pieces:
        return "pawn" if board.pawns else None
    if pieces == board.rooks:
        return "rook"
    if pieces == board.queens:
        return "queen"
    if not (board.rooks or board.queens):
        return "minor"
    return "mixed"


def endgames(pairs):
    buckets=defaultdict(list)
    for g,row in pairs:
        groups=defaultdict(list)
        for m in row:
            board=chess.Board(m["fen_before"])
            k=endgame_type(board)
            if k:
                groups[k].append(m)
        for k,group in groups.items():
            buckets[k].append((g,group))
    result={}
    for kind in ("rook","pawn","minor","queen","mixed"):
        group=buckets[kind]
        strong,weak=[],[]
        for g,row in group:
            values=[m["chance_before"] for m in row]
            if sustained(values,lambda x:x>=ADVANTAGE):
                strong.append(won(g))
            if sustained(values,lambda x:x<=100-ADVANTAGE):
                weak.append(won(g) or g["result"]=="1/2-1/2")
        result[kind]={"games":len(group),"conversion":rate(strong),"comeback":rate(weak),
                      "win":rate(won(g) for g,_ in group),
                      "accuracy":avg(game_accuracy(row) for _,row in group)}
    return result


def threats(board,color):
    return {sq for sq in chess.SquareSet(board.occupied_co[color] & ~board.kings)
            if board.is_attacked_by(not color,sq) and not board.is_attacked_by(color,sq)}


def tendencies(games):
    counts=defaultdict(list)
    for i,g in enumerate(games):
        color=g["user_color"]=="white"
        castle=None
        if g["moves"][0]["fen_before"] != chess.STARTING_FEN:
            continue
        for j,m in enumerate(g["moves"]):
            if m["turn"]!=g["user_color"]: continue
            b=chess.Board(m["fen_before"])
            move=chess.Move.from_uci(m["uci"])
            after=b.copy(stack=False)
            after.push(move)
            dest=move.to_square
            p=b.piece_type_at(move.from_square)
            if b.is_castling(move):
                castle="short" if b.is_kingside_castling(move) else "long"
            if m["move_number"]<=10:
                counts["development"].append((i,p in (chess.BISHOP,chess.KNIGHT) and chess.square_rank(move.from_square)==(0 if color else 7)))
            king=b.king(not color)
            ring=chess.SquareSet(chess.BB_KING_ATTACKS[king] | chess.BB_SQUARES[king])
            counts["attack"].append((i,bool(after.attacks(dest) & ring)))
            counts["check"].append((i,after.is_check()))
            counts["capture"].append((i,b.is_capture(move)))
            if p==chess.PAWN:
                counts["storm"].append((i,abs(chess.square_file(dest)-chess.square_file(king))<=1 and
                                        (chess.square_rank(dest)>=4 if color else chess.square_rank(dest)<=3)))
            if b.queens & b.occupied_co[not color] and b.queens & b.occupied_co[color]:
                def option(candidate):
                    if b.piece_type_at(candidate.from_square)!=chess.QUEEN or b.piece_type_at(candidate.to_square)!=chess.QUEEN:
                        return False
                    tmp=b.copy(stack=False)
                    tmp.push(candidate)
                    return any(r.to_square==candidate.to_square for r in tmp.legal_moves)
                if any(option(c) for c in b.generate_legal_captures(to_mask=b.queens)):
                    counts["queens"].append((i,option(move)))
            danger=threats(b,color)
            if danger:
                counts["defense"].append((i, not threats(after,color)))
            if m["move_number"]>10 and not endgame_type(b):
                counts["complex"].append((i,after.legal_moves.count()>=35 and not b.is_capture(move)))
            if p==chess.PAWN or b.is_capture(move):
                old=passed(b,color)
                if move.from_square in old:
                    old.add(dest)
                counts["passed"].append((i,bool(passed(after,color)-old)))
        for k in ("short","long","uncastled"):
            counts[k].append((i,(castle or "uncastled")==k))
    keys=("short","long","uncastled","development","attack","check","capture","storm","queens","defense","complex","passed")
    return {k:events(counts[k]) for k in keys}


def engine_style(pairs):
    """Only score observed sacrifices with compensation, never infer intent."""
    sacrifices, simplify = [],[]
    for i,(g,row) in enumerate(pairs):
        for m in row:
            if m["loss"] is None:
                continue
            b=chess.Board(m["fen_before"])
            move=chess.Move.from_uci(m["uci"])
            captured=VALUES.get(b.piece_type_at(move.to_square),int(b.is_en_passant(move)))
            offered=VALUES[b.piece_type_at(move.from_square)]
            next_uci=m["played_reply"]
            reply=chess.Move.from_uci(next_uci) if next_uci else None
            taken=reply is not None and reply.to_square==move.to_square and not move.promotion
            if m["chance_before"]>=ADVANTAGE and any(b.generate_legal_captures()):
                simplify.append((i,bool(captured and taken)))
            if offered in (3,5,9):
                recovers=False
                if taken and m["ply"]+2<len(g["moves"]):
                    response=chess.Move.from_uci(g["moves"][m["ply"]+2]["uci"])
                    recovers=response.to_square==move.to_square
                sacrifices.append((i,taken and not recovers and offered-captured>=2 and m["loss"]<4 and m["chance_after"]>=45))
    return {"sacrifice":events(sacrifices),"simplify":events(simplify)}
