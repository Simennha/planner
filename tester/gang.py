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

    p=ny(); w(p); print(errs); reg(p,'kari@example.com','Kari'); w(p,1500); p.screenshot(path='i0.png'); print(p.inner_text('#r-e'),errs); hjem(p)

    AXE=open('/tmp/lf/axe/package/axe.min.js').read()
    def axe(p,n):
        p.evaluate(AXE); r=p.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}).then(r=>r.violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes.slice(0,2).map(x=>x.html.slice(0,140)+' || '+(x.any[0]?.message||'').slice(0,160))]))"); print('AXE',n,json.dumps(r,ensure_ascii=False))
    axe(p,'hjem tom'); print('HJEM TOM:',p.inner_text('body')[:500]); p.screenshot(path='g1.png')
    p.evaluate("location.hash='#nytt'"); w(p,300); axe(p,'nytt'); 
    p.click('#type [data-s="0"]'); N=['Kari']+['Person %d'%i for i in range(2,11)]
    rows='\n'.join(f'{i};Oppgave nummer {i} med litt langt navn;{N[i%10]};{1+i%4};{i-7 if i>20 and i%3==0 else ""}' for i in range(1,201))
    fil(p,'#prosjekt;Bacheloroppgave om vindlast på høye bygg i Oslo og Bergen 2027\n#start;2026-12-01\n#frist;2027-05-20\nid;oppgave;person;dager;avhengig_av\n'+rows); opp(p,'gruppe12'); w(p,1200)
    axe(p,'plan'); p.screenshot(path='g2.png'); print('ms render',p.evaluate("(()=>{const b=document.querySelector('#bls .bl');const t=performance.now();for(let i=0;i<5;i++){dispatchEvent(new Event('resize'))}return (performance.now()-t)/5})()"), 'blokker',p.locator('#bls .bl').count(),'piler',p.locator('#ar path').count())
    t0=time.time() if 'time' in globals() else None
    p.locator('#bls .bl').first.click(position={'x':15,'y':15}); w(p,900); axe(p,'ark'); print('ARK:',p.inner_text('#ark')[:700]); p.screenshot(path='g3.png'); p.keyboard.press('Escape'); w(p,300)
    for f in ('mote','gru','inn'):
        k=p.locator(f'#fane [data-f="{f}"]')
        if k.count(): k.click(); w(p,400); axe(p,f); print(f.upper(),p.inner_text('#plan')[:200],'...',p.inner_text('#set')[:500] if p.is_visible('#set') else '',p.inner_text('#gru')[:500] if p.is_visible('#gru') else '')
    print('faner',p.locator('#fane button').evaluate_all('e=>e.map(x=>x.dataset.f+x.textContent)'))
    p.click('#fane button >> nth=0'); w(p,300)
    # tastatur: kan man flytte og finne fram uten mus?
    # frakoblet
    p.context.set_offline(True); w(p,300); p.unroute('**/*'); p.click('#ny-k'); w(p,300); p.fill('#ny-navn','Frakoblet'); p.click('#ny-ok'); w(p,1500); print('FRAKOBLET note:',p.inner_text('#note'),'| toast:',p.inner_text('#toast') if p.is_visible('#toast') else '','| finnes:',p.locator('#bls .bl:has-text("Frakoblet")').count()); p.screenshot(path='g4.png'); print('felt',p.input_value('#ny-navn'))
    p.context.set_offline(False)
    p.emulate_media(media='print'); p.pdf(path='g5.pdf',format='A4',landscape=True) 
    print('errs',errs)
node.kill()
