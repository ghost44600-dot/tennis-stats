from datetime import datetime,timezone,timedelta
from database import db
from tennis_api import upcoming,history,Quota
from stats_engine import parse_score
import requests

def up(table,rows,keys):
    if rows: db(table,{'on_conflict':keys},rows)
def run():
    from tracking import settle, snapshot
    settle()
    players={}; now=datetime.now(timezone.utc)
    for page in range(1,6):
        data=upcoming(page); matches=[]
        for m in data['matches']:
            a,b=m.get('player1') or {},m.get('player2') or {}; tour=m.get('type'); t=m.get('tournament') or {}; odds=m.get('preMatchOdds') or {}
            if not tour or not a.get('id') or not b.get('id'): continue
            for p in (a,b):
                k=(tour,str(p['id'])); players[k]={'tour':tour,'api_id':k[1],'name':p['name'],'country':p.get('countryAcr'),'raw_data':p,'updated_at':now.isoformat()}
            matches.append(dict(api_id=str(m['matchId']),tour=tour,tournament=t.get('name'),tournament_id=str(t.get('id')),surface=m.get('court'),match_date=m.get('date'),player1_id=str(a['id']),player2_id=str(b['id']),player1_name=a['name'],player2_name=b['name'],player1_odds=odds.get('player1'),player2_odds=odds.get('player2'),status=m.get('startTimeStatus') or 'scheduled',raw_data=m,updated_at=now.isoformat()))
        up('tennis_matches',matches,'tour,api_id')
        if not data.get('hasNextPage'): break
    up('tennis_players',list(players.values()),'tour,api_id')
    snapshot()
    for (tour,pid),p in players.items():
        recent=db('tennis_player_history',{'tour':'eq.'+tour,'player_id':'eq.'+pid,'updated_at':'gte.'+(now-timedelta(hours=24)).isoformat(),'limit':1})
        if recent: continue
        usage=db('tennis_api_usage',{'usage_date':'eq.'+now.date().isoformat(),'select':'request_count'})
        if usage and usage[0]['request_count']>=29: break
        try:
            data=history(p['name'])
        except Quota: break
        except requests.HTTPError as e:
            if e.response.status_code in (400,404): continue
            raise
        rows=[]
        for m in data.get('singles',[]):
            a,b=m.get('player1') or {},m.get('player2') or {}; first=str(a.get('id'))==pid
            if not first and str(b.get('id'))!=pid: continue
            best=int(m.get('best_of') or 3); score=m.get('result'); s=parse_score(score,best)
            if not s or not m.get('matchKey'): continue
            if not first: s['won']=not s['won']; s['first_set_won']=not s['first_set_won']
            own,opp=(a,b) if first else (b,a); st=own.get('stats') or {}; t=m.get('tournament') or {}; court=m.get('court') or {}; surface=court.get('name') if isinstance(court,dict) else court
            rows.append(dict(player_id=pid,tour=tour,match_key=m['matchKey'],opponent_id=str(opp.get('id')),opponent_name=opp.get('name'),match_date=m.get('date'),tournament=t.get('name'),surface=surface,score=score,aces=st.get('aces'),double_faults=st.get('doubleFaults'),best_of=best,raw_data=m,updated_at=now.isoformat(),**s))
        up('tennis_player_history',rows,'tour,player_id,match_key')
    snapshot()
if __name__=='__main__':
    try: run()
    except Quota: print('Quota quotidien atteint, arrêt normal.')
