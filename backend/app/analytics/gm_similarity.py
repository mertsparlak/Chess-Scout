"""Similarity is a descriptive distance over shared playing tendencies, not playing strength."""

import json
import math
from pathlib import Path
from statistics import pstdev

DATA = json.loads(
    Path(__file__).with_name("references.json").read_text(encoding="utf8")
)
REFERENCES = DATA["players"]
AXES = (
    "short",
    "development",
    "attack",
    "check",
    "capture",
    "storm",
    "defense",
    "complex",
)
SCALES = {
    k: max(2, pstdev(p["metrics"][k]["pct"] for p in REFERENCES.values())) for k in AXES
}


class GMSimilarityEngine:
    @staticmethod
    def compute_similarity(style):
        common = [
            k
            for k in AXES
            if style.get(k, {}).get("games", 0) >= 5 and style[k]["pct"] is not None
        ]
        if len(common) < 5:
            return None
        matches = []
        for key, ref in REFERENCES.items():
            values = {k: ref["metrics"][k]["pct"] for k in common}
            distance = math.sqrt(
                sum(((style[k]["pct"] - values[k]) / SCALES[k]) ** 2 for k in common)
                / len(common)
            )
            matches.append(
                {
                    "id": key,
                    "name": ref["name"],
                    "gm_scores": values,
                    "title": f"{ref['games']} oyun · {ref['years'][0]}–{ref['years'][1]}",
                    "description": f"Kısa rok %{values.get('short', '—')} · Şah çevresine saldırı %{values.get('attack', '—')}",
                    "similarity_pct": round(100 / (1 + distance), 1),
                }
            )
        matches.sort(key=lambda m: -m["similarity_pct"])
        return {
            "primary_match": matches[0],
            "top_matches": matches[:4],
            "source": DATA["source"],
            "axes": common,
            "archetype": {
                "badge": f"{matches[0]['name']} ile benzer tercihler",
                "tagline": f"{len(common)} ortak ölçüm · Deneysel stil puanı, 100 üzerinden.",
            },
        }
