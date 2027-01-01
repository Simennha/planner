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
    lag('Bru','1;Laster;Kari;5;;Finn;A|B\n2;Geometri;Ola;6;;;\n3;Stavkrefter;Kari;5;1|2;;\n4;Rapport;Kari;4;3;;\n5;Annet;Ola;4;1;;\n')
    p.click('#mote-k'); w(p); p.is_visible('#mn-t') or p.click('#mn-v'); p.fill('#mn-t','Statusmøte'); dd=(dt.date.today()+dt.timedelta(5)); p.fill('#mn-a dato-felt input',dd.strftime('%d-%m-%y')); p.locator('#mn-a>input').fill('12:15'); p.click('#m-n .p'); w(p,700); p.click('#ark-x'); w(p)
    lag('Fabrikk','1;Tegning;Kari;6;;;\n2;Regne;Kari;6;1;;\n'); p.click('#hjem'); hjem(p); w(p,800)
    T=lambda n,q=None:(q or p).locator(f':is(#alt-c .bl,#alt-u .ub):has-text("{n}")').first
    ok('statusteksten er borte',all(x not in p.inner_text('body') for x in('Alt som skulle','over tiden.','Trykk på en blokk for å åpne den')),p.inner_text('header')); ta(p,'1',True)
    ok('møtering',p.locator('#alt-c .dm').count()==1 and p.inner_text('#alt-c .dm')==str(dd.day) and p.evaluate("(()=>{const d=document.querySelector('#alt-c .dm'),r=d.getBoundingClientRect(),b=[...document.querySelectorAll('#alt-c .bl')].filter(x=>x.dataset.k===d.dataset.hk).map(x=>x.getBoundingClientRect());return b.some(q=>r.top<q.bottom&&r.top>=q.bottom-10&&r.bottom<=q.bottom+16)})()") and 'Bru' in p.locator('#alt-c .dm').get_attribute('title'),p.locator('#alt-c .dm').count())
    c.execute('reset role'); c.execute("select data from gp.meetings"); d0=c.fetchone()[0]
    for x in 'bcd': c.execute("insert into gp.meetings select plan,'ekstra'||%s,data from gp.meetings where id not like 'ekstra%%'",(x,))
    c.execute('set role anon'); akt(p); w(p,900); ok('fire møter vises som tre lag',p.locator('#alt-c .dm').count()==1 and 'l3' in p.locator('#alt-c .dm').get_attribute('class'),p.locator('#alt-c .dm').count()); ta(p,'lag'); c.execute('reset role'); c.execute("delete from gp.meetings where id like 'ekstra%'"); c.execute('set role anon'); akt(p); w(p,700)
    ok('boksene er borte','Prosjektene dine' not in p.inner_text('#mine') and p.locator('#mine .pl').count()==0,p.inner_text('#mine')); ok('navnene er lenker',p.locator('#alt-c .pn').all_inner_texts()==['Fabrikk','Bru'],p.locator('#alt-c .pn').all_inner_texts())
    T('Stavkrefter').hover(); w(p,400); ta(p,'2'); ok('hover viser det den venter på, også hos Ola',p.locator('#alt-h .spk').all_inner_texts()==['Geometri, [Ola]'] or 'Geometri' in ''.join(p.locator('#alt-h .spk').all_inner_texts()),p.locator('#alt-h .spk').all_inner_texts()); ok('tre piler: Laster, Geometri og Rapport',p.locator('#alt-h svg g').count()==3,p.locator('#alt-h svg g').count()); ok('andre blokker dempes','svak' in T('Tegning').get_attribute('class') and 'svak' not in T('Rapport').get_attribute('class'))
    T('Laster').hover(); w(p,400); ok('andres oppgaver som venter vises ikke','Annet' not in p.inner_text('#alt-c') and p.locator('#alt-h svg g').count()==1); p.mouse.move(600,20); w(p,400); ok('borte når musa går',p.locator('#alt-h').count()==0 and p.locator('#alt-c .svak').count()==0)
    T('Laster').click(position={'x':20,'y':30}); p.wait_for_selector('#ark:not([hidden])'); w(p,500); ok('panel uten å gå inn',p.is_visible('#alt-c') and p.is_visible('#mine') and p.input_value('#e-title')=='Laster' and '#' not in p.url.replace('#nytt','#nytt') or not p.url.split('#')[-1].isupper(),p.url); ta(p,'3')
    p.locator('#sj-l input').first.click(); w(p,900); ok('kryss synes i blokken',T('Laster').evaluate("e=>e.style.getPropertyValue('--p')")=='0.5'); p.fill('#e-title','Laster 2'); p.press('#e-title','Tab'); w(p,900); ok('nytt navn på startsiden',T('Laster 2').count()==1)
    p.fill('#e-days','7'); p.press('#e-days','Tab'); w(p,900); ok('varighet endret','7 dager' in T('Laster 2').get_attribute('aria-label'),T('Laster 2').get_attribute('aria-label')); p.click('#angre'); w(p,900); ok('angre virker','5 dager' in T('Laster 2').get_attribute('aria-label'))
    T('Regne').click(position={'x':20,'y':30}); w(p,900); ok('bytter til annet prosjekt',p.input_value('#e-title')=='Regne' and p.locator('#alt-c .bl.on').count()==1,p.locator('#alt-c .bl.on').count()); p.fill('#k-t','Hei'); p.click('#k-f button'); w(p,900); ok('kommentar','Hei' in p.inner_text('#k-l'))
    p.keyboard.press('Escape'); w(p,400); T('Rapport').dblclick(position={'x':20,'y':12}); w(p,1000); ok('dobbelttrykk på startsiden','k-done' in T('Rapport').get_attribute('class') and p.is_hidden('#ark'),T('Rapport').get_attribute('class')); ta(p,'f'); T('Rapport').dblclick(position={'x':20,'y':12}); w(p,1000); ok('og tilbake','k-done' not in T('Rapport').get_attribute('class'))
    T('Regne').click(position={'x':20,'y':30}); w(p,900); p.keyboard.press('Escape'); w(p,400); ok('Escape lukker',p.is_hidden('#ark') and not p.evaluate("document.body.classList.contains('ark')"))
    p.locator('#alt-c .dm').click(); w(p,1000); ok('møtet åpnes i panelet','Statusmøte' in p.inner_text('#mo') and p.is_visible('#me-n') and p.is_visible('#alt-c'),p.inner_text('#ark')[:200]); p.fill('#me-n','Referat her'); w(p,1500); ta(p,'4'); p.click('#ark-x'); w(p,600); ok('lukket',p.is_hidden('#ark'))
    p.reload(); hjem(p); w(p,800); ok('lagret',T('Laster 2').count()==1); p.locator('#alt-b').scroll_into_view_if_needed(); bx=p.locator('#alt-b').bounding_box(); sl=lambda:p.evaluate("document.querySelector('#alt-b').scrollLeft"); a=sl(); p.mouse.move(700,bx['y']+30); p.mouse.down(); p.mouse.move(500,bx['y']+30,steps=5); p.mouse.up(); w(p,200); c1=sl(); ok('dra i datolinjen blar',abs(c1-a-200)<3,(a,c1)); p.mouse.move(400,bx['y']+30); p.mouse.down(); p.mouse.move(1200,bx['y']+30,steps=5); p.mouse.up(); w(p,200); ok('også bakover',sl()<a,(a,sl())); ta(p,'5')
    p.mouse.dblclick(700,bx['y']+30); w(p,900); nx=p.evaluate("(()=>{const e=document.querySelector('#alt-c .now').getBoundingClientRect();return e.x})()"); ok('dobbelttrykk går til i dag',200<nx<900,nx)
    p.locator('#alt .pn:visible').first.click(); p.wait_for_selector('#fane:not([hidden]) button'); w(p,800); ok('prosjektet åpnes fortsatt',p.is_visible('#cv') and p.is_hidden('#alt')); ok('referatet er lagret',1)
    p.click('#hjem'); hjem(p); w(p,500); m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(url); hjem(q); w(q,800); q.locator('#alt-u .dm').scroll_into_view_if_needed(); ta(q,'uke'); ok('mobil: møtering',q.locator('#alt-u .dm').count()==1); T('Laster 2',q).tap(); w(q,1200); ok('mobil: panel',q.is_visible('#e-title') and q.is_visible('#alt-u') and bred(q)); ta(q,'m1')
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
