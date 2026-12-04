import os,time,requests
from database import db
from urllib.parse import quote
HOST='tennis-api-atp-wta-itf.p.rapidapi.com'
class Quota(Exception): pass
def get(path,params):
    if not db('rpc/tennis_reserve_request',rows={}): raise Quota()
    time.sleep(.35)
    r=requests.get('https://'+HOST+'/tennis/v2/'+path,params=params,headers={'x-rapidapi-key':os.environ['RAPIDAPI_KEY'],'x-rapidapi-host':HOST},timeout=30)
    r.raise_for_status(); return r.json()
def upcoming(page): return get('upcoming/matches',{'limit':100,'page':page,'include':'all','autoPost':'false','includeAll':'true','group':'singles'})
def history(name): return get('profile/'+quote(name,safe='')+'/matches-played',{'limit':20,'page':1,'includeAll':'true'})

def results(tour,start,end,page=1):
    return get(f'{tour}/results/{start}/{end}',{'filter':'PlayerGroup:singles','pageSize':500,'pageNo':page})
