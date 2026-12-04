from datetime import datetime,timezone,timedelta
from database import db
from tennis_api import results
from trends import load_candidates,MARKETS
from stats_engine import parse_score

def snapshot():
    rows=sorted(load_candidates(),key=lambda r:-r['strength'])
    chosen={}
    for r in rows:
        if r['strength']>=75: chosen.setdefault(str(r['match_id']),r)
    for r in list(chosen.values())[:10]:
        if db('tennis_v2_tracking',{'match_id':'eq.'+str(r['match_id']),'limit':1}): continue
        if datetime.fromisoformat(r['match_date'].replace('Z','+00:00'))<=datetime.now(timezone.utc): continue
        db('tennis_v2_tracking',rows=dict(match_id=str(r['match_id']),payload=r,status='pending'))

def settle():
    now=datetime.now(timezone.utc).date(); pending=db('tennis_v2_tracking',{'status':'eq.pending','limit':1000})
    for tour in ('atp','wta'):
        data=results(tour,str(now-timedelta(days=2)),str(now))
        if data.get('hasNextPage'): print('Résultats partiels : pagination reportée')
        for m in data.get('data',[]):
            for p in pending:
                r=p['payload']
                if r['tour']!=tour or not (str(m.get('matchId'))==str(r['api_id']) or (r.get('match_key') and r['match_key']==m.get('matchKey'))): continue
                status=m.get('result_type'); score=m.get('result'); s=parse_score(score,int(m.get('best_of') or 3))
                if status=='completed' and s:
                    v=s[MARKETS[r['market']][0]]; won=v>r['line'] if r['direction']=='over' else v<r['line']; outcome='won' if won else 'lost'
                elif status in ('retired','walkover','cancelled','abandoned'): outcome='void'
                else: continue
                db('tennis_v2_tracking',{'on_conflict':'match_id'},dict(match_id=p['match_id'],payload=r,status=outcome,score=score))
