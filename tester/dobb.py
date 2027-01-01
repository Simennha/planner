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
    u=r.request.url.split('#')[0].split('?')[0]; f={url:('index.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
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
    rad=lambda p:p.evaluate("Object.fromEntries([...document.querySelectorAll('#rows .who')].map(w=>[w.querySelector('b').textContent,[...document.querySelectorAll('#bls .bl')].filter(b=>Math.abs(parseFloat(b.style.top)-parseFloat(w.style.top)-28)<3).sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left)).map(b=>b.querySelector('b').textContent)]))")
    bred=lambda p:p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    def fil(p,t,n='plan.csv'): p.set_input_files('#i-f',{'name':n,'mimeType':'text/csv','buffer':t.encode()}); w(p,250)
    def opp(p,pw='gruppe12',navn=None):
        p.click('#np-k'); 
        if navn: p.fill('#np-t',navn)
        if pw and not p.is_visible('#np-p'): p.click('#type [data-s="0"]')
        if pw: p.fill('#np-p',pw)
        p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])')
    # brukerens eget prosjekt
    fil(p,'#prosjekt;Bjelke\n#start;2026-12-22\n#frist;2027-01-15\nid;oppgave;person;dager;avhengig_av;beskrivelse;ferdig;frist\n1;Teori og formler;Kari;4;;;ja;\n2;Kontroll av data;Kari;3;7;;;\n3;Forventet resultat;Kari;4;1;;;\n4;Usikkerhet;Kari;4;5;;;\n9;Gjennomlesning;Kari;2;8,13;;;\n5;Forsøksplan;Person 2;4;;;ja;\n6;Gjennomføre forsøk;Person 2;4;5;;;\n7;Databehandling;Person 2;4;6;;;\n8;Diskusjon;Person 2;3;3,4,7;;;\n10;Mal;Person 3;4;;;;\n11;Teorikapittel;Person 3;4;1;;;\n12;Metodekapittel;Person 3;4;6,5;;;\n13;Sammenstilling;Person 3;3;12;;;'); opp(p,'gruppe12')
    K=lambda n:p.locator(f':is(#bls .bl,#uker .ub):has-text("{n}")').get_attribute('class')
    D=lambda n:p.locator(f':is(#bls .bl,#uker .ub):has-text("{n}")').dblclick(position={'x':20,'y':30})
    D('Usikkerhet'); w(p,700); ok('blå blir ferdig','k-done' in K('Usikkerhet'),K('Usikkerhet'))
    X=lambda n:p.locator(f'#bls .bl:has-text("{n}")').evaluate('e=>parseFloat(e.style.left)'); R=lambda:p.evaluate("[...document.querySelectorAll('#bls .bl')].map(e=>[e.querySelector('b').textContent,e.style.left,e.style.width]).sort()"); e1=R(); D('Usikkerhet'); w(p,700); ok('og kan åpnes igjen','k-blue' in K('Usikkerhet')); ok('det som venter på den, flytter seg bakover igjen',dict((a,b) for a,b,_ in R())!=dict((a,b) for a,b,_ in e1)); D('Usikkerhet'); w(p,700); ok('ferdig igjen gir samme plan',all(a[0]==b[0] and abs(float(a[1][:-2])-float(b[1][:-2]))<1 for a,b in zip(e1,R())),(e1,R())); p.screenshot(path='/tmp/fremtid.png')
    ok('ingen ferdig foran i raden',X('Kontroll')<X('Usikkerhet')); p.reload(); p.wait_for_selector('#bls .bl:visible'); w(p,900); ok('lagret','k-done' in K('Usikkerhet') and X('Kontroll')<X('Usikkerhet'))
    D('Gjennomføre'); w(p,700); ok('andres grønne blir ikke ferdig','k-done' not in K('Gjennomføre'),K('Gjennomføre'))
    p.click(':is(#bls .bl,#uker .ub):has-text("Kontroll")',position={'x':20,'y':30}); w(p,700); p.click(':is(#bls .bl,#uker .ub):has-text("Kontroll")',position={'x':20,'y':30}); w(p,500); ok('to rolige trykk gjør ingenting','k-done' not in K('Kontroll'))
    w(p,500); D('Kontroll'); w(p,900); ok('dobbelttrykk gjør ferdig','k-done' in K('Kontroll'),K('Kontroll')); p.click('#a-undo'); w(p,900); ok('kan angres','k-done' not in K('Kontroll'))
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.goto(p.url); q.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(q,600)
    x=q.locator(':is(#bls .bl,#uker .ub):has-text("Kontroll")'); x.scroll_into_view_if_needed(); a=x.bounding_box(); q.touchscreen.tap(a['x']+20,a['y']+30); w(q,120); q.touchscreen.tap(a['x']+20,a['y']+30); w(q,900); ok('virker med finger','k-done' in x.get_attribute('class'),x.get_attribute('class')); print(errs)
node.kill()
