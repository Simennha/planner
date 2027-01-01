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
        k=k or dict(viewport={'width':1280,'height':900}); q=b.new_context(accept_downloads=True,timezone_id='Europe/Oslo',**k); q.clock.set_fixed_time('2026-12-28T10:00:00+01:00'); q.route('**/*',serve); q.grant_permissions(['clipboard-read','clipboard-write']); p=q.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(u); return p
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
    def imp(t,navn,lim=False):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p,150)
        if lim: p.click('[data-o="lim"]'); p.fill('#lim-t',t); p.click('#lim-k')
        else: fil(p,t,navn)
        w(p,250); r=p.inner_text('#i-c').replace('\n',' | ')+' ## '+p.inner_text('#i-s')+p.inner_text('#i-e'); return r
    ut=lambda:(p.click('#hjem'),hjem(p),w(p,150))
    r=imp(json.dumps({'kind':'tasks#taskLists','items':[{'title':'Skole','items':[{'title':'Øving 4 <b>','status':'needsAction','due':'2027-01-20T00:00:00Z'},{'title':'Gammel','status':'completed'}]},{'title':'Hjem','items':[{'title':'Vaske','status':'needsAction'}]}]}),'Tasks.json'); ok('Google Tasks',all(x in r for x in('Øving 4 <b>','Skole, frist 20. jan.','Vaske','Hjem')) and 'Gammel' not in r and '2 oppgaver' in r,r); p.screenshot(path='i1.png'); opp(p,None); ok('lista blir prosjekt','Vaske' in p.inner_text('#bls')); ut()
    r=imp('"Subject","Start Date","Due Date","Status"\r\n"Rapport, del 1","","1/25/2027","Not Started"\r\n"Ferdig ting","","1/2/2027","Complete"\r\n','todo.CSV'); ok('Outlook-CSV på engelsk','Rapport, del 1 | frist 25. jan.' in r and 'Ferdig ting' not in r,r); ut()
    r=imp('Emne;Forfallsdato;Status\nLese;05.02.2027;Ikke startet\n','todo.csv'); ok('Outlook-CSV på norsk','frist 5. feb.' in r,r); ut()
    r=imp('BEGIN:VCALENDAR\r\nBEGIN:VTODO\r\nSUMMARY:Kjøpe papir\\, A3\r\nDUE;VALUE=DATE:20270111\r\nEND:VTODO\r\nBEGIN:VTODO\r\nSUMMARY:Gjort\r\nSTATUS:COMPLETED\r\nEND:VTODO\r\nEND:VCALENDAR\r\n','p.ics'); ok('Apple .ics','Kjøpe papir, A3 | frist 11. jan.' in r and 'Gjort' not in r,r); ut()
    r=imp('☐ Labrapport 15.01.27\n- [ ] Lese kapittel 3\n- [x] Ferdig\n2) Øving','',True); ok('limt liste',all(x in r for x in('Labrapport | frist 15. jan.','Lese kapittel 3 | uten frist','Øving')) and 'Ferdig' not in r and '3 oppgaver' in r,r); ut()
    r=imp('{ødelagt','x.json'); ok('ødelagt fil sier fra','Fant ingen åpne oppgaver' in r,r); ut()
    # effekter
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); p.click('#type [data-s="0"]'); p.uncheck('#helg'); fil(p,'#prosjekt;Bjelke\n#start;2026-12-28\n#frist;2027-01-15\nid;oppgave;person;dager;avhengig_av\n1;Alfa;Kari;4;\n2;Beta;Kari;4;\n3;Gamma;Person 2;5;1\n4;Delta;Person 2;3;'); opp(p,'gruppe12'); w(p,600); B=lambda t:p.locator(f'#bls .bl:has-text("{t}")')
    hd=p.locator('#ar path').nth(2).get_attribute('transform'); y=float(re.search(r'translate\(\S+ (\S+?)\)',hd)[1]); g=B('Gamma').bounding_box(); cv=p.locator('#cv').bounding_box(); ok('pilen peker på den som venter',abs(cv['y']+y-g['y'])<2,(hd,g,cv))
    a=B('Alfa').bounding_box(); p.mouse.move(a['x']+a['width']-3,a['y']+20); w(p,400); ok('dagmarkør',p.is_visible('#sikt')); ok('sporing toner ned resten',B('Beta').evaluate("e=>e.classList.contains('svak')") and not B('Gamma').evaluate("e=>e.classList.contains('svak')")); p.screenshot(path='i2.png'); D=a['width']/4; p.mouse.down(); p.mouse.move(a['x']+a['width']+2*D,a['y']+20,steps=8); w(p,250); p.screenshot(path='i3.png'); ok('løpende datoer','6 dager' in p.inner_text('#maal'),p.inner_text('#maal')); p.mouse.up(); w(p,1000); t=p.inner_text('#toast'); a2=B('Alfa').bounding_box(); ok('drakant endrer varighet',abs(a2['width']-6*D)<4 and not p.is_visible('#maal'),(a2,D)); p.click('#angre'); w(p,900); ok('kan angres',abs(B('Alfa').bounding_box()['width']-4*D)<4)
    ids=c.execute('reset role'); c.execute("select count(*) from gp.tasks") if False else None; c.execute('set role anon')
    # dobbelttrykk og gjenåpning
    B('Alfa').dblclick(position={'x':20,'y':15}); w(p,900); ok('dobbelttrykk = ferdig','k-done' in B('Alfa').get_attribute('class')); B('Alfa').dblclick(position={'x':20,'y':15}); w(p,900); ok('dobbelttrykk igjen åpner','k-done' not in B('Alfa').get_attribute('class')); p.keyboard.press('Escape'); u0=p.url
    m=b.new_context(**MOB,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(u0); q.wait_for_selector('#uker .ub'); w(q,500); ok('uker uten piler på mobil',not q.is_visible('#box') and bred(q)); cd=m.new_cdp_session(q)
    U=lambda t:q.locator(f'#uker .ub:has-text("{t}")').first; q.locator('#uker').scroll_into_view_if_needed(); U('Beta').scroll_into_view_if_needed(); print(rad(q)); s0=U('Delta').bounding_box(); L=q.locator('#uker .ul').nth(0).bounding_box()
    def tch(ty,x,y): cd.send('Input.dispatchTouchEvent',{'type':ty,'touchPoints':[] if ty=='touchEnd' else [{'x':x,'y':y}]})
    q.evaluate("document.querySelector('#uker .ub').scrollIntoView({block:'center'})"); w(q,200); s0=U('Delta').bounding_box(); L=q.locator('#uker .ul').nth(0).bounding_box(); L['y']+=0; tch('touchStart',s0['x']+15,s0['y']+15); w(q,450); ok('blokken løftes',q.locator('.ub.spok').count()==1); 
    for i in range(1,7): tch('touchMove',s0['x']+15+(L['x']+20-s0['x']-15)*i/6,s0['y']+15+(L['y']+20-s0['y']-15)*i/6); w(q,40)
    q.screenshot(path='i4.png'); tch('touchEnd',0,0); w(q,900); r=rad(q); print(r); ok('hold og dra i ukevisningen','Delta' in r['Kari (du)'] and q.locator('.ub.spok').count()==0,r)
    akt(p); w(p,300); p.screenshot(path='i6.png'); ok('andre ser flyttingen','Delta' in rad(p)['Kari (du)'],rad(p))
    U('Beta').click(); w(q,700); q.select_option('#e-krav',label='Gamma ([Person 2])'); w(q,600); ok('avhengighet på mobil',q.locator('[data-kx]').count()==1); q.screenshot(path='i5.png'); q.locator('[data-kx]').first.click(); w(q,600); ok('og fjernes',q.locator('[data-kx]').count()==0)
    # kommentar og kalender
    q.fill('#k-t','Husk <i>enheter</i>'); q.click('#k-f button'); w(q,600); ok('kommentar','Husk <i>enheter</i>' in q.inner_text('#k-l')); p.click('#hjem'); hjem(p); p.evaluate("location.hash='#profil'"); w(p,500); print(p.inner_text('#kal-v')); p.locator('#kal-v button').first.click(); w(p,500); v=p.locator('#kal-v input').first.input_value() if p.locator('#kal-v input').count() else p.inner_text('#kal-v'); ok('kalendernøkkel','kalender?n=' in v,v)
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
