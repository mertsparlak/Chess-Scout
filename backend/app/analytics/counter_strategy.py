"""Preparation notes must point back to observations. Never infer a player's emotions."""


def opening_plans(tree):
    plans = []
    for color, nodes in tree.items():
        starts = nodes.get("root", [])
        lines = (
            [([], starts)]
            if color == "white"
            else [([e["san"]], nodes.get(e["next"], [])) for e in starts[:3]]
        )
        for prefix, edges in lines:
            if not edges:
                continue
            e = edges[0]
            sample = e["sample"]
            if sample["total"] < 5 or sample["hits"] < 3 or sample["pct"] < 40:
                continue
            line = "1. " + " ".join([*prefix, e["san"]])
            plans.append(
                {
                    "side": "black" if color == "white" else "white",
                    "text": f"{line} hattını çalış. Bu konumda {sample['hits']}/{sample['total']} oyunda {e['san']} seçilmiş.",
                    "url": e["url"],
                    "confidence": sample["confidence"],
                }
            )
    return plans


class CounterStrategyGenerator:
    @staticmethod
    def generate_strategy(profile):
        s = profile["summary"]
        steps = [
            f"**Kapsam** · {s['moves']} hamlenin {s['measured']} tanesinde iki konum da değerlendirildi."
        ]
        plans = opening_plans(profile.get("tree", {}))
        dos, donts = [], []
        critical = profile.get("critical", {})
        for ex in critical.get("examples", []):
            if ex["games"] >= 2 and ex["reply"]:
                plans.append(
                    {
                        "side": "white" if ex["color"] == "black" else "black",
                        "text": f"{ex['visits']} oyunun {ex['games']} tanesinde bu konumda hata var. {ex['number']}. hamlede {ex['san']} gelirse {ex['reply']} yanıtını incele.",
                        "url": ex["url"],
                        "confidence": ex["confidence"],
                        "fen": ex["after"],
                    }
                )
                break
        for tag, stat in critical.get("motifs", {}).items():
            if stat["hits"] < 2 or tag not in (
                "h_file",
                "back_rank",
                "fork",
                "pin",
                "loose",
                "mate_one",
            ):
                continue
            tip = {
                "h_file": "h2 ve h7’de vezire destek veren taşları kontrol et.",
                "back_rank": "Son sırada şahın kaçış karelerini ve kale girişlerini ara.",
                "mate_one": "Her şah çekişte tek hamlede mat olasılığını kontrol et.",
                "fork": "Aynı anda iki hedefe saldıran yanıtları ara.",
                "pin": "Şah hattındaki açmazları kontrol et.",
                "loose": "Savunmasız kalan taşlara bak.",
            }[tag]
            candidate = next(ex for ex in critical["examples"] if tag in ex["tags"])
            steps.append(
                f"**{stat['hits']}/{stat['total']} oyunda motif** · {tip} Örnek devam {candidate['line']}."
            )
        for kind, values in profile.get("time", {}).items():
            a, b = values["rates"]["low"], values["rates"]["normal"]
            if (
                min(a["games"], b["games"]) >= 5
                and min(a["total"], b["total"]) >= 20
                and a["pct"] >= b["pct"] + 5
            ):
                dos.append(
                    f"{kind.capitalize()} temposunda kendi süreni koru. Az sürede {a['hits']}/{a['total']}, normal sürede {b['hits']}/{b['total']} büyük hata var."
                )
        exit_stats = profile.get("book_exit", {})
        if exit_stats.get("games", 0) >= 10 and exit_stats["drop"] >= 10:
            dos.append(
                f"Bilinen son açılış konumundan sonraki seçenekleri çalış. {exit_stats['games']} oyunda doğruluk ortalama {exit_stats['drop']} puan düştü."
            )
        style = profile.get("style", {})
        for k, tip in [
            ("long", "Karşı kanatlarda rok ihtimaline hazırlan."),
            ("queens", "Vezir değişimli devamları çalış."),
        ]:
            sample = style.get(k, {})
            if (
                sample.get("total", 0) >= 10
                and sample["games"] >= 5
                and sample["pct"] >= (35 if k == "long" else 65)
            ):
                cause = "uzun rok" if k == "long" else "vezir değişimi"
                dos.append(
                    f"{tip} {sample['hits']}/{sample['total']} gözlemde {cause} seçildi."
                )
        outcomes = profile.get("outcomes", {}).get("all", {})
        for key, tip in [
            ("throw", "Gerideyken karşı oyun olanaklarını erken bırakma."),
            ("comeback", "Öndeyken gereksiz karşı oyun verme."),
        ]:
            item = outcomes.get(key)
            if item and item["total"] >= 5 and item["pct"] >= 30:
                context = (
                    "avantajdan kaybetti" if key == "throw" else "geriden puan aldı"
                )
                donts.append(
                    f"{tip} Rakip {item['hits']}/{item['total']} oyunda {context}."
                )
        for k, values in profile.get("endgames", {}).items():
            r = values["conversion"]
            if r["total"] >= 5 and r["pct"] >= 75:
                title = {
                    "pawn": "piyon",
                    "rook": "kale",
                    "minor": "hafif taş",
                    "queen": "vezir",
                    "mixed": "karışık taş",
                }[k]
                donts.append(
                    f"Gerideyken {title} sonuna otomatik geçme. Rakip bu sonlarda {r['hits']}/{r['total']} avantajı kazanca çevirdi."
                )
        return {
            "summary_statement": f"{s['total_games']} oyun incelendi. {s['wins']} galibiyet, {s['draws']} beraberlik ve {s['losses']} mağlubiyet.",
            "exploitation_steps": steps,
            "plans": plans,
            "dos": dos,
            "donts": donts,
        }
