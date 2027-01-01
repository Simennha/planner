# Regler i databasen som ikke trenger nettleser
import psycopg2,json,sys
db=psycopg2.connect(host='/var/tmp',port=5499,user='postgres',dbname='postgres'); db.autocommit=True; c=db.cursor(); errs=[]; n=[0]
def ok(t,v,i=''):
    n[0]+=1; print('OK  ' if v else 'FEIL',t,'' if v else i)
    if not v: errs.append(t)
def rpc(fn,**a):
    c.execute('set role anon')
    try: c.execute(f"select public.gp_{fn}("+','.join(f'{k} => %s' for k in a)+')',[json.dumps(v) if isinstance(v,(dict,list)) else v for v in a.values()]); return c.fetchone()[0]
    except psycopg2.Error as e: return {'feil':e.diag.message_primary}
    finally: c.execute('reset role')
def q(s,*a): c.execute(s,a); return c.fetchall() if c.description else None
def ny(navn): return rpc('ny_bruker',epost=navn.lower()+'@example.com',navn=navn,passord='kaffekopp9')['token']
T=lambda who,title='Oppgave',**k:{'title':title,'who':who,'days':3,'pos':1,'done':False,'deps':[],'sjekk':[],**k}
def plan(tok,folk=('Kari','Ola','Siri'),opp=()): return rpc('nytt_prosjekt',token=tok,prosjekt={'title':'Bru','start':'2027-01-04','end':'2027-02-01'},personer=[{'id':f'p{i+1}','name':x,'pos':i+1} for i,x in enumerate(folk)],oppgaver=list(opp),passord='hemmelig')['code']
def lagre(tok,k,cc,i,d,fra=None): return rpc('lagre',token=tok,kode=k,endringer=[{'c':cc,'id':i,'data':d,**({'fra':fra} if fra else {})}])
hent=lambda t,k: rpc('hent',token=t,kode=k)
kari,ola,siri=ny('Kari'),ny('Ola'),ny('Siri')
# Forlate: gjestene er igjen, prosjektet kan hentes tilbake
k=plan(kari); g=rpc('gjestelenke',token=kari,kode=k,ny=False); l=g.get('lenke') if isinstance(g,dict) else g; gj=rpc('gjest_inn',lenke=l,person='p2',navn='Ola')
rpc('forlat',token=kari,kode=k); ok('prosjektet ligger i papirkurven',q('select slettet is not null from gp.plans where code=%s',k)==[(True,)],q('select * from gp.plans'))
ok('den som forlot, ser det',[x['code'] for x in rpc('hjem',token=kari)['slettede']]==[k],rpc('hjem',token=kari).get('slettede')); ok('andre kan ikke hente det',rpc('gjenopprett_prosjekt',token=siri,kode=k).get('feil')=='ingen_tilgang')
ok('hentes tilbake',rpc('gjenopprett_prosjekt',token=kari,kode=k).get('code')==k and hent(kari,k)['me']=='p1' and hent(kari,k)['owner'],hent(kari,k)); ok('gjesten er fortsatt med',hent(gj['token'],k).get('me')=='p2',hent(gj['token'],k))
# Møter
m={'title':'Oppstart','at':'2027-01-05T10:15','mins':60,'notes':'Referat'}
rpc('bli_med',token=ola,kode=k,passord='hemmelig'); rpc('jeg_er',token=ola,kode=k,person='p3')
lagre(kari,k,'meetings','m1',m); ok('andre kan ikke slette møtet',lagre(ola,k,'meetings','m1',None).get('feil')=='bare_mote'); ok('gjester kan ikke slette møtet',lagre(gj['token'],k,'meetings','m1',None).get('feil')=='bare_mote'); ok('andre kan skrive i referatet','rev' in lagre(ola,k,'meetings','m1',{'notes':'Mer','notes0':'Referat'}))
lagre(ola,k,'meetings','m2',m); ok('den som laget møtet, kan slette det','rev' in lagre(ola,k,'meetings','m2',None)); kv=[x for x in rpc('historikk',token=ola,kode=k,eldre=None)['kurv']]; ok('møtet ligger i papirkurven',[x['title'] for x in kv]==['Oppstart'],kv); rpc('gjenopprett_oppgave',token=ola,kode=k,id=kv[0]['id']); ok('møtet er tilbake med referat',hent(ola,k)['meetings']['m2']['notes']=='Referat')
q("update gp.meetings set data=data-'av' where id='m2'"); ok('gamle møter: bare lederen',lagre(ola,k,'meetings','m2',None).get('feil')=='bare_mote' and 'rev' in lagre(kari,k,'meetings','m2',None))
# Passord og sperre
ok('kort prosjektpassord avvises',rpc('sett_passord',token=kari,kode=k,passord='kort').get('feil')=='svakt_passord'); q("update gp.plans set pass_hash=extensions.crypt('x',extensions.gen_salt('bf',4)) where code=%s",k); ok('gammelt kort passord virker',rpc('bli_med',token=siri,kode=k,passord='x').get('code')==k)
sid=q("select id from gp.users where email='siri@example.com'")[0][0]; rpc('medlem',token=kari,kode=k,bruker=sid,handling='fjern'); ok('fjernet medlem slipper ikke inn',rpc('bli_med',token=siri,kode=k,passord='x').get('feil')=='sperret'); l=rpc('gjestelenke',token=kari,kode=k,ny=True); l=l.get('lenke') if isinstance(l,dict) else l; ok('heller ikke med lenke',rpc('bli_med_lenke',token=siri,lenke=l).get('feil')=='sperret')
ok('lederen ser hvem',[x['name'] for x in hent(kari,k)['sperret']]==['Siri'] and hent(ola,k)['sperret']==[]); rpc('medlem',token=kari,kode=k,bruker=sid,handling='slipp_inn'); ok('sluppet inn igjen',rpc('bli_med',token=siri,kode=k,passord='x').get('code')==k)
# Innlogging
q("update gp.tokens set brukt=current_date-80"); rpc('hjem',token=kari); ok('bruk fornyer innloggingen',q("select count(*) from gp.tokens where brukt=current_date")==[(1,)]); q("update gp.tokens set brukt=current_date-91 where usr=%s",sid); ok('utløper etter 90 dager',rpc('hjem',token=siri).get('feil')=='ingen_bruker'); q('select gp.rydd()'); ok('gamle nøkler ryddes',q('select count(*) from gp.tokens where usr=%s',sid)==[(0,)])
siri=rpc('logg_inn',epost='siri@example.com',passord='kaffekopp9')['token']
for i in range(10): r=rpc('slett_bruker',token=siri,passord='feil')
ok('ti feil passord stopper',r=={'feil':'feil_passord'} and rpc('slett_bruker',token=siri,passord='kaffekopp9')=={'feil':'for_mange'})
ok('gjest kan slette seg uten passord',rpc('slett_bruker',token=gj['token'],passord='')=={'ok':True})
# Ring
lagre(kari,k,'tasks','a',T('p1')); lagre(kari,k,'tasks','b',T('p1',deps=['a'])); lagre(kari,k,'tasks','c',T('p1',deps=['b'])); ok('ring avvises',lagre(kari,k,'tasks','a',T('p1',deps=['c'])).get('feil')=='ring'); ok('seg selv avvises',lagre(kari,k,'tasks','a',T('p1',deps=['a'])).get('feil')=='ring')
q("update gp.tasks set data=jsonb_set(data,'{deps}','[\"c\"]') where id='a'"); ok('gammel ring kan fortsatt endres','rev' in lagre(kari,k,'tasks','a',T('p1','Nytt navn',deps=['c'])))
ok('ring i nytt prosjekt avvises',rpc('nytt_prosjekt',token=kari,prosjekt={'title':'X','start':'2027-01-04'},personer=[{'id':'p1','name':'Kari','pos':1}],oppgaver=[{'id':'a',**T('p1',deps=['b'])},{'id':'b',**T('p1',deps=['a'])}],passord='hemmelig').get('feil')=='ring')
# Kryss
lagre(kari,k,'tasks','s',T('p1',sjekk=[{'t':'Les','ok':False},{'t':'Les','ok':False}])); S=lambda:hent(kari,k)['tasks']['s']['sjekk']; s=S(); ok('hvert gjøremål har egen id',s[0]['id']!=s[1]['id']); rpc('kryss',token=kari,kode=k,oppgave='s',gjoremal=s[1]['id'],ok=True,dato='2027-01-05'); ok('bare ett krysses av',[x['ok'] for x in S()]==[False,True],S()); rpc('kryss',token=kari,kode=k,oppgave='s',gjoremal='Les',ok=True,dato='2027-01-05'); ok('gammel fane krysser det neste',[x['ok'] for x in S()]==[True,True] and hent(kari,k)['tasks']['s']['done'])
# Fletting
lagre(kari,k,'tasks','f',T('p1','Rapport',sjekk=[{'id':'a1','t':'A','ok':False},{'id':'b1','t':'B','ok':False}])); b=hent(kari,k)['tasks']['f']
lagre(kari,k,'tasks','f',{**b,'title':'Sluttrapport','sjekk':[{'id':'a1','t':'A','ok':True},b['sjekk'][1],{'id':'c1','t':'C','ok':False}]},b); r=lagre(kari,k,'tasks','f',{**b,'days':7,'sjekk':[b['sjekk'][0],{'id':'b1','t':'B','ok':True}]},b); x=hent(kari,k)['tasks']['f']
ok('ulike felt flettes',x['title']=='Sluttrapport' and x['days']==7 and r['krasj']=={},(x,r)); ok('gjøremål flettes',[(y['t'],y['ok']) for y in x['sjekk']]==[('A',True),('B',True),('C',False)],x['sjekk'])
r=lagre(kari,k,'tasks','f',{**b,'title':'Annet'},b); ok('samme felt: siste vinner, og det sies fra',r['krasj']=={'f':['title']} and hent(kari,k)['tasks']['f']['title']=='Annet',r); ok('uten grunnlag som før','rev' in lagre(kari,k,'tasks','f',T('p1','Gammel fane')) and hent(kari,k)['tasks']['f']['title']=='Gammel fane')
print(n[0],'sjekker. FEIL:',errs); sys.exit(bool(errs))
