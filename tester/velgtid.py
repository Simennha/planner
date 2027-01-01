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
errs=[];url='https://gruppeplan.test/'
def serve(r):
    u=r.request.url.split('#')[0].split('?')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif '/rpc/' in u:
        st,j=rpc(u.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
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
    os.makedirs('/tmp/hj',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/hj/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def lag(navn,rader):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); fil(p,f"#prosjekt;{navn}\n#start;{iso(-3)}\n#frist;{iso(30)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n"+rader); opp(p,'gruppe12'); w(p,500)
    import datetime as D_; dg=lambda k:(dd0+D_.timedelta(k)); dd0=D_.date.today(); TH=56
    H=lambda s: s.is_visible('#hj-k')
    ok('hjelp på startsiden',H(p)); p.click('#hj-k'); w(p,200); ok('innhold på startsiden','prosjektnavn' in p.inner_text('#hint') and p.is_visible('#leg')); ta(p,'hjelp'); p.keyboard.press('Escape')
    for h,j in(('nytt',1),('avtal',1),('profil',0),('varsler',0)): p.evaluate(f"location.hash='{h}'"); w(p,700); ok('hjelp på '+h,H(p)==bool(j)); ok('lukket ved bytte',p.is_hidden('#hjelp'))
    p.evaluate("location.hash='avtal'"); w(p,700); p.fill('#af-t','Kaffe'); p.click('#af .p:not([data-t])'); w(p,1500); fid=p.evaluate('location.hash.slice(3)'); ok('ingen felles tid ennå',p.is_disabled('[data-t=anbefalt]') and 'Ingen felles' in p.inner_text('[data-t=anbefalt]'),p.inner_text('#avt-h')); ok('hjelp på møtesiden',H(p)); p.click('#hj-k'); w(p,200); ok('hjelpen blir stående','Velg annen tid' in p.inner_text('#hint')); w(p,8500); ok('også etter oppdatering',p.is_visible('#hjelp')); p.keyboard.press('Escape'); w(p,200)
    g=ny(url+'#m='+fid); w(g,900); g.fill('#avt-gn','Mor'); g.click('#avt-g .b.p'); w(g,900); ok('bare eier kan sette',g.locator('.mv').count()==0); ok('hjelp hos gjest',H(g))
    d1=dg(2).isoformat()
    def mal(s,d,a,z):
        T=lambda k:s.locator(f'.tim:visible .td[data-d="{d}"] .th[data-h="{k}"]'); T(a).scroll_into_view_if_needed(); x=T(a).bounding_box(); y=T(z).bounding_box(); s.mouse.move(x['x']+12,x['y']+5); s.mouse.down(); s.mouse.move(y['x']+12,y['y']+6,steps=6); s.mouse.up(); w(s,1100)
    mal(p,d1,8,15); mal(g,d1,10,17); w(p,8500); t=p.inner_text('[data-t=anbefalt]').replace('\n',' '); ok('knappen viser beste tid',t==f'Opprett møte {dg(2):%d/%m} 10:30 - 12:00',t)
    b0=p.locator('.mv .vt').bounding_box(); p.locator('.mv .vt').scroll_into_view_if_needed(); f0_=p.locator('.mv .vt').evaluate('e=>getComputedStyle(e).backgroundColor'); p.click('.mv .vt'); w(p,300); b1=p.locator('.mv .vt').bounding_box(); ok('Velg, ny farge, samme størrelse',p.inner_text('.mv .vt')=='Velg' and p.locator('.mv .vt').evaluate('e=>getComputedStyle(e).backgroundColor')!=f0_ and (b0['width'],b0['height'])==(b1['width'],b1['height']),(b0,b1))
    c.execute('reset role'); c.execute("select tider from gp.finn_svar order by 1::text"); t0=c.fetchall(); c.execute('set role anon'); mal(p,dg(3).isoformat(),20,25); ok('området vises',p.locator('.tvalg').count()==1 and p.inner_text('.tvalg')=='13.00 til 14.30',p.locator('.tvalg').all_inner_texts()); p.evaluate('scrollTo(0,0)'); w(p,200); ta(p,'velgtid'); c.execute('reset role'); c.execute("select tider from gp.finn_svar order by 1::text"); ok('svaret endres ikke',c.fetchall()==t0); c.execute('set role anon')
    p.keyboard.press('Escape'); w(p,200); ok('Esc avbryter',p.locator('.tvalg').count()==0 and p.inner_text('.mv .vt')=='Velg annen tid'); p.click('.mv .vt'); mal(p,dg(3).isoformat(),20,25); p.locator('.mv .vt').click(); w(p,900); ok('møtet settes til området','kl. 13.00 til 14.30' in p.inner_text('#avt-h'),p.inner_text('#avt-h')); ok('ingen hjelp når tiden er satt',not H(p))
    p.click('[data-t=om]'); w(p,900); p.click('[data-t=anbefalt]'); w(p,900); ok('opprett møte bruker beste tid','kl. 10.30 til 12.00' in p.inner_text('#avt-h'),p.inner_text('#avt-h'))
    p.click('[data-t=om]'); w(p,900); m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.goto(url+'#m='+fid); w(q,1500); ok('mobil passer',bred(q)); q.screenshot(path='/tmp/hj/velgm.png')
    lag('Bru','1;Laster;Kari;5;;;\n'); ok('hjelp i prosjektet',H(p)); fan(p,'gru'); ok('hjelp i gruppa',H(p)); p.click('#hj-k'); w(p,200); ok('gruppetekst','Kronen' in p.inner_text('#hint')); p.keyboard.press('Escape'); fan(p,'inn'); ok('ikke i innstillinger',not H(p))
    u_=ny(url); w(u_,600); ok('ikke ved innlogging',not H(u_))
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
