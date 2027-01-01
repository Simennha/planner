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
def serve(r):
    u=r.request.url.split('#')[0].split('?')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif '/rpc/' in u:
        st,j=rpc(u.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/hent' in u: st,j=hent(json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/epost' in u: st,b=fn(r.request.method,r.request.post_data); r.fulfill(status=st,body=b.decode(),content_type='application/json')
    elif '/skrift/' in u: r.fulfill(body=open('skrift/'+u.split('/')[-1],'rb').read(),content_type='font/woff2')
    elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Libre Franklin';font-weight:100 900;src:url(https://fonts.gstatic.com/lf.woff2)}",content_type='text/css')
    elif 'gstatic' in u: r.fulfill(body=open('/tmp/lf/package/files/libre-franklin-latin-wght-normal.woff2','rb').read(),content_type='font/woff2',headers={'access-control-allow-origin':'*'})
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
    os.makedirs('/tmp/id',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/id/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def q(s,*a): lc.execute('reset role'); lc.execute(s,a); x=lc.fetchall(); lc.execute('set role service_role'); return x
    inn_=lambda: [r[0] for r in q('select data from gp.innboks order by laget')]
    N=dt.date.today(); neste=lambda k:(N+dt.timedelta((k-N.weekday())%7)).isoformat()
    ok('tom innboks har felt',p.is_visible('#idag-t')); p.click('#idag-t'); p.keyboard.type('Labrapport fredag'); p.keyboard.press('Enter'); w(p,400); p.keyboard.type('Øving hver tirsdag'); p.keyboard.press('Enter'); w(p,400); p.keyboard.type('Kjøpe batterier'); p.keyboard.press('Enter'); w(p,400)
    ok('frist leses av teksten',inn_()==[{'t':'Labrapport','d':neste(4)},{'t':'Øving','d':neste(1),'g':'1'},{'t':'Kjøpe batterier'}],inn_())
    H=lambda v:p.evaluate("v=>{const x=[];return null}",v)
    p.locator('#idag-l .sj',has_text='Øving').locator('input').click(); w(p,500); ok('fast oppgave får ny frist',[x['d'] for x in inn_() if x['t']=='Øving']==[(dt.date.fromisoformat(neste(1))+dt.timedelta(7)).isoformat()],inn_()); p.click('#angre'); w(p,500); ok('og kan angres',[x['d'] for x in inn_() if x['t']=='Øving']==[neste(1)])
    p.locator('#idag-l .sj',has_text='batterier').locator('input').click(); w(p,500); ok('kryss fjerner',len(inn_())==2)
    # Prosjekt
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="1"]'); w(p); fil(p,f"#prosjekt;Bro\n#start;{iso(0)}\n#frist;{iso(9)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n1;Laster;Kari;4;;Viktig tekst;Egenlast|Snø\n2;Skrive;Kari;4;1;;\n"); opp(p,None); w(p,500); p.click('#hjem'); hjem(p); w(p,600)
    ok('oppgaven viser neste gjøremål','Egenlast' in p.inner_text('#idag-l') and 'Laster, Bro' in p.inner_text('#idag-l'),p.inner_text('#idag-l'))
    p.locator('#idag-l .sj',has_text='Egenlast').locator('input').click(); w(p,800); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('kryss herfra lagres uten å miste beskrivelsen',d['desc']=='Viktig tekst' and d['sjekk'][0]['ok'] and not d['done'] and 'Snø' in p.inner_text('#idag-l'),d)
    p.locator('#idag-l .sj',has_text='Snø').locator('input').click(); w(p,800); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('siste kryss gjør ferdig',d['done'] and d['gjort']==iso(0) and 'Snø' not in p.inner_text('#idag-l'),(d,p.inner_text('#idag-l'))); p.click('#angre'); w(p,900); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('angre åpner igjen',not d['done'] and not d['sjekk'][1]['ok'],d)
    # Kalender
    ev=lambda *s:'BEGIN:VEVENT\r\n'+'\r\n'.join(s)+'\r\nEND:VEVENT\r\n'; D=lambda n:(N+dt.timedelta(n)).strftime('%Y%m%d')
    KALS['https://canvas.no/feed.ics']='BEGIN:VCALENDAR\r\nX-WR-CALNAME:Canvas\r\n'+''.join(ev(f'UID:event-assignment-{i}',f'DTSTART;VALUE=DATE:{D(20+i)}',f'SUMMARY:Innlevering {i} [TMA4100]') for i in range(3))+''.join(ev(f'UID:f{i}',f'DTSTART;TZID=Europe/Oslo:{D(i)}T080000',f'DTEND;TZID=Europe/Oslo:{D(i)}T{19 if i<9 else 12}0000','SUMMARY:Hemmelig møte') for i in range(1,12))+'END:VCALENDAR'
    p.evaluate("location.hash='#profil'"); p.wait_for_selector('#kl-t'); p.fill('#kl-t','https://canvas.no/feil'); p.click('#kl-f .b'); w(p,900); ok('feil lenke gir beskjed','virker ikke' in p.inner_text('#kl-e'),p.inner_text('#kl-e')); p.fill('#kl-t','https://canvas.no/feed.ics'); p.click('#kl-f .b'); w(p,1200); ok('koblet til','11 avtaler og 3 frister' in p.inner_text('#kl-e') and 'Canvas' in p.inner_text('#kl-l'),p.inner_text('#kl-e')); ta(p,'profil',True)
    ok('titler på avtaler lagres ikke','Hemmelig' not in str(q('select opptatt,frister from gp.kalendere'))); st,j=rpc('gp_hjem',{'token':json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']}); ok('lenken sendes aldri ut igjen','canvas.no' not in json.dumps(j))
    p.click('#hjem'); hjem(p); w(p,700); ok('frister som forslag',p.locator('.sj.fr').count()==3); print(p.inner_text('#idag-h').replace('\n',' / ')); ok('varsler når tiden ikke strekker til','Du mangler rundt' in p.inner_text('#idag-h')); ta(p,'hjem1')
    p.locator('.sj.fr button.pl-k').first.click(); w(p,500); ok('ett trykk legger til',any(x.get('u')=='event-assignment-0' and 'TMA4100' in x['t'] for x in inn_()) and p.locator('.sj.fr').count()==2,inn_())
    p.locator('.sj.fr button[data-fs]').first.click(); w(p,500); ok('skjul',p.locator('.sj.fr').count()==1)
    lc.execute('reset role'); lc.execute("update gp.kalendere set frister=jsonb_set(frister,'{0,d}',to_jsonb(%s::text))",(iso(25),)); lc.execute('set role service_role'); akt(p); w(p,700); ok('flyttet frist følger med',any(x.get('u')=='event-assignment-0' and x['d']==iso(25) for x in inn_()) and 'er flyttet til' in p.inner_text('#note'))
    # Uke
    p.click('[data-hv=uke]'); w(p,500); ok('uka vises',p.is_visible('#uke-c .wg') and p.is_hidden('#alt')); p.click('#uke-e'); w(p,500); ta(p,'uke',True); ok('arbeid er lagt i uka',p.locator('.wb').count()>0); B=p.locator('.wb').first; p.evaluate("document.querySelector('#uke').scrollIntoView()"); w(p,300); r=B.bounding_box(); kol=p.locator('.wd').last.bounding_box(); L0=B.locator('b').inner_text(); p.mouse.move(r['x']+20,r['y']+10); p.mouse.down(); p.mouse.move(kol['x']+20,kol['y']+400,steps=8); p.mouse.up(); w(p,600); f=q('select oppsett from gp.users')[0][0].get('fest'); ok('dra fester blokken',bool(f) and any('m' in x for x in f) and p.locator('.wd').last.locator('.wb.fest').count()==1,f); ok('uten overlapp',p.evaluate("[...document.querySelectorAll('.wd')].every(k=>{const l=[...k.children].map(x=>[x.offsetTop,x.offsetTop+x.offsetHeight]).sort((a,b)=>a[0]-b[0]);return l.every((x,i)=>!i||x[0]>=l[i-1][1]-2)})")); ta(p,'uke2'); ok('tomt svar er ikke nettbrudd','uten nett' not in p.inner_text('#note') and p.evaluate("(localStorage.getItem('gp-ko')||'[]')")=='[]',p.inner_text('#note')); w(p,7200); ok('meldingen er borte',p.is_hidden('#toast')); p.keyboard.press('Control+z'); w(p,700); ok('Ctrl+Z angrer i uka',p.locator('.wb.fest').count()==0 and not q('select oppsett from gp.users')[0][0].get('fest'),q('select oppsett from gp.users')); ok('prosjektene kan åpnes fra uka',p.locator('#pl .pn').count()>0); r=B.bounding_box(); p.mouse.move(r['x']+20,r['y']+10); p.mouse.down(); p.mouse.move(kol['x']+20,kol['y']+400,steps=8); p.mouse.up(); w(p,600); ok('kan flyttes igjen',p.locator('.wb.fest').count()==1); 
    dager=lambda:q("select data->>'title',(data->>'days')::int from gp.tasks order by 1"); d0_=dager(); mm=p.locator('.wb:not([data-wk^="i/"])'); mm.first.click(); p.wait_for_selector('#ark:not([hidden])'); w(p,900); p.keyboard.press('Control+z'); w(p,700); ok('Ctrl+Z angrer flyttingen med panelet åpent',p.locator('.wb.fest').count()==0 and p.is_visible('#ark'))
    n0=p.input_value('#e-days'); p.fill('#e-days','9'); p.keyboard.press('Tab'); w(p,900); ok('dager endret',dager()!=d0_); p.keyboard.press('Control+z'); w(p,900); ok('Ctrl+Z med markøren i et felt',dager()==d0_,(d0_,dager()))
    p.fill('#e-days','9'); p.keyboard.press('Tab'); w(p,900); p.click('#ark-x'); w(p,700); ok('lukket, endringen står',dager()!=d0_ and p.is_hidden('#ark')); p.keyboard.press('Control+z'); w(p,1200); ok('Ctrl+Z etter at panelet er lukket',dager()==d0_,(d0_,dager()))
    p.fill('#idag-t','Halvferdig'); p.keyboard.press('Control+z'); w(p,300); ok('skriving i et felt angres av nettleseren',dager()==d0_); p.fill('#idag-t','')
    p.evaluate("document.querySelector('#uke').scrollIntoView()"); r=p.locator('.wb').first.bounding_box(); kol=p.locator('.wd').last.bounding_box(); p.mouse.move(r['x']+20,r['y']+10); p.mouse.down(); p.mouse.move(kol['x']+20,kol['y']+400,steps=8); p.mouse.up(); w(p,600); p.focus('#idag-t'); p.keyboard.press('Control+z'); w(p,700); ok('Ctrl+Z med markøren i tomt felt',p.locator('.wb.fest').count()==0)
    p.evaluate("document.querySelector('#uke').scrollIntoView()"); r=p.locator('.wb').first.bounding_box(); p.mouse.move(r['x']+20,r['y']+10); p.mouse.down(); p.mouse.move(kol['x']+20,kol['y']+400,steps=8); p.mouse.up(); w(p,600)
    p.click('#uke-x'); w(p,400); ok('tilbakestill',p.locator('.wb.fest').count()==0)
    p.locator('.wb').first.click(); w(p,900); ok('trykk åpner panelet',p.is_visible('#ark')); p.click('#ark-x'); w(p,300); p.click('[data-hv=linje]'); w(p,300)
    # Hva om
    p.locator('.pn:visible').first.click(); p.wait_for_selector('#hva-k:visible'); w(p,500); p.click('#hva-k'); w(p,300); p.locator('#bls .bl').first.click(); w(p,600); p.fill('#e-days','8'); p.keyboard.press('Tab'); w(p,700); ok('forsøket viser ny slutt','4 dager senere' in p.inner_text('#hva'),p.inner_text('#hva')); ok('ingenting er lagret',q("select data->>'days' from gp.tasks where data->>'title'='Laster'")[0][0]=='4'); ta(p,'hva'); p.click('[data-hva="0"]'); w(p,700); ok('forkast',p.is_hidden('#hva') and p.locator('#hva-k').is_visible()); p.click('#hva-k'); p.locator('#bls .bl').first.click(); w(p,600); p.fill('#e-days','2'); p.keyboard.press('Tab'); w(p,400); p.click('[data-hva="1"]'); w(p,800); ok('lagre',q("select data->>'days' from gp.tasks where data->>'title'='Laster'")[0][0]=='2'); ok('slakk vises','forsinke' in p.inner_text('#sel'),p.inner_text('#sel')[:200])
    p.click('[data-a=gjenta]'); w(p,700); ok('gjenta hver uke',q("select count(*) from gp.tasks where data->>'title'='Laster'")[0][0]==2)
    fan(p,'inn'); p.click('#mal-k'); p.wait_for_selector('#new:not([hidden])'); w(p,700); ok('mal leses inn',p.is_visible('#np-k') and '3 oppgaver' in p.inner_text('#i-s'),p.inner_text('#i-s')+p.inner_text('#i-e'))
    p.click('[data-o=eks]'); p.fill('#eks-n','Matte 1'); p.fill('#eks-t','Derivasjon\nIntegraler\nRekker'); p.locator('#eks-d input').first.fill((N+dt.timedelta(20)).strftime('%d-%m-%y')); p.keyboard.press('Tab'); p.click('#eks-k'); w(p,500); opp(p,None); w(p,600); r=q("select data->>'title',(data->>'days')::int from gp.tasks t join gp.plans p on p.id=t.plan where p.title='Matte 1' order by data->>'pos'"); ok('eksamen: repetisjon til slutt, og alt er brukt',[x[0] for x in r]==['Derivasjon','Integraler','Rekker','Repetisjon'] and sum(x[1] for x in r)==20,r)
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="1"]'); p.click('[data-o=lim]'); p.fill('#lim-t','Rapport\n  Innledning\n  Metode\nPresentasjon'); p.click('#lim-k'); w(p,400); opp(p,None); w(p,500); r=q("select data->>'title',jsonb_array_length(data->'sjekk') from gp.tasks t join gp.plans p on p.id=t.plan where p.title='Gjøremål' order by 1"); ok('innrykk blir gjøremål',r==[('Presentasjon',0),('Rapport',2)],r)
    # Gruppe
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="0"]'); fil(p,f"#prosjekt;Gruppe\n#start;{iso(0)}\n#frist;{iso(40)}\n#helger;ja\nid;oppgave;person;dager\n1;A;Kari;6\n2;B;Kari;6\n3;C;Kari;6\n4;D;Ola;2\n5;E;Per;1\n"); opp(p,'gruppe12'); w(p,600); kode=p.url.split('#')[1]
    o=ny(); reg(o,'ola@example.com','Ola'); hjem(o); t2=json.loads(o.evaluate("localStorage.getItem('gp-bruker')"))['token']; print(rpc('gp_bli_med',{'token':t2,'kode':kode,'passord':'gruppe12'})[0])
    ok('gruppe har ikke løse gjøremål',p.locator('[data-f=gjm]').count()==0); p.locator('#bls .bl').first.click(); w(p,500); p.click('[data-a=fast]'); w(p,700); st,v=rpc('gp_varsler',{'token':t2}); ok('står fast varsler gruppa',any('står fast med' in x['tekst'] for x in v),v); ok('og vises på blokken','Står fast' in p.locator('#bls .bl').first.inner_text())
    fan(p,'gru'); w(p,400); ta(p,'gruppe',True); fan(p,'fel'); ok('status','Står fast' in p.inner_text('#fel-h'),p.inner_text('#fel-h')); fan(p,'gru'); w(p,200); p.click('[data-fo=ford]'); w(p,1200); ok('fordeling som forsøk',p.is_visible('#hva') and 'tidligere' in p.inner_text('#hva') and q("select count(*) from gp.tasks t join gp.plans p on p.id=t.plan where p.title='Gruppe' and data->>'who'<>'x'")[0][0]==5,p.inner_text('#hva')); ta(p,'fordel'); p.click('[data-hva="1"]'); w(p,800); r=q("select data->>'who',sum((data->>'days')::int) from gp.tasks t join gp.plans p on p.id=t.plan where p.title='Gruppe' group by 1"); ok('lagret, jevnere',max(x[1] for x in r)<=8,r)
    p.evaluate("window.print=()=>{window._p=1}"); fan(p,'gru'); p.click('[data-fo=bid]'); w(p,200); ok('bidrag',p.evaluate("window._p")==1 and p.evaluate("document.querySelectorAll('#bid h2').length")==3); p.emulate_media(media='print'); ta(p,'bidrag'); p.emulate_media(media='screen'); p.evaluate("dispatchEvent(new Event('afterprint'))")
    # Mobil og mørk
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',color_scheme='dark',storage_state=p.context.storage_state()); m.route('**/*',serve); y=m.new_page(); y.on('pageerror',lambda e:errs.append(str(e))); y.goto(url); hjem(y); w(y,900); ok('mobil',bred(y)); ta(y,'m1',True); y.locator('[data-hv=uke]').tap(); w(y,500); ok('mobil uke',bred(y)); ta(y,'m2',True)
    y.goto(url+'?del=1&title=Artikkel&url=https://a.no/x') if 0 else None
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
