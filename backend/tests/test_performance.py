from app.analytics.performance import outcomes, time_data
from app.services.pgn_parser import PGNParser
from test_import import pgn

def game(result):
    return PGNParser.parse_pgn_text(pgn(result=result,extra='[TimeControl "180+2"]\n'))[0]

def row(vals):
    return [dict(chance_before=x,quality="good",move_number=i+1,clock_before=12,clock_sec=11,time_spent_sec=3) for i,x in enumerate(vals)]

def test_two_decisions_and_once_per_game():
    pairs=[(game('1-0'),row([80,80,80,80])),(game('0-1'),row([80,80])),
           (game('1/2-1/2'),row([10,10])),(game('0-1'),row([80,50]))]
    o=outcomes(pairs)
    assert o["conversion"]["hits"]==1 and o["conversion"]["total"]==2
    assert o["throw"]["hits"]==1 and o["comeback"]["hits"]==1
    assert o["equal"]["total"]==1
    assert time_data(pairs)['blitz']['rates']['low']['total']==10
