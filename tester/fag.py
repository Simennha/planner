# Prøver hele appen mot en lokal kopi av databasen
from playwright.sync_api import sync_playwright
import urllib.error,json,glob,re,psycopg2,sys
import threading,http.server,subprocess,os,urllib.request,time
db=psycopg2.connect(host='/var/tmp',port=5499,user='postgres',dbname='postgres'); db.autocommit=True
c=db.cursor(); c.execute('truncate gp.users,gp.plans,gp.attempts cascade'); c.execute('set role anon')
def rpc(fn,a):
    try:
        c.execute(f"select public.{fn}("+','.join(f'{k} => %s' for k in a)+')',[json.dumps(v) if isinstance(v,(dict,list)) else v for v in a.values()]); return 200,c.fetchone()[0]
    except psycopg2.Error as e: return 400,{'message':e.diag.message_primary}
lk=psycopg2.connect(host='/var/tmp',port=5499,user='postgres',dbname='postgres'); lk.autocommit=True; lc=lk.cursor(); lc.execute('set role service_role')
class T(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        a=json.loads(self.rfile.read(int(self.headers['content-length'])))
        try: lc.execute('select public.gp_intern_kode(%(slag)s,%(epost)s,%(token)s,%(ip)s)',a); st,j=200,lc.fetchone()[0]
        except psycopg2.Error as e: st,j=400,{'message':e.diag.message_primary}
        self.send_response(st); self.end_headers(); self.wfile.write(json.dumps(j).encode())
threading.Thread(target=http.server.HTTPServer(('127.0.0.1',5601),T).serve_forever,daemon=True).start()
open('/tmp/post.jsonl','w').close(); node=subprocess.Popen(['node','--experimental-strip-types','--no-warnings','../db/deno.mjs']); time.sleep(1.2)
def fn(m,b=None):
    try: r=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5602/',b and b.encode(),method=m)); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
def brev(): return [json.loads(l) for l in open('/tmp/post.jsonl')]
KALS={}
def hent(a):
    try:
        lc.execute('select public.gp_kal_start(%s,%s,%s)',(a.get('token'),a.get('lenke'),a.get('id'))); s=lc.fetchone()[0]
        if not s.get('lenke'): return 200,{'ok':True}
        t=KALS.get(s['lenke'])
        if not t: return 400,{'message':'kalender_avvist'}
        k=json.loads(subprocess.run(['node','--experimental-strip-types','--no-warnings','-e',"import(process.cwd()+'/../db/hent.ts').then(m=>{let t='';process.stdin.on('data',d=>t+=d).on('end',()=>console.log(JSON.stringify(m.les(t))))})"],input=t,capture_output=True,text=True).stdout)
        lc.execute('select public.gp_kal_lagre(%s,%s,%s,%s,%s,null)',(s['usr'],s['lenke'],k['navn'],json.dumps(k['opptatt']),json.dumps(k['frister']))); return 200,{'ok':True,'opptatt':len(k['opptatt']),'frister':len(k['frister'])}
    except psycopg2.Error as e: return 400,{'message':e.diag.message_primary}
errs=[];url='https://gruppeplan.test/'
UTE=[False]
def serve(r):
    if UTE[0] and 'supabase' in r.request.url: r.abort(); return
    u=r.request.url.split('#')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript'),url+'katex.js':('katex.js','text/javascript'),url+'fokus.js':('fokus.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif '/rpc/' in u:
        st,j=rpc(u.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/hent' in u: st,j=hent(json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/epost' in u: st,b=fn(r.request.method,r.request.post_data); r.fulfill(status=st,body=b.decode(),content_type='application/json')
    elif '/skrift/' in u: r.fulfill(body=open('skrift/'+u.split('/')[-1],'rb').read(),content_type='font/woff2')
    elif 'fonts.googleapis' in u: r.fulfill(body=''.join(f"@font-face{{font-family:'{n}';font-weight:{v};src:url(https://fonts.gstatic.com/{k}-latin-{v}-normal.woff2)}}" for n,k,v in(('Barlow','barlow',400),('Barlow','barlow',500),('Barlow','barlow',600),('Barlow','barlow',700),('Barlow Semi Condensed','barlow-semi-condensed',600))),content_type='text/css')
    elif 'gstatic' in u: r.fulfill(body=open('/tmp/lf/b/'+u.split('/')[-1],'rb').read(),content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    else: r.abort()
n=[0]
def ok(t,v,info=''):
    n[0]+=1; print('OK  ' if v else 'FEIL',t,info if not v else '')
    if not v: errs.append(t)

def bev(t,uid,dt,extra=''): return f'BEGIN:VEVENT\r\nDTSTAMP:20261201T000000Z\r\nUID:{uid}\r\n{dt}\r\nSUMMARY:{t}\r\n{extra}END:VEVENT\r\n'
with sync_playwright() as pw:
    x=glob.glob('/opt/pw-browsers/chromium-*/*/chrome'); b=pw.chromium.launch(executable_path=x[0] if x else '/usr/bin/google-chrome')
    def ny(u=url,**k):
        k=k or dict(viewport={'width':1280,'height':900}); q=b.new_context(accept_downloads=True,timezone_id='Europe/Oslo',**k); q.route('**/*',serve); q.grant_permissions(['clipboard-read','clipboard-write']); p=q.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(u); return p
    MOB=dict(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    def reg(p,e,navn,pw='langtpassord'): p.fill('#r-u',e); p.fill('#r-n',navn); p.fill('#r-p',pw); p.click('#r-ok')
    hjem=lambda p:p.wait_for_selector('#mine:not([hidden])',timeout=9000); w=lambda p,t=350:p.wait_for_timeout(t)
    fan=lambda p,f:(p.click(f'#fane [data-f="{f}"]'),w(p,120)); faner=lambda p:p.locator('#fane button').all_inner_texts()
    akt=lambda y:(y.evaluate("document.dispatchEvent(new Event('visibilitychange'))"),w(y,500))
    radU="Object.fromEntries([...new Set([...document.querySelectorAll('#uker .un:not(.uh)')].map(x=>x.textContent))].map(n=>[n+([...document.querySelectorAll('#uker .un.eg')].some(x=>x.textContent===n)?' (du)':''),[...new Set([...document.querySelectorAll('#uker .un:not(.uh)')].filter(x=>x.textContent===n).flatMap(x=>[...x.nextElementSibling.querySelectorAll('.ub')].map(b=>b.getAttribute('aria-label').split(', ')[0])))]]))"
    rad=lambda p:p.evaluate(radU) if p.is_visible('#uker') else p.evaluate("Object.fromEntries([...document.querySelectorAll('#rows .who')].map(w=>[w.querySelector('b').textContent,[...document.querySelectorAll('#bls .bl')].filter(b=>Math.abs(parseFloat(b.style.top)-parseFloat(w.style.top)-28)<3).sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left)).map(b=>b.querySelector('b').textContent)]))")
    bred=lambda p:p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    def fil(p,t,n='plan.csv'): p.set_input_files('#i-f',{'name':n,'mimeType':'text/csv','buffer':t.encode()}); w(p,250)
    def opp(p,pw='gruppe12',navn=None):
        p.click('#np-k'); 
        if navn: p.fill('#np-t',navn)
        if pw and not p.is_visible('#np-p'): p.click('#type [data-s="0"]')
        if pw: p.fill('#np-p',pw)
        p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)


    import os,datetime as dt
    os.makedirs('/tmp/fag',exist_ok=True); ta=lambda p,n,f=False:(w(p,500),p.screenshot(path='/tmp/fag/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def q(s,*a): lc.execute('reset role'); lc.execute(s,a); x=lc.fetchall(); lc.execute('set role service_role'); return x
    rader=lambda k:[r[0] for r in q('select data from gp.studie where slag=%s order by id',k)]
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="1"]'); w(p); fil(p,f"#prosjekt;TMA4100 øvinger\n#start;{iso(0)}\n#frist;{iso(9)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n1;Øving 4;Kari;4;;;\n"); opp(p,None); w(p,600); p.click('#hjem'); hjem(p); w(p,500)
    p.fill('#idag-t','Les TMA4100 kap. 3 fredag'); p.keyboard.press('Enter'); w(p,400); ok('startsiden er uendret uten kort','repetere' not in p.inner_text('#idag-s'))
    p.click('#meny [data-n="fag"]'); p.wait_for_selector('#fag:not([hidden])'); w(p,500); ok('overskrift',p.inner_text('#title')=='Fag og notater'); ok('valgt i menyen',p.locator('#meny [data-n="fag"]').get_attribute('aria-current')=='page'); ta(p,'tom')
    p.click('#sm-f [data-fny]'); p.fill('#fg-ni','TMA4100 Matematikk 1'); p.keyboard.press('Enter'); w(p,600); ok('faget er valgt',p.locator('#sm-f [aria-current]').inner_text()=='TMA4100',p.inner_text('#sm-f')); t=p.inner_text('#fg-ol'); ok('oppgaver og gjøremål kjennes igjen','Øving 4' in t and 'Les TMA4100 kap. 3' in t,t)
    p.fill('#fg-nt','Grenseverdier'); p.keyboard.press('Enter'); w(p,300); ok('klar til å skrive',p.evaluate("document.activeElement.id")=='nt-x')
    X="## Definisjon\nHer er $\\varepsilon > 0$ og **viktig** <script>alert(1)</script>\n\n$$\\int_0^1 x^2\\,dx = \\frac{1}{3}$$\n\n- en\n- to\n\n| Form | Metode |\n|---|---|\n| $0/0$ | L'Hôpital |\n\n```\nx = 1 < 2\n```\nPris 5 $ og 10 $ er ikke matte"
    p.fill('#nt-x',X); w(p,1800); d=rader('notat')[0]; ok('lagret av seg selv',d['x']==X and d['t']=='Grenseverdier' and p.inner_text('#nt-s')=='Lagret',(d,p.inner_text('#nt-s')))
    p.click('#nt-r'); w(p,900); h=p.inner_html('#nt-v'); ok('formler, tabell, kode',h.count('<math')==3 and '<table>' in h and '<h4>' in h and '<pre>x = 1' in h and '<li>en</li>' in h,h[:900]); ok('ingen html slipper inn','<script' not in h and 'alert(1)' in p.inner_text('#nt-v')); ok('dollartegn i tekst','Pris 5 $ og 10 $' in p.inner_text('#nt-v')); ok('bredden',bred(p)); ta(p,'notat')
    p.reload(); w(p,1200); ok('notatet har egen lenke',p.inner_text('#nt-h')=='Grenseverdier',p.url)
    # kort
    p.click('#nt-kk'); p.click('#nt-kp'); w(p,200); c_=p.evaluate("navigator.clipboard.readText()"); ok('bestillingen',c_.startswith('Lag 5 til 10') and X in c_ and 'S: ' in c_,c_[:200]); p.fill('#nt-kt','tull'); p.click('#nt-kl'); ok('feil svar sier fra','Fant ingen kort' in p.inner_text('#nt-ke'))
    p.fill('#nt-kt','```\nS: Hva er $a$?\nV: En konstant\nover to linjer\n\n**Q:** To?\n**A:** Svar to\n```'); ta(p,'lagkort'); p.click('#nt-kl'); w(p,900); K=rader('kort'); ok('to kort',len(K)==2 and any('to linjer' in k['v'] for k in K),K)
    p.click('#hjem'); hjem(p); w(p,600); ok('startsiden sier fra','2 kort å repetere' in p.inner_text('#idag-h'),p.inner_text('#idag-h')); ta(p,'hjem',True)
    p.click('#idag-h [data-rep]'); p.wait_for_selector('#rp:not([hidden])'); w(p,600); p.keyboard.press('Space'); w(p,150); ta(p,'repetisjon'); ok('svaret vises',p.locator('#rp [data-kan]').count()==2); p.keyboard.press('2'); w(p,200); ok('ett igjen','Siste kort' in p.inner_text('#rp'),p.inner_text('#rp'))
    p.keyboard.press('Control+z'); w(p,200); ok('angre gir kortet tilbake','2 kort igjen' in p.inner_text('#rp') and p.locator('#rp [data-kan]').count()==2,p.inner_text('#rp')); p.click('#rp [data-kan="1"]'); w(p,150); p.keyboard.press('Space'); p.keyboard.press('1'); w(p,800); ok('ferdig','Ferdig for i dag' in p.inner_text('#rp')); ok('begge kommer i morgen',{(k['b'],k['d']) for k in rader('kort')}=={(1,iso(1)),(0,iso(1))},rader('kort')); p.click('#rp [data-slutt]'); w(p,200)
    # klar for flere: kom i gang, egne data, passord ved viktige endringer, meldinger, statistikk
    z=ny(); ok('hint om passord',z.is_visible('#r-ph')); reg(z,'ny@example.com','Nils','Passord123'); w(z,500); ok('vanlig passord avvises','lett å gjette' in z.inner_text('#r-e'),z.inner_text('#r-e')); z.fill('#r-p','langtpassord'); z.click('#r-ok'); hjem(z); w(z,900); ok('kom i gang',z.is_visible('#start') and z.locator('#start-l li').count()==3); ta(z,'start',True); z.click('[data-st="kal"]'); w(z,500); ok('til kalenderen',z.is_visible('#kl-h ol')); ta(z,'profil',True)
    with z.expect_download() as dl: z.click('#u-ned')
    j=json.load(open(dl.value.path())); ok('egne data',j['bruker']['email']=='ny@example.com' and 'pass_hash' not in j['bruker'],list(j)); z.fill('#u-p','etheltnytt'); z.click('#u-pb'); z.fill('#pd-p','feilpassord'); z.click('#pd-ok'); w(z,500); ok('feil passord stopper','Feil passord' in z.inner_text('#u-s'),z.inner_text('#u-s')); ok('ikke admin',z.is_hidden('#meny-s') and rpc('gp_statistikk',{'token':json.loads(z.evaluate("localStorage.getItem('gp-bruker')"))['token']})[0]==400)
    z.click('#deg [data-melding]'); z.fill('#ml-t','Kalenderen virker ikke'); z.click('#ml-f .p'); w(z,500); ok('meldingen er lagret',q('select tekst from gp.meldinger')==[('Kalenderen virker ikke',)]); lc.execute('reset role'); lc.execute("update gp.users set admin=true where email='ny@example.com'; insert into gp.statistikk select current_date-i, gp.tell()||jsonb_build_object('uke',(60-i)*2+(i%7),'brukere',200-i*2,'dag',40-(i%7)*4) from generate_series(1,45) i"); lc.execute('set role service_role'); z.reload(); w(z,1200); z.evaluate("location.hash='#statistikk'"); w(z,1200); ok('statistikk',z.locator('#st-g figure').count()==8 and 'Kalenderen virker ikke' in z.inner_text('#st-m'),z.inner_text('#statist')); ta(z,'statistikk',True); ok('bredden statistikk',bred(z)); z.keyboard.press('Tab'); z.evaluate("location.hash='#profil'"); w(z,500); z.click('#u-x'); w(z,200); ta(z,'slett'); z.fill('#pd-p','langtpassord'); z.click('#pd-ok'); w(z,900); ok('brukeren er slettet',z.is_visible('#inn') and q("select count(*) from gp.users where email='ny@example.com'")[0][0]==0); ta(z,'inn',True); z.context.close()
    # fokus: treet vokser, og skogen er for hver bruker
    trær=lambda: q('select t.data,u.name from gp.studie t join gp.users u on u.id=t.usr where slag=%s','tre')
    frem=lambda p,m:(p.evaluate("(m)=>{const o=JSON.parse(localStorage['gp-c-okt']);o.t-=m*6e4;localStorage['gp-c-okt']=JSON.stringify(o)}",m),w(p,100))
    p.click('#fg-f [data-fk="25"]'); p.wait_for_selector('#ok-t'); w(p,2300); ok('klokka går',p.inner_text('#ok-t').startswith('24:5'),p.inner_text('#ok-t')); ta(p,'fokusmeny'); mb=p.evaluate("(()=>{const m=document.getElementById('meny');return [m.scrollWidth-m.clientWidth,m.scrollLeft,[...m.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>m.getBoundingClientRect().right+1).map(e=>e.tagName+'#'+e.id+'.'+e.className)]})()"); ok('menyen ruller ikke sidelengs',mb[0]<=0 and mb[1]==0,mb)
    p.add_init_script("if(sessionStorage.hopp){const o=JSON.parse(localStorage['gp-c-okt']);o.t-=+sessionStorage.hopp*6e4;localStorage['gp-c-okt']=JSON.stringify(o);sessionStorage.removeItem('hopp')}")
    hopp=lambda p,m:(p.evaluate("(m)=>{sessionStorage.hopp=m}",m),p.reload(),w(p,1500))
    hopp(p,12); ok('klokka går videre når siden er lukket',p.inner_text('#ok-t')[:2] in('12','13'),p.inner_text('#ok-t')); p.click('#fg-f [data-fk="side"]'); w(p,2500); ok('ikke to klokker på siden',not p.is_visible('#fg-f')); ok('egen side',p.inner_text('#title')=='Fokus' and p.is_visible('#fk-c')); tegnet=lambda i:p.evaluate("(i)=>{const c=document.getElementById(i),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;const s=new Set();for(let k=0;k<d.length;k+=4)s.add(d[k]+','+d[k+1]+','+d[k+2]);return s.size}",i); ok('treet er tegnet i farger',tegnet('fk-c')>4,tegnet('fk-c')); ta(p,'fokus')
    p.click('#fk-k [data-fk="pause"]'); a=p.inner_text('#fk-tid'); w(p,1500); ok('pause stopper klokka',a==p.inner_text('#fk-tid')); p.click('#fk-k [data-fk="pause"]'); hopp(p,20); w(p,900); T_=trær(); ok('treet er i skogen',len(T_)==1 and T_[0][0]['min']==25 and T_[0][1]=='Kari',T_); ok('ett tre',p.inner_text('#fk-n')=='1 tre',p.inner_text('#fk-n')); p.reload(); w(p,1500); ok('ikke to ganger',len(trær())==1)
    p.click('#fk-v [data-m="pomo"]'); w(p,200); p.click('#fk-k [data-fk="start"]'); w(p,600); hopp(p,26); ok('pause etter første runde','Pause' in p.inner_text('#fk-o') and 'Runde 1 av 4' in p.inner_text('#fk-o'),p.inner_text('#fk-o')); hopp(p,6); p.click('#fk-k [data-fk="start"]'); w(p,400); ok('runde to','Runde 2 av 4' in p.inner_text('#fk-o'),p.inner_text('#fk-o')); p.click('#fk-k [data-fk="avslutt"]'); ok('spør først','Treet blir med' in p.inner_text('#fk-k'),p.inner_text('#fk-k')); p.click('#fk-k [data-fk="slutt"]'); w(p,1500); ok('halvt sett blir et tre på 25 minutter',sorted(t[0]['min'] for t in trær())==[25,25],trær()); [(w(p,1100),ta(p,'tur%d'%i)) for i in range(9)]; ok('kameraturen er ferdig',p.is_visible('#fk-v')); 
    lc.execute('reset role'); lc.execute("insert into gp.studie(usr,slag,id,data) select u.id,'tre','tx'||i,jsonb_build_object('kind',(array['linden','spruce','birch','cherry','maple','willow'])[1+i%6],'seed',i*97+5,'min',(array[25,50,90,25,120])[1+i%5],'at',1798000000000+i*4000000) from gp.users u, generate_series(1,14) i where u.name='Kari'"); lc.execute('set role service_role'); p.reload(); w(p,2500); ok('hele skogen',p.inner_text('#fk-n')=='16 trær',p.inner_text('#fk-n')); ta(p,'skog'); ok('bredden',bred(p))
    st,j=rpc('gp_studie_lagre',{'token':json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token'],'endringer':[{'c':'tre','id':'t1','data':{'kind':'palme','seed':1,'min':5,'at':1798000000000}}]}); ok('ugyldig tre avvises',st==400,j)
    p.click('#meny [data-n="fag"]'); w(p,500)
    # to enheter
    p2=ny(); p2.click('#inn-t [data-i="1"]'); p2.fill('#r-u','kari@example.com'); p2.fill('#r-p','langtpassord'); p2.click('#r-ok'); hjem(p2); p2.evaluate("location.hash='#fag'"); w(p2,800); p2.locator('#fg-nl .nl').first.click(); w(p2,200); ok('samme notat på en annen enhet','Definisjon' in p2.inner_text('#nt-v')); p2.click('#nt-r')
    p.locator('#fg-nl .nl').first.click(); p.click('#nt-r'); p.fill('#nt-x','Fra PC-en'); w(p,1500); p2.fill('#nt-x','Fra mobilen'); w(p2,2000); N_={n['t']:n['x'] for n in rader('notat')}; ok('ingen tekst skrives over',N_=={'Grenseverdier':'Fra PC-en','Grenseverdier (2)':'Fra mobilen'},N_); ok('beskjed om kopien','egen kopi' in p2.inner_text('#note')); p2.fill('#nt-x','Mer fra mobilen'); w(p2,1600); ok('kopien fortsetter',{n['t']:n['x'] for n in rader('notat')}['Grenseverdier (2)']=='Mer fra mobilen',rader('notat')); p2.context.close()
    # uten nett
    UTE[0]=True; p.click('#fg-d'); w(p,300); p.fill('#nt-x','Skrevet i en sal'); w(p,300); p.fill('#nt-x','Skrevet i en sal uten nett'); w(p,1500); ok('beskjed om nett','uten nett' in p.inner_text('#note'),p.inner_text('#note')); p.reload(); w(p,1500); ok('teksten er der etter ny lasting uten nett','Skrevet i en sal uten nett' in p.inner_text('#fag'),p.inner_text('#fag')[:300]); ok('ikke sendt ennå',len(rader('notat'))==2)
    UTE[0]=False; p.evaluate("dispatchEvent(new Event('online'))"); w(p,6500); ok('sendt da nettet kom',any(n['x']=='Skrevet i en sal uten nett' for n in rader('notat')),rader('notat')); ok('beskjeden er borte','uten nett' not in p.inner_text('#note'),p.inner_text('#note'))
    p.click('#nt-sl'); w(p,700); ok('slettet',len(rader('notat'))==2); p.click('#toast button'); w(p,900); ok('angret',len(rader('notat'))==3)
    p.click('#sm-f button:first-child'); w(p,200); p.click('#fg-o summary'); p.click('#fg-sl'); w(p,700); ok('faget er slettet, notatene består',rader('fag')==[] and len(rader('notat'))==3); p.click('#toast button'); w(p,700); ok('faget er tilbake',len(rader('fag'))==1); p.click('#sm-f button:first-child'); w(p,300); ok('notatene følger med tilbake',p.locator('#fg-nl button').count()==2,p.inner_text('#fg-nl'))
    p.click('#fg-ol [data-o]'); w(p,1200); ok('oppgaven åpnes i prosjektet',p.is_visible('#sel') and 'Øving 4' in p.inner_text('#sel'))
    # dagen med timeplan, og gruppa
    N=dt.datetime.now(); D=N.strftime('%Y-%m-%d'); I=lambda t,r: [t,r]
    lc.execute('reset role'); lc.execute("insert into gp.kalendere(usr,lukket,merke,navn,hentet,opptatt,frister) select id,'x','x','TimeEdit',now(),%s,'[]' from gp.users where email='kari@example.com'",(json.dumps([[D+'T08:15',D+'T10:00','TMA4100 Forelesning','S2'],[D+'T10:15',D+'T12:00','TFY4115 Øvingstime','R7'],[D+'T11:15',D+'T13:00'],[iso(24)+'T09:00',iso(24)+'T13:00','Eksamen TFY4115','Dragvoll']]),)); lc.execute('set role service_role')
    p.goto(url); p.evaluate("location.hash=''"); p.reload(); hjem(p); w(p,1200)
    p.click('#sm-f [data-fny]'); w(p,300); p.fill('#fg-ni','TFY4115 Fysikk'); p.keyboard.press('Enter'); w(p,700); p.click('#meny [data-n=""]'); w(p,900)
    t=p.inner_text('#dg'); ok('dagen viser timeplanen','TMA4100 Forelesning' in t and 'S2' in t and 'Opptatt' in t,t); ok('eksamener','Eksamen TFY4115' in p.inner_text('#dg-e') and '24 dager' in p.inner_text('#dg-e'),p.inner_text('#dg-e')); ok('fagene har hver sin farge',len(set(p.evaluate("[...document.querySelectorAll('#sm-f .fs')].map(x=>getComputedStyle(x).backgroundColor)")))==2)
    p.fill('#idag-t','Øving 5 fredag TMA4100'); w(p,150); ok('forhåndsvisning','TMA4100' in p.inner_text('#idag-p') and 'Frist' in p.inner_text('#idag-p'),p.inner_text('#idag-p')); ta(p,'dagen'); p.keyboard.press('Enter'); w(p,400)
    p.click('#idag-m [data-im="n"]'); p.fill('#idag-t','Delvis integrasjon er sentralt'); p.keyboard.press('Enter'); w(p,900); ok('linje i dagens notat',any(n['x'].endswith('Delvis integrasjon er sentralt') for n in rader('notat')),rader('notat')); p.click('#idag-m [data-im="g"]')
    p.click('#dg-n'); w(p,200); ok('neste dag','Forelesning' not in p.inner_text('#dg')); p.click('#dg-i')
    p.click('#meny [data-n="nytt"]'); w(p,300); ok('bare for meg er standard',p.get_attribute('#type [data-s="1"]','aria-pressed')=='true'); fil(p,f"#prosjekt;TFY4115 Labrapport\n#start;{iso(-1)}\n#frist;{iso(20)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse\n1;Måle svingetid;Kari;4;;Data ligger på https://docs.google.com/spreadsheets/d/abc\n2;Teori;Ola;5;;\n3;Diskusjon;Kari;4;1|2;\n4;Usikkerhet;Ola;3;1;\n"); ok('flere personer gir gruppeprosjekt',p.get_attribute('#type [data-s="0"]','aria-pressed')=='true'); opp(p,'gruppe12'); w(p,900); G_=p.url.split('#')[1]
    if p.locator('#who [data-w]').count(): p.locator('#who [data-w]',has_text='Kari').first.click(); w(p,700)
    k=ny(); reg(k,'per@example.com','Per'); hjem(k); k.click('#bli-v'); k.fill('#k-inn',G_); k.fill('#k-p','gruppe12'); k.click('#k-ok'); w(k,1200); k.locator('#who [data-w]').first.click(); w(k,900)
    p.reload(); w(p,1200); p.locator('#bls .bl:has-text("Måle svingetid")').click(); w(p,500); p.click('#a-les'); w(p,900); r=[x[0] for x in q("select data from gp.tasks where data->>'title' like 'Les gjennom%%'")]; ok('gjennomlesing går til den andre',len(r)==1 and r[0]['title']=='Les gjennom: Måle svingetid' and len(r[0]['deps'])==1 and r[0]['who']!=r[0]['av'],r); ok('knappen er borte etterpå',p.locator('#a-les').count()==0)
    fan(p,'fel'); p.fill('#fel-t','Vi møtes på https://zoom.us/j/1 i morgen'); p.click('#fel-f .p'); w(p,1000); t=p.inner_text('#fel'); ok('felles samler alt','Vi møtes på' in p.inner_text('#fel-b') and 'zoom.us' in p.inner_text('#fel-l') and 'Google-regneark' in p.inner_text('#fel-l') and 'Måle svingetid' in p.inner_text('#fel-h') and 'Per' in p.inner_text('#fel-h'),t); ta(p,'felles',True)
    k.reload(); w(k,1500); fan(k,'fel'); ok('den andre ser beskjeden','Vi møtes på' in k.inner_text('#fel-b')); st,j=rpc('gp_varsler',{'token':json.loads(k.evaluate("localStorage.getItem('gp-bruker')"))['token']}); ok('og får varsel',any('Vi møtes' in str(x) for x in j),j); k.evaluate("location.hash='#varsler'"); w(k,900); k.locator('#vars .tr',has_text='Vi møtes').click(); w(k,1200); ok('varselet åpner prosjektet',k.url.endswith(G_),k.url)
    p.click('#fel-h [data-ft]'); w(p,600); ok('ansvarslisten åpner oppgaven',p.is_visible('#sel')); ta(p,'prosjekt'); k.context.close()
    p.click('#meny [data-n=""]'); hjem(p); ta(p,'hjem2',True); m2=ny(**MOB); m2.click('#inn-t [data-i="1"]'); m2.fill('#r-u','kari@example.com'); m2.fill('#r-p','langtpassord'); m2.click('#r-ok'); hjem(m2); w(m2,900); ok('mobil hjem: bredden',bred(m2)); ta(m2,'mobilhjem',True); m2.context.close()
    # tilgang
    st,j=rpc('gp_studie',{'token':'feil'}); ok('krever innlogging',j.get('message')=='ingen_bruker',j)
    try: c.execute('select * from gp.studie'); ok('tabellen er stengt',False)
    except psycopg2.Error: ok('tabellen er stengt',True)
    k=ny(); reg(k,'ola@example.com','Ola'); hjem(k); k.evaluate("location.hash='#fag'"); w(k,700); ok('andre ser ingenting',k.locator('#fg-nl button').count()==0); k.evaluate("location.hash='#fokus'"); w(k,900); ok('andre har sin egen tomme skog','første treet' in k.inner_text('#fk-s'),k.inner_text('#fk-s'))
    k.close(); m=ny(**MOB); m.click('#inn-t [data-i="1"]'); m.fill('#r-u','kari@example.com'); m.fill('#r-p','langtpassord'); m.click('#r-ok'); hjem(m); m.evaluate("location.hash='#fag'"); w(m,900); ok('mobil: bredden',bred(m)); ta(m,'mobil',True); m.locator('#fg-nl .nl').first.click(); w(m,400); ok('mobil: bare notatet',not m.is_visible('#fg-l') and m.is_visible('#nt')); ta(m,'mobilnotat'); m.go_back(); w(m,400); ok('mobil: tilbake gir lista',m.is_visible('#fg-l') and not m.is_visible('#nt'))
    m.evaluate("location.hash='#fokus'"); w(m,1500); ok('mobil: fokus',bred(m)); ta(m,'mobilfokus',True)
    p.emulate_media(color_scheme='dark'); p.evaluate("location.hash='#fag'"); w(p,700); p.locator('#fg-nl .nl').first.click(); ta(p,'mork')
    p.evaluate("location.hash='#profil'"); w(p,600); p.click('#u-ut'); w(p,900); ok('utlogging tømmer enheten','Grenseverdier' not in p.evaluate("JSON.stringify(localStorage)"))
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
