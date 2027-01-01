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
    os.makedirs('/tmp/gj',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/gj/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])')
    csv=f"#prosjekt;Bru\n#start;{iso(0)}\n#frist;{iso(30)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål;frist\n1;Laster;Kari;6;;Finn lastene;Egenlast|[x] Nyttelast|Snølast;\n2;Geometri;Ola;4;;Tegn;[x] Skisse|Oppriss;\n3;Stavkrefter;Kari;5;1|2;Regn;Frilegeme|Knutepunkt|Snitt|Kontroll;\n4;Rapport;Ola;5;3;Skriv;;\n"
    fil(p,csv); opp(p,'gruppe12'); w(p,600)
    T=lambda p,n:p.locator(f':is(#bls .bl,#uker .ub):has-text("{n}")')
    P=lambda p,n:round(float(T(p,n).first.evaluate("e=>e.style.getPropertyValue('--p')||0")),3)
    if p.is_visible('.velg [data-w]'): p.locator('[data-w]').first.click()
    ok('delt inn etter CSV',T(p,'Laster').locator('.in').count()==1 and P(p,'Laster')==.333,(P(p,'Laster'),T(p,'Laster').get_attribute('class')))
    ok('uten gjøremål er ikke delt',T(p,'Rapport').locator('.in').count()==0); ok('2 gjøremål hos Ola',P(p,'Geometri')==.5)
    ok('strek er blå i blå blokk','134, 161, 220' in T(p,'Stavkrefter').locator('.in').evaluate("e=>getComputedStyle(e).backgroundImage")); ok('grå i grønn','163, 180, 196' in T(p,'Laster').locator('.in').evaluate("e=>getComputedStyle(e).backgroundImage"))
    ta(p,'pc1'); ok('neste i nå-feltet',p.locator('.naa-g label').all_inner_texts()==['Egenlast','Snølast'],p.locator('.naa-g label').all_inner_texts())
    p.locator('.naa-g input').first.click(); w(p,700); ok('kryss i nå-feltet',P(p,'Laster')==.667,P(p,'Laster'))
    T(p,'Laster').click(position={'x':20,'y':30}); w(p,700); ok('teller','2 av 3' in p.inner_text('#sj-n'),p.inner_text('#sj-n')); ok('ligger under beskrivelsen',p.evaluate("document.querySelector('#e-desc').getBoundingClientRect().bottom-1<=document.querySelector('#sj').getBoundingClientRect().top+1"))
    p.click('#sj-t'); p.keyboard.type('Vindlast'); p.keyboard.press('Enter'); w(p,400); p.keyboard.type('Trafikk'); p.keyboard.press('Enter'); w(p,600); ok('to på rad med Enter',p.locator('#sj-l .sj').count()==5 and p.evaluate("document.activeElement.id")=='sj-t',p.locator('#sj-l .sj').count())
    p.evaluate("navigator.clipboard.writeText('- Ett\\n2. To\\n[x] Tre')"); p.click('#sj-t'); p.keyboard.press('Control+v'); w(p,700); ok('lim inn liste',p.locator('#sj-l .sj span').all_inner_texts()[5:]==['Ett','To','Tre'] and P(p,'Laster')==.375,(p.locator('#sj-l .sj span').all_inner_texts(),P(p,'Laster')))
    ta(p,'pc2'); h=p.locator('#sj-l .sj label').first.bounding_box()['height']; ok('radene er høye nok',h>=44,h)
    for i in (7,6,5): p.locator('#sj-l [data-sx]').nth(i).click(); w(p,400)
    ok('fjern virker',p.locator('#sj-l .sj').count()==5)
    p.click('#ark-x'); w(p); T(p,'Laster').dblclick(position={'x':20,'y':30}); w(p,900); ok('dobbelttrykk gjør den ferdig og grå','k-done' in T(p,'Laster').get_attribute('class') and T(p,'Laster').evaluate("e=>getComputedStyle(e).backgroundColor+getComputedStyle(e).backgroundImage")=='rgb(203, 214, 224)none',T(p,'Laster').evaluate("e=>getComputedStyle(e).backgroundColor+getComputedStyle(e).backgroundImage")); ta(p,'pc3')
    T(p,'Laster').dblclick(position={'x':20,'y':30}); w(p,900); ok('dobbelttrykk igjen husker kryssene',P(p,'Laster')==.4 and 'k-green' in T(p,'Laster').get_attribute('class'),(P(p,'Laster'),T(p,'Laster').get_attribute('class')))
    T(p,'Laster').click(position={'x':20,'y':30}); w(p,600)
    while p.locator('#sj-l input:not(:checked)').count(): p.locator('#sj-l input:not(:checked)').first.click(); w(p,500)
    ok('siste kryss gjør ferdig','k-done' in T(p,'Laster').get_attribute('class')); p.locator('#sj-l input').first.click(); w(p,600); ok('fjernet kryss åpner igjen','k-done' not in T(p,'Laster').get_attribute('class'))
    p.click('#ark-x'); p.click('#ny-k'); p.fill('#ny-navn','Kontroll'); p.fill('#ny-gj','Les\nRett\n'); ta(p,'pc4'); p.click('#ny-ok'); w(p,700); ok('gjøremål i ny oppgave',T(p,'Kontroll').locator('.in').evaluate("e=>e.style.getPropertyValue('--n')")=='2')
    fan(p,'inn'); p.click('#s-c'); w(p,500); cv=p.evaluate('navigator.clipboard.readText()'); ok('CSV ut','beskrivelse;gjøremål;ferdig' in cv and '[x] Skisse|Oppriss' in cv,cv[-700:])
    p.click('#hjem'); hjem(p); w(p,600); ok('delt på forsiden',p.locator('#alt-c .in').count()>=2,p.locator('#alt-c .in').count()); ta(p,'pc5')
    p.evaluate("location.hash='#nytt'"); w(p); p.click('[data-o="prompt"]'); p.click('#q-c'); w(p,400); c2=p.evaluate('navigator.clipboard.readText()'); ok('malen har gjøremål','beskrivelse;gjøremål;frist' in c2 and 'Egenlast|Nyttelast|Snølast;' in c2 and '- gjøremål er 2 til 6' in c2,c2[:900])
    mal=c2.split('Regler:')[0].split('malen:')[1].strip(); w(p,100); r=p.evaluate("1"); fil(p,mal); w(p,400); ok('malen kan importeres',not p.inner_text('#i-e').strip(),p.inner_text('#i-e'))
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(url); hjem(q); w(q,600); ta(q,'m5',True); q.locator('#alt .pn:visible').first.click(); q.wait_for_selector('#uker .ub'); ta(q,'m1'); q.locator('.naa-g input').first.tap(); w(q,700); T(q,'Laster').first.tap(); w(q,900); ta(q,'m2',True); ok('ikke bredere enn skjermen',bred(q))
    e=ny(url+'#eksempel'); ta(e,'eks'); e.evaluate("document.documentElement.dataset.m='dark'"); ta(e,'eks-mork'); print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
