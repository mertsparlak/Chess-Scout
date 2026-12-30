from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from app.services.lichess import LichessService
from app.services.chess_com import ChessComService
from app.services.pgn_parser import PGNParser
from app.analytics.stockfish_eval import StockfishEvaluator
from app.analytics.feature_extractor import FeatureExtractor
from app.analytics.counter_strategy import CounterStrategyGenerator
from app.analytics.tactical_detector import TacticalDetector
from app.analytics.openings import identify, opening_tree, repertoire_diversity, backtest
from app.analytics.metrics import speed
from app.analytics.positions import critical_positions
from app.analytics.gm_similarity import GMSimilarityEngine
from app.analytics.style import tendencies, engine_style, endgames
from app.analytics.performance import performance, time_data

app = FastAPI(
    title="ChessMind Intelligence Platform API",
    description="Chess Player Behavior & Scouting Analytics API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeUserRequest(BaseModel):
    username: str
    platform: str = "lichess"
    max_games: int = Field(20, ge=1, le=100)
    opening_games: int = Field(100, ge=1, le=200)
    lichess_token: Optional[str] = None

class AnalyzePGNRequest(BaseModel):
    pgn_text: str
    target_username: Optional[str] = None

@app.get("/api/health")
def health_check():
    evaluator = StockfishEvaluator()
    has_engine = evaluator.engine is not None
    evaluator.close()
    return {
        "status": "online",
        "stockfish_available": has_engine,
        "platform": "ChessMind API v1.0"
    }

@app.post("/api/analyze/user")
def analyze_user(req: AnalyzeUserRequest):
    username = req.username.strip()
    platform = req.platform.lower().strip()
    max_games = max(req.max_games, req.opening_games)

    try:
        if platform == "lichess":
            pgn_text = LichessService.fetch_user_games_pgn(username, max_games=max_games, api_token=req.lichess_token)
        elif platform == "chesscom":
            pgn_text = ChessComService.fetch_user_games_pgn(username, max_games=max_games)
        else:
            raise HTTPException(status_code=400, detail="Platform 'lichess' veya 'chesscom' olmalıdır.")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        status_code = 429 if "429" in str(e) or "sınır" in str(e) else 502
        raise HTTPException(status_code=status_code, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Oyun verileri alınırken bir hata oluştu: {str(e)}")

    if not pgn_text:
        raise HTTPException(status_code=404, detail=f"'{username}' kullanıcısı için {platform} üzerinde incelenecek oyun bulunamadı.")

    return _process_pgn_analysis(pgn_text, target_username=username, limit=req.max_games)

@app.post("/api/analyze/pgn")
def analyze_pgn(req: AnalyzePGNRequest):
    if not req.pgn_text.strip():
        raise HTTPException(status_code=400, detail="PGN metni boş olamaz.")
    return _process_pgn_analysis(req.pgn_text, target_username=req.target_username)

def _process_pgn_analysis(pgn_text: str, target_username: Optional[str] = None, limit=30) -> Dict[str, Any]:
    games, skipped = PGNParser.read(pgn_text, target_username=target_username)
    if not games:
        raise HTTPException(status_code=400, detail="PGN verisinden geçerli oyun ayrıştırılamadı.")

    if not target_username and games:
        target_username = games[0]["white"]

    for g in games:
        identify(g)
        g["speed"] = speed(g)
    tree = opening_tree(games)
    archive_count = len(games)
    holdout = backtest(games)
    if all(g["start"] for g in games):
        games.sort(key=lambda g:g["start"], reverse=True)
    games = games[:limit]
    evaluator = StockfishEvaluator(depth=12)
    eval_data = []
    try:
        for game in games:
            row = evaluator.analyze(game)
            TacticalDetector.annotate(game, row)
            eval_data.append(row)
    finally:
        evaluator.close()

    profile = FeatureExtractor.extract_player_profile(games, target_username, eval_data)
    profile["summary"].update(skipped=skipped, archive_count=archive_count)
    pairs = list(zip(games, eval_data))
    profile["critical"] = critical_positions(pairs)
    profile["outcomes"] = performance(pairs)
    profile["time"] = time_data(pairs)
    profile["style"] = {**tendencies(games),**engine_style(pairs)}
    profile["endgames"] = endgames(pairs)
    profile["tree"] = tree
    profile["holdout"] = holdout
    profile["diversity"] = repertoire_diversity(tree)
    strategy = CounterStrategyGenerator.generate_strategy(profile)
    gm_similarity = GMSimilarityEngine.compute_similarity(profile["style"])

    return {
        "target_username": target_username,
        "profile": profile,
        "counter_strategy": strategy,
        "gm_similarity": gm_similarity,
        "games_analyzed": len(games)
    }
