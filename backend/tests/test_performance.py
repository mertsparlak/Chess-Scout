from app.analytics.performance import outcomes, time_data
from app.services.pgn_parser import PGNParser
from test_import import pgn


def game(result):
    return PGNParser.parse_pgn_text(
        pgn(result=result, extra='[TimeControl "180+2"]\n')
    )[0]


def row(vals):
    return [
        {
            "chance_before": x,
            "quality": "good",
            "move_number": i + 1,
            "clock_before": 12,
            "clock_sec": 11,
            "time_spent_sec": 3,
        }
        for i, x in enumerate(vals)
    ]


def test_two_decisions_and_once_per_game():
    pairs = [
        (game("1-0"), row([80, 80, 80, 80])),
        (game("0-1"), row([80, 80])),
        (game("1/2-1/2"), row([10, 10])),
        (game("0-1"), row([80, 50])),
    ]
    o = outcomes(pairs)
    assert o["conversion"]["hits"] == 1 and o["conversion"]["total"] == 2
    assert o["throw"]["hits"] == 1 and o["comeback"]["hits"] == 1
    assert o["equal"]["total"] == 1
    assert time_data(pairs)["blitz"]["rates"]["low"]["total"] == 10


def test_buckets_rating_time_and_clock():
    from app.analytics.performance import performance

    g = game("0-1")
    g["headers"].update(WhiteElo="1200", BlackElo="1560", Termination="Time forfeit")
    moves = row([80, 80])
    moves[0].update(chance_after=40, move_number=10, accuracy=47, quality="blunder")
    moves[1].update(
        chance_after=80,
        move_number=20,
        accuracy=93,
        clock_before=100,
        clock_sec=90,
        time_spent_sec=12,
    )
    timed = time_data([(g, moves)])["blitz"]
    assert timed["rates"]["flag"]["hits"] == 1
    assert timed["low_acc"]["value"] == 47 and timed["normal_acc"]["value"] == 93
    assert (
        timed["rates"]["slow"]["total"] == 1
        and timed["seconds"]["clock20"]["value"] == 90
    )
    grouped = performance([(g, moves)])
    for key in ["rating:higher", "color:white", "speed:blitz"]:
        assert grouped[key]["missed"]["hits"] == 1
