from flask import Flask,jsonify,request
from flask_cors import CORS
from datetime import datetime,timezone
from database import db
from stats_engine import summarize
app=Flask(__name__); CORS(app)
@app.get('/health')
def health(): return {'ok':True}
@app.get('/api/matches')
def matches():
    rows=db('tennis_matches',{'select':'id,tour,tournament,surface,match_date,player1_id,player2_id,player1_name,player2_name,player1_odds,player2_odds,updated_at','match_date':'gte.'+datetime.now(timezone.utc).isoformat(),'order':'match_date.asc','limit':500}); return jsonify(rows)
@app.get('/api/player')
def player():
    tour=request.args.get('tour','atp'); pid=request.args.get('id',''); n=int(request.args.get('n',20)) if request.args.get('n','20') in ('5','10','20') else 20
    if tour not in ('atp','wta') or not pid.isdigit(): return {'error':'Paramètres invalides'},400
    params={'tour':'eq.'+tour,'player_id':'eq.'+pid,'order':'match_date.desc','limit':20,'select':'opponent_name,match_date,tournament,surface,score,won,total_games,first_set_games,second_set_games,total_sets,first_set_won,has_tiebreak,aces,double_faults'}
    if request.args.get('surface'): params['surface']='eq.'+request.args['surface']
    rows=db('tennis_player_history',params); return jsonify(stats=summarize(rows,n),history=rows[:n])

@app.get('/api/trends')
def trends():
    from trends import load_candidates
    n=request.args.get('n','20'); n=int(n) if n in ('5','10','20') else 20
    return jsonify(load_candidates(n,request.args.get('surface','')))
@app.get('/api/tracking')
def tracking():
    return jsonify(db('tennis_v2_tracking',{'order':'created_at.desc','limit':500}))
