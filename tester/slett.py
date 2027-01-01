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
    os.makedirs('/tmp/sl',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/sl/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def lag(navn,rader):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); fil(p,f"#prosjekt;{navn}\n#start;{iso(-3)}\n#frist;{iso(30)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n"+rader); opp(p,'gruppe12'); w(p,500)
    lag('Bru','1;Laster;Kari;5;;Finn;A|B\n2;Geometri;Ola;6;;;\n3;Stavkrefter;Kari;5;1|2;;\n4;Rapport;Kari;4;3;;\n5;Annet;Ola;4;1;;\n')
    p.click('#mote-k'); w(p); p.is_visible('#mn-t') or p.click('#mn-v'); p.fill('#mn-t','Statusmøte'); dd=(dt.date.today()+dt.timedelta(5)); p.fill('#mn-a dato-felt input',dd.strftime('%d-%m-%y')); p.locator('#mn-a>input').fill('12:15'); p.click('#m-n .p'); w(p,700); p.click('#ark-x'); w(p)
    lag('Fabrikk','1;Tegning;Kari;6;;;\n2;Regne;Kari;6;1;;\n'); p.click('#hjem'); hjem(p); w(p,800)
    T=lambda n,q=None:(q or p).locator(f':is(#alt-c .bl,#alt-u .ub):has-text("{n}")').first
    hent=lambda k:p.evaluate("k=>fetch('https://uvzfpmkpmbllqqbctvzh.supabase.co/rest/v1/rpc/gp_hjem',{method:'POST',body:JSON.stringify({token:JSON.parse(localStorage.getItem('bruker')||localStorage.getItem('gp-bruker')||'{}').token})}).then(r=>r.json()).then(j=>j)",k)
    lk.cursor(); 
    def db_():
        lc.execute('reset role'); lc.execute("select t.data->>'title' from gp.tasks t"); r=[x[0] for x in lc.fetchall()]; lc.execute('set role service_role'); return r
    # startsiden
    T('Tegning').click(position={'x':20,'y':30}); p.wait_for_selector('#ark:not([hidden])'); w(p,400); p.keyboard.press('Delete'); w(p,700); ok('hjem: egen avhengighet stopper','Tegning' in db_() and 'fjern avhengigheten først' in p.inner_text('#note') and '«Regne»' in p.inner_text('#note'),p.inner_text('#note'))
    T('Regne').click(position={'x':20,'y':30}); w(p,600); p.locator('#sel [data-kx]').first.click(); w(p,800); T('Tegning').click(position={'x':20,'y':30}); w(p,700); p.keyboard.press('Delete'); w(p,1000); ok('hjem: slettes når avhengigheten er fjernet','Tegning' not in db_() and T('Tegning').count()==0 and p.is_hidden('#ark') and not p.inner_text('#note').strip(),(db_(),p.inner_text('#note')))
    p.click('#angre'); w(p,1000); ok('hjem: kan angres','Tegning' in db_() and T('Tegning').count()==1,db_())
    T('Regne').click(position={'x':20,'y':30}); w(p,600); p.click('#a-del'); w(p,900); ok('hjem: knappen lagres også','Regne' not in db_(),db_()); p.click('#angre'); w(p,900)
    T('Laster').click(position={'x':20,'y':30}); w(p,900); p.keyboard.press('Delete'); w(p,700); ok('hjem: andre venter på den','Laster' in db_() and 'andre venter' in p.inner_text('#note') and 'Annet' in p.inner_text('#note'),p.inner_text('#note')); ta(p,'1')
    # prosjektsiden
    p.click('#alt .pn:has-text("Bru")'); p.wait_for_selector('#fane:not([hidden]) button'); w(p,900); B=lambda n:p.locator(f'#bls .bl:has-text("{n}")')
    B('Rapport').click(position={'x':20,'y':30}); p.keyboard.press('Delete'); w(p,900); ok('slett rett etter trykk','Rapport' not in db_() and B('Rapport').count()==0 and p.is_hidden('#ark'),db_()); p.keyboard.press('Control+z'); w(p,900); ok('Ctrl+Z','Rapport' in db_() and B('Rapport').count()==1)
    B('Rapport').click(position={'x':20,'y':30}); w(p,600); p.click('#e-title'); p.keyboard.press('End'); p.keyboard.press('Backspace'); w(p,300); ok('sletter ikke mens man skriver',p.input_value('#e-title')=='Rappor' and 'Rapport' in db_()); p.fill('#e-title','Rapport'); p.click('#ark-x'); w(p,400)
    B('Stavkrefter').click(position={'x':20,'y':30}); w(p,600); p.keyboard.press('Delete'); w(p,500); ok('prosjekt: egen venter','Stavkrefter' in db_() and '«Rapport»' in p.inner_text('#note'),p.inner_text('#note')); p.click('#ark-x'); w(p,300)
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
