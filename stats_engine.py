import re

def parse_score(score, best=3):
    if not score or not re.fullmatch(r'\s*\d+-\d+(?:\(\d+\))?(?:\s+\d+-\d+(?:\(\d+\))?)*\s*',score): return None
    sets=[tuple(map(int,x)) for x in re.findall(r'(\d+)-(\d+)',score)]
    if any(not (max(a,b)==6 and min(a,b)<=4 or max(a,b)==7 and min(a,b) in (5,6)) for a,b in sets): return None
    w=sum(a>b for a,b in sets); l=len(sets)-w
    if max(w,l)!=best//2+1 or min(w,l)>=best//2+1: return None
    return {'total_games':sum(a+b for a,b in sets),'first_set_games':sum(sets[0]),'second_set_games':sum(sets[1]),'total_sets':len(sets),'has_tiebreak':any({a,b}=={6,7} for a,b in sets),'first_set_won':sets[0][0]>sets[0][1],'won':w>l}
def summarize(rows,n=20):
    rows=rows[:n]; out={'n':len(rows)}
    for key in ['total_games','first_set_games','second_set_games','total_sets','aces','double_faults']:
        v=[r[key] for r in rows if r.get(key) is not None]; out[key]=round(sum(v)/len(v),1) if v else None
    for label,fn in [('wins',lambda r:r.get('won')),('tiebreak',lambda r:r.get('has_tiebreak')),('over_22_5',lambda r:r['total_games']>22.5),('three_sets',lambda r:r['total_sets']==3)]:
        v=[fn(r) for r in rows]; v=[x for x in v if x is not None]; out[label]=round(100*sum(v)/len(v)) if v else None
    return out
