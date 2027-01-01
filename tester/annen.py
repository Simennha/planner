import json,urllib.request as r
U='https://uvzfpmkpmbllqqbctvzh.supabase.co/rest/v1/rpc/gp_';K='sb_publishable_Km0tAFdIlRIyI-mO8ntrCg_RBc4jrGk'
def f(n,**a):
    return json.load(r.urlopen(r.Request(U+n,json.dumps(a).encode(),{'apikey':K,'Content-Type':'application/json'})))
t=f('ny_bruker',navn='Person 2')['token']; k='HBWBW'; print(f('bli_med',token=t,kode=k)); h=f('hent',token=t,kode=k); print(h['me'])
i,d=[(i,d) for i,d in h['tasks'].items() if d['title']=='Metodekapittel'][0]; d.update(who='m1',pos=9)
print(f('lagre',token=t,kode=k,endringer=[{'c':'tasks','id':i,'data':d}])); print(f('slett_bruker',token=t))
