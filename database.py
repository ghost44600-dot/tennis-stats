import os, requests

def db(table, params=None, rows=None):
    url=os.environ['SUPABASE_URL'].rstrip('/')+'/rest/v1/'+table
    key=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    headers={'apikey':key,'Authorization':'Bearer '+key,'Prefer':'resolution=merge-duplicates,return=representation'}
    r=requests.request('POST' if rows is not None else 'GET',url,headers=headers,params=params,json=rows,timeout=30)
    r.raise_for_status(); return r.json()
