from stats_engine import parse_score
from datetime import datetime, timezone
from database import db

MARKETS={'games':('total_games',[18.5,20.5,22.5,24.5,26.5]),'first':('first_set_games',[8.5,9.5,10.5,12.5]),'second':('second_set_games',[8.5,9.5,10.5,12.5]),'sets':('total_sets',[2.5]),'tie':('has_tiebreak',[0.5])}
def candidates(match, histories, n=20, surface=''):
    best=int((match.get('raw_data') or {}).get('best_of') or 0)
    if best not in (3,5): return []
    groups=[]
    for pid in (match['player1_id'],match['player2_id']):
        rows=[r for r in histories.get((match['tour'],str(pid)),[]) if r.get('best_of')==best and (not surface or r.get('surface')==surface) and r['match_date']<match['match_date']][:n]
        groups.append(rows)
    out=[]
    for market,(field,lines) in MARKETS.items():
        for line in lines:
            for direction in ('over','under'):
                values=[[r[field] for r in g if r.get(field) is not None] for g in groups]
                if min(map(len,values))<min(n,8): continue
                rates=[100*sum((v>line) if direction=='over' else (v<line) for v in g)/len(g) for g in values]
                out.append(dict(match_id=match['id'],market=market,line=line,direction=direction,p1=round(rates[0],1),p2=round(rates[1],1),strength=round(min(rates),1),n1=len(values[0]),n2=len(values[1])))
    return out

def load_candidates(n=20,surface=''):
    now=datetime.now(timezone.utc).isoformat()
    matches=db('tennis_matches',{'select':'*','match_date':'gt.'+now,'order':'match_date.asc','limit':500})
    histories={}
    for tour in ('atp','wta'):
        ids=sorted({str(m[k]) for m in matches if m['tour']==tour for k in ('player1_id','player2_id')})
        for i in range(0,len(ids),30):
            offset=0
            while True:
                rows=db('tennis_player_history',{'tour':'eq.'+tour,'player_id':'in.('+','.join(ids[i:i+30])+')','order':'match_date.desc,match_key.asc,player_id.asc','limit':500,'offset':offset})
                for r in rows: histories.setdefault((tour,str(r['player_id'])),[]).append(r)
                if len(rows)<500: break
                offset+=500
    return [dict(c,player1_name=m['player1_name'],player2_name=m['player2_name'],tour=m['tour'],surface=m.get('surface'),tournament=m.get('tournament'),match_date=m['match_date'],api_id=m['api_id'],match_key=(m.get('raw_data') or {}).get('matchKey')) for m in matches for c in candidates(m,histories,n,surface)]
