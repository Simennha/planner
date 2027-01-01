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
    elif u.endswith('.png'): r.fulfill(path=u.split('/')[-1],content_type='image/png')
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


    import os
    D=os.environ.get('UT','/tmp/felt/'); os.makedirs(D,exist_ok=True)
    def ta(p,n,full=False): w(p,300); p.screenshot(path=D+n+'.png',full_page=full)
    def runde(p,pre,mob=False):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('[data-o="tomt"]'); w(p,300); p.fill('#b-a input','11-01-27'); p.fill('#b-b input','12-02-27'); p.locator('#b-b input').first.press('Tab'); ta(p,pre+'nytt1'); p.click('[data-o="mal"]'); ta(p,pre+'nytt2')
        p.click('[data-o="tomt"]'); w(p,300); p.locator('#b-b input').first.press('Tab'); w(p); p.click('#np-k'); p.fill('#np-t','Labrapport'); p.fill('#np-p','gruppe12'); ta(p,pre+'nytt3',True); p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)
        p.click('#ny-k'); w(p); p.fill('#ny-navn','Stavkrefter'); ta(p,pre+'ny'); p.click('#ny-ok'); w(p); p.click('#ark-x'); w(p); p.locator('.ub:visible,.bl:visible').first.click(); w(p)
        ta(p,pre+'opp',mob)
        p.click('#ark-x'); w(p); [(p.is_visible('#ny-navn') or p.click('#ny-k'),w(p),p.fill('#ny-navn',x),p.click('#ny-ok'),w(p)) for x in('Laster','Nedbøyning','Diskusjon')]; p.click('#ark-x'); w(p)
        if p.is_visible('#sok-k'): p.click('#sok-k'); ta(p,pre+'sok'); p.click('#ark-x')
        p.click('#mote-k'); w(p); p.is_visible('#mn-t') or p.click('#mn-v'); w(p); p.fill('#mn-t','Statusmøte'); ta(p,pre+'mote1'); p.fill('#mn-a dato-felt input','13-01-27'); p.locator('#mn-a>input').fill('12:15'); p.click('#m-n .p'); w(p,600); 
        ta(p,pre+'mote2'); p.click('#ark-x')
        fan(p,'gru'); ta(p,pre+'gru',True); fan(p,'inn'); ta(p,pre+'inn',True)
        p.click('#hjem'); hjem(p); ta(p,pre+'hjem',True); p.evaluate("location.hash='#profil'"); w(p,600); ta(p,pre+'prof',True)
        print(pre,bred(p),errs)
    S=dict(viewport={'width':320,'height':640},has_touch=True,is_mobile=True)
    p=ny(**S); ta(p,'x-inn'); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); p.click('[data-o="prompt"]'); ta(p,'x-prompt',True); p.click('[data-o="tomt"]'); w(p); p.fill('#b-a input','11-01-27'); p.fill('#b-b input','12-02-27'); p.locator('#b-b input').first.press('Tab'); w(p); p.click('#np-k'); p.fill('#np-t','Labrapport'); p.fill('#np-p','gruppe12'); p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p); p.click('#ny-k'); w(p); p.fill('#ny-navn','Laster'); ta(p,'x-ny'); p.click('#ny-ok'); w(p); p.click('#ark-x'); w(p); fan(p,'inn'); ta(p,'x-set',True); fan(p,'gru'); ta(p,'x-gru',True); print(bred(p),errs)
node.kill()
