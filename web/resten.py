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
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',5604),S).serve_forever,daemon=True).start(); filn=subprocess.Popen(['node','--experimental-strip-types','--no-warnings','../db/deno_fil.mjs'])
open('/tmp/post.jsonl','w').close(); node=subprocess.Popen(['node','--experimental-strip-types','--no-warnings','../db/deno.mjs']); time.sleep(1.2)
def fn(m,b=None):
    try: r=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5602/',b and b.encode(),method=m)); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
def brev(): return [json.loads(l) for l in open('/tmp/post.jsonl')]
errs=[];url='https://gruppeplan.test/'
def serve(r):
    u=r.request.url.split('#')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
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
    def opp(p,pw='x',navn=None):
        p.click('#np-k'); 
        if navn: p.fill('#np-t',navn)
        if pw and not p.is_visible('#np-p'): p.click('#type [data-s="0"]')
        if pw: p.fill('#np-p',pw)
        p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)


    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p,500); ok('tom forside tilbyr eksempel',p.is_visible('#pl a[href="#eksempel"]')); p.click('#pl a'); p.wait_for_selector('#plan .bl:visible'); w(p,500); ok('eksempelet åpnes','fagverksbro' in p.inner_text('#title')); p.click('#hjem'); hjem(p); ok('tilbake til egne prosjekter',p.is_visible('#idag-s'))
    sett=lambda i,v:p.evaluate("([i,v])=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}",[i,v])
    for nr,(navn,ant,a,b2,helg,solo) in enumerate((('Labrapport',4,'2027-01-11','2027-02-05',False,False),('Prosjektoppgave',3,'2027-01-11','2027-04-16',False,False),('Bacheloroppgave',2,'2027-01-11','2027-05-20',False,False),('Labrapport',1,'2027-01-11','2027-01-29',True,True))):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p,300); p.click(f'#type [data-s="{int(solo)}"]'); p.set_checked('#helg',helg); p.click('#new [data-o="mal"]'); p.select_option('#ma-v',label=navn)
        if not solo: p.fill('#ma-n',str(ant)); p.locator('#ma-n').blur()
        sett('ma-a',a); sett('ma-b',b2); w(p); print(p.inner_text('#ma-s')); 
        if nr==0: p.screenshot(path='u1.png',full_page=True)
        opp(p,None if solo else 'b'); w(p,600); kode=p.url.split('#')[1]; h=rpc('gp_hent',{'token':json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token'],'kode':kode})[1]
        ok(f'mal {navn} {ant}: riktig antall personer, milepæler og ingen konflikt',len(h['people'])==ant and len(h['plan']['milepaeler'])>=2 and p.is_hidden('#ikke') and h['plan']['end']==b2,(len(h['people']),h['plan'],p.inner_text('#ikke')))
        kt=[t for t in h['tasks'].values() if t['title'].startswith('Kontroll')][0]; reg_=h['tasks'][{'Labrapport':'t3','Prosjektoppgave':'t6','Bacheloroppgave':'t7'}[navn]]; ok("en annen kontrollerer",ant==1 or kt['who']!=reg_['who'])
        if nr in(0,2): p.screenshot(path=f'u{nr+2}.png',full_page=True)
        p.click('#hjem'); hjem(p); w(p,300)
    # utseende
    p.evaluate("location.hash='#profil'"); p.wait_for_selector('#mork'); w(p,300); p.click('#mork [data-mm="dark"]'); bg=lambda:p.evaluate("getComputedStyle(document.body).backgroundColor"); m1=bg(); p.reload(); p.wait_for_selector('#mork'); ok('mørkt huskes',m1==bg()=='rgb(16, 35, 61)',(m1,bg()))
    if __import__('os').path.exists('/tmp/lf/axe/package/axe.min.js'):
        ax=open('/tmp/lf/axe/package/axe.min.js').read()
        for sti,m in(('#eksempel','dark'),('','dark'),('#eksempel','light'),('','light')):
            q=ny(url+sti,viewport={'width':1280,'height':900},color_scheme=m); w(q,1200); q.evaluate(ax); v=q.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}).then(r=>r.violations.map(v=>v.id+': '+v.nodes.slice(0,3).map(n=>n.html.slice(0,110)+' '+(n.any[0]?.message||'').slice(0,150)).join(' || ')))"); ok('tilgjengelighet '+sti+' '+m,not v,v)
        p.evaluate(ax); 
        for sti in('#profil','#nytt','#'+kode): p.evaluate(f"location.hash='{sti}'"); w(p,900); v=p.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}).then(r=>r.violations.map(v=>v.id+': '+v.nodes.slice(0,3).map(n=>n.html.slice(0,110)+' '+(n.any[0]?.message||'').slice(0,150)).join(' || ')))"); ok('tilgjengelighet mørk '+sti[:4],not v,v)
    p.evaluate("setTimeout(()=>{throw new Error('Prøvefeil «hemmelig» '+location.origin+'/#g=0123456789abcdef01234567')},0)"); w(p,600); lc.execute("reset role"); lc.execute("select melding,side from gp.feil"); z=lc.fetchall(); ok('feil logges uten innhold',len(z)==1 and 'hemmelig' not in z[0][0] and '0123456789' not in z[0][0],z); errs[:]=[e for e in errs if 'Prøvefeil' not in e]
    print(n[0],'sjekker. FEIL:',errs)
node.kill(); filn.kill()
