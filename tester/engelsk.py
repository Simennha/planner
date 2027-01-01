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
lager={}
class S(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def go(self):
        b=self.rfile.read(int(self.headers.get('content-length') or 0)); p=self.path.split('?')[0]; st,j=200,{}
        if '/rpc/' in p:
            a=json.loads(b); f=p.split('/rpc/')[1]; assert re.match('gp_fil_[a-z]+$',f)
            try: lc.execute(f'select public.{f}('+','.join(f'{k} => %s' for k in a)+')',list(a.values())); j=lc.fetchone()[0]
            except psycopg2.Error as e: st,j=400,{'message':e.diag.message_primary}
        elif '/upload/sign/' in p: j={'url':'/object/opp/'+p.split('/')[-1]+'?token=t'}
        elif '/object/list/' in p: i=json.loads(b)['search']; j=[{'name':i,'metadata':{'size':len(lager[i])}}] if i in lager else []
        elif '/object/sign/' in p: j={'signedURL':'/object/ned/'+p.split('/')[-1]+'?token=t'}
        elif self.command=='DELETE': [lager.pop(i,0) for i in json.loads(b)['prefixes']]
        self.send_response(st); self.end_headers(); self.wfile.write(json.dumps(j).encode())
    do_POST=do_DELETE=go
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',5604),S).serve_forever,daemon=True).start();
open('/tmp/post.jsonl','w').close(); node=subprocess.Popen(['node','--experimental-strip-types','--no-warnings','../db/deno.mjs']); time.sleep(1.2)
def fn(m,b=None):
    try: r=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5602/',b and b.encode(),method=m)); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
def brev(): return [json.loads(l) for l in open('/tmp/post.jsonl')]
errs=[];url='https://gruppeplan.test/'
def serve(r):
    u=r.request.url.split('#')[0].split('?')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript'),url+'en':('en/index.html','text/html'),url+'en/app.js':('en/app.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif '/rpc/' in u:
        st,j=rpc(u.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/epost' in u: st,b=fn(r.request.method,r.request.post_data); r.fulfill(status=st,body=b.decode(),content_type='application/json')
    elif '/functions/v1/fil' in u:
        try: q=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5603/',r.request.post_data.encode(),method='POST')); st,b=q.status,q.read()
        except urllib.error.HTTPError as e: st,b=e.code,e.read()
        r.fulfill(status=st,body=b.decode(),content_type='application/json')
    elif '/object/opp/' in u: lager[u.split('?')[0].split('/')[-1]]=r.request.post_data_buffer; r.fulfill(body='{}')
    elif '/object/ned/' in u: hentet.append(u); r.fulfill(body=lager[u.split('?')[0].split('/')[-1]],headers={'content-disposition':'attachment; filename="x"'})
    elif u.endswith('.png'): r.fulfill(path=u.split('/')[-1])
    else: r.abort()
n=[0]; hentet=[]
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


    import collections; norsk=collections.OrderedDict()
    def se(p,navn):
        t=p.evaluate("()=>{const r=[];const f=(e)=>{for(const n of e.childNodes){if(n.nodeType===3){const t=n.textContent.trim();if(t)r.push(t)}else if(n.nodeType===1&&!['SCRIPT','STYLE'].includes(n.tagName)&&n.getAttribute('lang')!=='nb')f(n)}};f(document.body);for(const e of document.querySelectorAll('[aria-label],[title],[placeholder]'))for(const a of ['aria-label','title','placeholder'])if(e.getAttribute(a))r.push(e.getAttribute(a));return r}")
        for x in t:
            if re.search(r'[æøåÆØÅ]|\b(og|er|ikke|til|fra|du|deg|oppgaver?|dager?|frist|ferdig|med|av|på|hos|møte|uke|slett|velg|skriv|kl|dag|ingen|trykk|legg|vis|lag|som|den|det|hvem|noen|etter)\b',x,re.I): norsk.setdefault(x[:140],navn)
    p=ny(url+'en'); w(p,500); se(p,'forside'); p.screenshot(path='e1.png',full_page=True); reg(p,'kari@example.com','Kari'); hjem(p); w(p,600); se(p,'hjem')
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); p.click('#type [data-s="0"]'); se(p,'nytt'); p.click('#new [data-o="mal"]')
    sett=lambda i,v:p.evaluate("([i,v])=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}",[i,v]); iso=lambda n:time.strftime('%Y-%m-%d',time.localtime(time.time()+n*86400)); sett('ma-a',iso(-12)); sett('ma-b',iso(20)); w(p); se(p,'mal'); opp(p,'gruppe12'); w(p,900); se(p,'plan'); p.screenshot(path='e2.png',full_page=True); kode=p.url.split('#')[1]; ok('står på /en','/en#' in p.url,p.url)
    p.locator('#bls .bl').first.click(); w(p); se(p,'ark'); p.fill('#k-t','Hi'); p.click('#k-f button.b'); w(p,600); p.click('#hj-k'); w(p); se(p,'hjelp'); p.keyboard.press('Escape'); p.click('#qf') if p.is_visible('#qf') else None; w(p,900); se(p,'quick fix'); p.locator('#bls .bl').nth(2).click(); w(p); se(p,'ark2'); p.locator('#bls .bl').first.click(); w(p); p.click('#a-del') if p.locator('#a-del').count() else None; w(p,700); se(p,'slettet')
    for f in('gru','inn'): fan(p,f); w(p,300); se(p,f)
    fan(p,'opp'); p.click('#mote-k'); p.click('#kf-a'); se(p,'finn tid'); p.click('#mn-v'); p.fill('#mn-t','Status'); sett('mn-a',iso(3)+'T10:00'); p.click('#m-n button.p,#m-n .b:not([type=button])'); w(p,700); se(p,'møte'); p.click('#me-i'); w(p,500); se(p,'inviter'); fan(p,'gru'); p.click('[data-his="0"]'); w(p,500); se(p,'historikk'); p.click('#gl-h'); w(p,500); se(p,'gjestelenke'); p.screenshot(path='e3.png',full_page=True)
    p.click('#hjem'); hjem(p); w(p,500); se(p,'hjem2')
    for h_ in('varsler','profil','avtal'): p.evaluate(f"location.hash='#{h_}'"); w(p,700); se(p,h_)
    p.evaluate("location.hash='#kort'"); w(p,700); se(p,'kort'); ok('flashcards på engelsk',p.inner_text('#title')=='Flashcards' and 'You have no decks yet' in p.inner_text('#ks-l'),p.inner_text('#kort')); p.context.grant_permissions(['clipboard-read','clipboard-write']); p.click('#ks-ki button'); w(p,200); t=p.evaluate('navigator.clipboard.readText()'); ok('prompten er på engelsk',t.startswith('Make flashcards') and 'make 30 cards' in t,t); se(p,'prompt'); p.click('[data-kp="imp"]'); se(p,'import'); p.fill('#ki-t','#kortstokk;Maths\nWhat is pi?;3.14'); p.click('#kp-imp .b.p'); w(p,700); se(p,'kortstokk'); p.click('[data-ke="ov"]'); w(p,200); p.keyboard.press('Space'); w(p,200); se(p,'øving')
    g=ny(url+'en#'+kode); w(g,600); se(g,'utlogget'); q=ny(url); q.evaluate("localStorage.setItem('gp-sprak','en')"); q.goto(url+'app.js'); q.goto(url+'#eksempel'); w(q,1500); ok('valgt språk huskes','/en#eksempel' in q.url,q.url); se(q,'eksempel')
    m=ny(url+'en#eksempel',**MOB); w(m,900); se(m,'mobil'); m.screenshot(path='e4.png',full_page=True)
    for k,v in norsk.items(): print('NORSK',v,'|',k)
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
