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
    x=glob.glob('/opt/pw-browsers/chromium-*/*/chrome'); b=pw.chromium.launch(executable_path=x[0] if x else '/usr/bin/google-chrome'); __import__('klokke').frys(b)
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
    ok('startsiden er ryddig',not any(p.is_visible(i) for i in('#new','#deg','#bli','#bek'))); p.screenshot(path='a1.png')

    p.click('#ny-p'); w(p); p.uncheck('#helg'); d0=p.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()-7);return d.toISOString().slice(0,10)})()")
    fil(p,f'#prosjekt;Labrapport\n#start;{d0}\nid;oppgave;person;dager;avhengig_av\n1;Teori;Kari;4;\n2;Forsøk;Ola;5;\n3;Metode;Per;4;'); opp(p,'bjelke27'); k=p.evaluate('location.hash.slice(1)')
    q=ny(**MOB); reg(q,'ola@example.com','Ola'); hjem(q); q.click('#bli-v'); q.fill('#k-inn',k); q.fill('#k-p','bjelke27'); q.click('#k-ok'); q.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(q)
    p.click('#mote-k'); p.click('#kf-a'); w(p,100); p.fill('#kf-t','Statusmøte'); p.fill('#kf-f input >> nth=0','29-12-26'); p.fill('#kf-s input >> nth=0','05-01-27'); p.click('#kf .p'); p.wait_for_selector('#fin:not([hidden])'); w(p,500)
    ok('dagene får ny farge, uten helg',p.locator('#days .fd').count()==6 and p.locator('#days .pul').count()==6,p.locator('#days .fd').count()); ok('én avstemning om gangen',not p.is_visible('#kf-a')); p.evaluate('scrollTo(0,0)'); w(p,200); p.screenshot(path='b1.png')
    C=lambda s,d,h:s.locator(f'.tim:visible .td[data-d="{d}"] .th[data-h="{h*4}"]'); K=lambda s,d,k:s.locator(f'.tim:visible .td[data-d="{d}"] .th[data-h="{k}"]')
    def mal(s,d1,h1,d2,h2):
        C(s,d1,h1).scroll_into_view_if_needed(); a=C(s,d1,h1).bounding_box(); z=K(s,d2,h2*4+3).bounding_box(); s.mouse.move(a['x']+10,a['y']+5); s.mouse.down(); s.mouse.move(z['x']+12,z['y']+6,steps=7); s.mouse.up(); w(s,1300)
    y0=p.locator('#days').bounding_box()['y']; ok('datobåndet står over blokkene',y0<p.locator('#bls .bl').first.bounding_box()['y'])
    p.locator('#days .fd').first.click(); w(p,500); ok('alle dagene kan fylles ut samtidig',not p.is_visible('#bls .bl') and p.locator('#tim-p .td').count()==6 and p.locator('#tim-p .th').count()==288 and p.locator('#tim-p .tx').count()>0 and p.locator('#tim-p .tl span').all_inner_texts()[0]=='08')
    mal(p,'2026-12-29',2,'2026-12-31',4)
    c.execute('reset role'); c.execute("select tider from gp.finn_svar"); td=c.fetchone()[0]; c.execute('set role anon'); ok('dra maler 10 til 13 over tre dager',td=={f'2026-12-{x}':'0'*8+'1'*12+'0'*28 for x in(29,30,31)},td); ok('ingen grønn ramme med bare ett svar',p.locator('.td.best').count()==0)
    p.click('#fin [data-t="ferdig"]'); w(p,1200); ok('ferdig svarer nei på resten',p.locator('#days .pul').count()==0 and p.locator('#days .fd').count()==6 and p.is_visible('#bls .bl')); p.click('#fin [data-t="svar"]'); w(p,300)
    akt(q); w(q,300); ok('andre blir spurt', 'Merk når jeg kan' in q.inner_text('#fin')); q.click('#fin [data-t="svar"]'); w(q,600); ok('mobil passer',bred(q)); 
    for k in range(12,20): K(q,'2026-12-30',k).scroll_into_view_if_needed(); a=K(q,'2026-12-30',k).bounding_box(); q.touchscreen.tap(a['x']+10,a['y']+8); w(q,60)
    w(q,1300)
    t=q.inner_text('#tid-b').replace('\n',' '); ok('trykk med finger velger kvarter, beste tid er overlappet','onsdag 30. des. 11.00 til 12.00, 2 av 2 kan' in t,t); o=q.locator('.td.best'); ok('beste dag og tid får grønn ramme',o.count()==1 and o.get_attribute('data-d')=='2026-12-30' and o.locator('.to').evaluate('e=>[e.style.top,e.style.height]')==['240px','160px'] and q.locator('#days .fd.best').count()==1); ok('ser hvem som kan','Kari, Ola kan' in q.inner_text('#tid-w') or 'Ola, Kari kan' in q.inner_text('#tid-w'),q.inner_text('#tid-w')); q.evaluate("document.getElementById('box').scrollIntoView()"); q.screenshot(path='b2.png'); ok('medlem kan ikke velge tid',q.locator('#tid-b [data-v]').count()==0)
    q.locator('#days .fd').nth(5).click(); w(q,1200); ok('trykk på dato tar hele dagen',q.locator('#tim-p .td').nth(5).locator('.ja').count()==48); q.click('#fin [data-t="lukk"]'); w(q,300); ok('planen er tilbake',q.locator('#uker .ub').first.is_visible())
    akt(p); w(p,300); p.evaluate("document.getElementById('box').scrollIntoView()"); p.screenshot(path='b3.png'); f=p.locator('#days .fd').evaluate_all("e=>e.map(x=>x.style.backgroundColor)"); print(f); ok('dagene får farge etter rang',f[1]=='rgb(96, 178, 134)' and len(set(f))>=3,f); C(p,'2027-01-05',0).focus(); p.keyboard.press('ArrowDown'); p.keyboard.press(' '); w(p,1200); ok('tastatur virker',K(p,'2027-01-05',1).get_attribute('aria-pressed')=='true')
    p.locator('#tid-b [data-v]').first.click(); p.wait_for_selector('#me-n'); w(p,500); ok('valgt tid blir møte',p.input_value('#me-a > input')=='11:00' and p.input_value('#me-a dato-felt input >> nth=0')=='30-12-26' and p.input_value('#me-t')=='Statusmøte' and p.locator('#days .fd:visible').count()==0,p.input_value('#me-a > input')); akt(q); ok('avstemningen er borte hos andre',not q.is_visible('#fin'))
    # frittstående
    p.click('#hjem'); hjem(p); p.click('#avt-n'); w(p); p.screenshot(path='b4.png'); p.fill('#af-t','Kaffe'); p.fill('#af-f input >> nth=0','01-01-27'); p.fill('#af-s input >> nth=0','05-01-27'); w(p,200); ok('utkastet viser alle dagene, også helg',p.locator('#af-c .fd').count()==5 and p.locator('#tim-u .td').count()==5 and p.locator('#af input[type=checkbox]').count()==0); f1=p.locator('#af-t').bounding_box(); f2=p.locator('#af-c').bounding_box(); ok('tidslinjen er til høyre',f2['x']>f1['x']+f1['width'] and abs(f1['y']-f2['y'])<60,(f1,f2)); mal(p,'2027-01-01',1,'2027-01-01',4); p.click('#af-c .fd >> nth=1'); p.click('#af-c .fd >> nth=1'); w(p,200); p.screenshot(path='u1.png',full_page=True); p.fill('#af-s input >> nth=0','04-01-27'); p.press('#af-s input >> nth=0','Tab'); w(p,200); ok('svarene beholdes når datoene endres',p.locator('#af-c .fd').count()==4 and [x.split('\n')[-1] for x in p.locator('#af-c .fd').all_inner_texts()][:2]==['Kan','Kan ikke'],p.locator('#af-c .fd').all_inner_texts()); p.fill('#af-s input >> nth=0','05-01-27'); p.press('#af-s input >> nth=0','Tab'); p.set_viewport_size({'width':390,'height':844}); w(p,300); p.screenshot(path='u2.png',full_page=True); ok('utkastet på mobil',bred(p)); p.set_viewport_size({'width':1280,'height':900}); p.click('#af .p'); p.wait_for_selector('#avt-u'); w(p,300); ok('egne tider følger med',p.locator('#avt-c .fd:not(.pul)').count()==2,p.locator('#avt-c .fd').all_inner_texts()); w(p,400); u2=p.input_value('#avt-u'); ok('avtale med lenke',p.locator('#avt-c .fd').count()==5 and p.locator('#tim-a .td').count()==5,u2); p.click('#avt-c .fd >> nth=2'); w(p,1200); p.evaluate('scrollTo(0,0)'); p.screenshot(path='b5.png')
    g=ny(u2,**MOB); g.wait_for_selector('#avt-g:not([hidden])'); w(g,400); ok('gjest må skrive navn',g.locator('#tim-a .th').first.is_disabled() and g.inner_text('#title')=='Kaffe'); g.screenshot(path='b6.png'); g.fill('#avt-gn','Mormor'); g.click('#avt-g .b'); w(g,700); ok('navnet er nok',g.locator('#tim-a .th').first.is_enabled() and not g.is_visible('#avt-g')); mal(g,'2027-01-01',1,'2027-01-01',1); g.screenshot(path='b9.png'); g.reload(); w(g,900); ok('gjesten huskes i avtalen','Mormor' in g.inner_text('#avt-b') and not g.is_visible('#avt-g'),g.inner_text('#avt-b')); ok('gjest er ikke logget inn i appen',g.evaluate("localStorage.getItem('gp-bruker')") in (None,'')); ok('mobil passer avtale',bred(g))
    q.goto(u2); q.wait_for_selector('#avt-c .fd'); w(q,600); ok('bruker slipper å skrive navn',not q.is_visible('#avt-g') and q.locator('#tim-a .th').first.is_enabled()); q.click('#tid [data-t="ferdig"]'); w(q,1200); ok('ferdig i avtalen',q.locator('#avt-d .pul').count()==0 and 'lagret' in q.inner_text('#note'))
    p.wait_for_timeout(8500); t=p.inner_text('#tid-b').replace('\n',' '); ok('eier ser svarene fortløpende','09.00 til 10.00, 2 av 3 kan' in t,t); p.locator('#tid-b [data-v]').first.click(); w(p,900); t=p.inner_text('#avt-h'); ok('tiden er satt','fredag 1. jan., kl. 09.00 til 10.00' in t,t); p.screenshot(path='b7.png')
    with p.expect_download() as d: p.click('#avt-h [data-t="ics"]')
    f=open(d.value.path(),newline='').read(); ok('kalenderfil for avtale','DTSTART:20270101T080000Z' in f,f); ok('Outlook-lenke uten pluss','+' not in p.locator('#avt-h a').nth(1).get_attribute('href'))
    g.reload(); w(g,900); ok('gjest ser tiden','09.00 til 10.00' in g.inner_text('#avt-h') and not g.is_visible('#tid'))
    p.click('#hjem'); hjem(p); w(p); ok('avtalen ligger på forsiden','Kaffe' in p.inner_text('#avt-l') and '3 har svart' in p.inner_text('#avt-l'),p.inner_text('#avt-l')); p.screenshot(path='b8.png',full_page=True); p.click('#avt-l button'); p.wait_for_selector('#avt-h h2'); p.click('#avt-b [data-t="slett"]'); p.click('#avt-b [data-t="slett"]'); hjem(p); g.reload(); w(g,900); ok('slettet avtale sier fra','finnes ikke' in g.inner_text('#note'),g.inner_text('#note'))
    c.execute('reset role'); c.execute('select count(*) from gp.users where gjest'); n2=c.fetchone()[0]; c.execute('set role anon'); ok('gjester ryddes',n2==0,n2)
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
