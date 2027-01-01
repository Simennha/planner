# Venner, klynger og invitasjoner i databasen. Ingen nettleser
import psycopg2,json
db=psycopg2.connect(host='/var/tmp',port=5499,user='postgres',dbname='postgres');db.autocommit=True;a=db.cursor()
def r(fn,**k):
    a.execute('set role anon')
    try:a.execute(f"select public.gp_{fn}("+','.join(f'{x} => %s' for x in k)+')',[json.dumps(v) if isinstance(v,(dict,list)) else v for v in k.values()]);return a.fetchone()[0]
    except psycopg2.Error as e:return e.diag.message_primary
    finally:a.execute('reset role')
n=[0];errs=[]
def ok(t,v,i=''):
    n[0]+=1;print('OK  ' if v else 'FEIL',t,'' if v else i)
    if not v:errs.append(t)
ny=lambda n:r('ny_bruker',epost=n+'@x.no',navn=n,passord='langtpassord')['token']
A,B,C=map(ny,['anna','bo','cam'])
r('studie_lagre',token=A,endringer=[{'c':'tre','id':'t1','data':{'kind':'birch','seed':5,'min':50,'at':1798800000000}},{'c':'notat','id':'n1','data':{'t':'Hemmelig','x':'abc'}}])
k=r('vennekode',token=A,ny=False)['kode'];ok('koden er stabil og unik',len(k)==8 and r('vennekode',token=A,ny=False)['kode']==k!=r('vennekode',token=B,ny=False)['kode'])
v=r('venn_legg',token=B,vennekode=(k[:4]+'-'+k[4:]).lower());ok('små bokstaver og strek godtas',v['navn']=='anna');r('venn_legg',token=B,vennekode=k)
d=r('venner',token=B,vis=None);ok('bare minutter, runde og dag',d==[{'id':v['id'],'navn':'anna','dots':[[50,0,'2027-01-01']]}],d)
ok('utenforstående får ingenting',r('venner',token=C,vis=v['id'])==[]);ok('vennskapet er gjensidig',[x['navn'] for x in r('venner',token=A,vis=None)]==['bo'])
ok('egen kode avvises',r('venn_legg',token=A,vennekode=k)=={'feil':'egen_vennekode'})
s=r('vennekode',token=A,ny=True);ok('ny kode, gammel dør',s['kode']!=k and r('venn_legg',token=C,vennekode=k)=={'feil':'ukjent_vennekode'});ok('vennene beholdes ved ny kode',len(r('venner',token=A,vis=None))==1)
r('venn_fjern',token=A,id=r('venner',token=A,vis=None)[0]['id']);ok('fjernes fra begge sider',r('venner',token=B,vis=None)==r('venner',token=A,vis=None)==[])
for _ in range(25):q=r('venn_legg',token=C,vennekode='AAAAAAAA')
ok('gjetting stoppes',q=={'feil':'for_mange'})
a.execute('set role anon')
try:a.execute('select * from gp.venner');ok('tabellen er stengt',False)
except psycopg2.Error:ok('tabellen er stengt',True)
r('studie_lagre',token=A,endringer=[{'c':'tre','id':'t2','data':{'kind':'birch','seed':5,'min':64,'pomo':25,'at':1798800000001}}])
ok('pomodoro lagres, vanlige økter uendret',r('studie',token=A)['tre']['t2']['pomo']==25 and 'pomo' not in r('studie',token=A)['tre']['t1'])
ok('ugyldig runde avvises',r('studie_lagre',token=A,endringer=[{'c':'tre','id':'t3','data':{'kind':'birch','seed':5,'min':64,'pomo':900,'at':1798800000001}}])=='ugyldig')

import datetime as dt
D,E=map(ny,['dag','eva']);kD=r('vennekode',token=D,ny=False)['kode'];idD=r('venn_legg',token=E,vennekode=kD)['id'];idE=r('venner',token=D,vis=None)[0]['id'];idC=None
P=r('nytt_prosjekt',token=D,prosjekt={'title':'Bro','start':'2027-01-04','end':'2027-02-01'},personer=[{'id':'p1','name':'dag','pos':1},{'id':'p2','name':'Eva','pos':2},{'id':'p3','name':'Per','pos':3}],oppgaver=[],passord='langtnok')['code']
solo=r('nytt_prosjekt',token=D,prosjekt={'title':'S','start':'2027-01-04','solo':True},personer=[{'id':'p1','name':'dag','pos':1}],oppgaver=[],passord='')['code']
a.execute("select id from gp.users where name='bo'");idB=str(a.fetchone()[0])
ok('bare venner kan inviteres',r('inviter_prosjekt',token=D,kode=P,venn=idB)=='ikke_venn');ok('bare medlemmer kan invitere',r('inviter_prosjekt',token=E,kode=P,venn=idD)=='ingen_tilgang');ok('ikke til soloprosjekt',r('inviter_prosjekt',token=D,kode=solo,venn=idE)=='ugyldig')
r('inviter_prosjekt',token=D,kode=P,venn=idE);r('inviter_prosjekt',token=D,kode=P,venn=idE);I=r('hjem',token=E)['invitasjoner'];ok('én invitasjon, også om den sendes to ganger',[(x['fra'],x['slag'],x['tittel']) for x in I]==[('dag','prosjekt','Bro')]);ok('ingen tilgang før svar',r('hent',token=E,kode=P)=='ingen_tilgang')
ok('andre kan ikke svare',r('invitasjon_svar',token=C,id=I[0]['id'],ja=True)=={'feil':'invitasjon_borte'});ok('ja gir medlemskap og riktig rolle',r('invitasjon_svar',token=E,id=I[0]['id'],ja=True)=={'code':P} and r('hent',token=E,kode=P)['me']=='p2' and r('hjem',token=E)['invitasjoner']==[])
ok('alt med',r('inviter_prosjekt',token=D,kode=P,venn=idE)=={'feil':'alt_med'})
dg=[(dt.date.today()+dt.timedelta(i)).isoformat() for i in(1,2)];F=r('finn_ny',token=D,kode=None,tittel='Labrapport',dager=dg)['id']
rm=lambda t,f,l:r('inviter_mote',token=t,finn=f,venner=l)
ok('møte: bare eier og bare venner',rm(E,F,[idD])=='bare_eier' and rm(D,F,[idE,idB])=='ikke_venn');ok('møte sendt',rm(D,F,[idE])=={'antall':1});M=r('hjem',token=E)['invitasjoner'][0];ok('møteinvitasjon',(M['slag'],M['tittel'],M['finn'])==('mote','Labrapport',F))
ok('ja åpner møtet, invitasjonen blir stående',r('invitasjon_svar',token=E,id=M['id'],ja=True)=={'finn':F} and len(r('hjem',token=E)['invitasjoner'])==1)
ok('svar teller ikke før tider er lagt inn',r('finn_hent',token=D,finn=F)['svar']==[]);r('finn_svar',token=E,finn=F,tider={dg[0]:'1'*48});ok('borte når tidene er lagt inn',r('hjem',token=E)['invitasjoner']==[])
F2=r('finn_ny',token=D,kode=None,tittel='To',dager=dg)['id'];rm(D,F2,[idE]);r('invitasjon_svar',token=E,id=r('hjem',token=E)['invitasjoner'][0]['id'],ja=False);ok('nei fjerner den',r('hjem',token=E)['invitasjoner']==[])
rm(D,F2,[idE]);r('venn_fjern',token=E,id=idD);ok('slutt på vennskap fjerner invitasjoner',r('hjem',token=E)['invitasjoner']==[])
# Den lederen har fjernet, kommer ikke inn bakveien
r('venn_legg',token=E,vennekode=kD);r('medlem',token=D,kode=P,bruker=idE,handling='fjern');ok('fjernet medlem kan ikke inviteres',r('inviter_prosjekt',token=D,kode=P,venn=idE)=={'feil':'sperret_venn'},r('inviter_prosjekt',token=D,kode=P,venn=idE));r('medlem',token=D,kode=P,bruker=idE,handling='slipp_inn');ok('sluppet inn igjen kan inviteres',r('inviter_prosjekt',token=D,kode=P,venn=idE)=={'ok':True})
# Prikker uten treslag, mange venner og egne data
ok('prikk uten treslag',isinstance(r('studie_lagre',token=A,endringer=[{'c':'tre','id':'t9','data':{'min':25,'at':1798800000000}}]),dict));ok('ugyldig lengde avvises',r('studie_lagre',token=A,endringer=[{'c':'tre','id':'t8','data':{'min':0,'at':1798800000000}}])=='ugyldig')
F_=[ny(f'venn{i}') for i in range(10)]
for i,t in enumerate(F_):
    r('venn_legg',token=t,vennekode=kD);r('studie_lagre',token=t,endringer=[{'c':'tre','id':'t1','data':{'min':25,'at':1798800000000+i*1000}}])
V=r('venner',token=D,vis=None);ok('de åtte siste har klynge',len(V)==11 and [('dots' in x) for x in V]==[True]*8+[False]*3 and V[0]['navn']=='venn9',[(x['navn'],'dots' in x) for x in V]);ok('den som åpnes, får klynge','dots' in [x for x in r('venner',token=D,vis=V[-1]['id']) if x['id']==V[-1]['id']][0])
ok('vennene er med i egne data','venn9' in r('mine_data',token=D)['venner'] and 'vennekode' in r('mine_data',token=D)['bruker'])
a.execute('reset role');a.execute("delete from gp.users where name='dag'");ok('slettet bruker forsvinner hos vennene',r('venner',token=F_[0],vis=None)==[] and r('hjem',token=E)['invitasjoner']==[])
print(n[0],'sjekker. FEIL:',errs)
