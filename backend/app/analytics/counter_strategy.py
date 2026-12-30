class CounterStrategyGenerator:
    @staticmethod
    def generate_strategy(profile):
        s = profile["summary"]
        steps = [f"**Kapsam** · {s['moves']} hamlenin {s['measured']} tanesinde iki konum da değerlendirildi."]
        return {
            "summary_statement": f"{s['total_games']} oyun incelendi. {s['wins']} galibiyet, {s['draws']} beraberlik ve {s['losses']} mağlubiyet.",
            "exploitation_steps":steps, "dos":[], "donts":[],
        }
