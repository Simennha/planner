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
    x=glob.glob('/opt/pw-browsers/chromium-*/*/chrome'); b=pw.chromium.launch(executable_path=x[0] if x else '/usr/bin/google-chrome'); __import__('klokke').frys(b)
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


    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); p.click('#type [data-s="0"]')
    if p.is_checked('#helg'): p.uncheck('#helg')
    fil(p,'#prosjekt;Bjelke\n#start;2026-12-14\n#frist;2027-01-15\nid;oppgave;person;dager;avhengig_av\n1;Alfa;Kari;4;\n2;Beta;Kari;4;\n3;Gamma;Person 2;12;1\n4;Delta;Person 2;3;\n5;Epsilon;Person 3;12;\n6;Zeta;Person 3;4;2'); opp(p,'gruppe12'); w(p,700)
    kode=p.url.split('#')[1]; tk=json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']; hent=lambda:rpc('gp_hent',{'token':tk,'kode':kode})[1]; T=lambda t:next(v for v in hent()['tasks'].values() if v['title']==t)
    B=lambda t,q=p:q.locator(f':is(#bls .bl,#uker .ub):has-text("{t}")').first; txt=lambda t:B(t).get_attribute('aria-label') or B(t).inner_text()
    p.screenshot(path='q1.png',full_page=True); s=p.inner_text('#sum'); print(s); ok('prognose i toppen','Trolig ferdig' in s,s)
    B('Alfa').click(); w(p); t=p.inner_text('#sel'); print(t.replace('\n',' | ')[:400]); ok('arket viser planen og prognosen','Planen var 14. des. til 17. des.' in t and '29. des' in t,t)
    a=B('Alfa').bounding_box(); be=B('Beta').bounding_box(); ok('neste skyves etter',abs(a['x']+a['width']-be['x'])<3,(a,be))
    # sjekkliste
    p.fill('#sj-t','Finne formler'); p.keyboard.press('Enter'); w(p,600); p.fill('#sj-t','Regne ut'); p.keyboard.press('Enter'); w(p,600); p.check('#sj-l [data-sj="0"]'); w(p,700); ok('sjekkliste',[x['ok'] for x in T('Alfa')['sjekk']]==[True,False] and '1 av 2' in B('Alfa').inner_text(),(T('Alfa'),B('Alfa').inner_text()))
    p.click('#sj-l [data-sx="1"]'); w(p,600); ok('punkt fjernes',len(T('Alfa')['sjekk'])==1)
    # flere personer
    p.check('#sel [data-md="m1"]') if p.locator('#sel [data-md="m1"]').count() else p.locator('#sel [data-md]').first.check(); w(p,700); ok('flere på oppgaven',len(T('Alfa')['med'])==1 and 'med' in B('Alfa').inner_text(),(T('Alfa'),B('Alfa').inner_text())); p.screenshot(path='q2.png',full_page=True)
    # tidligst start
    B('Beta').click(); w(p); p.evaluate("()=>{const e=document.querySelector('#e-fra');e.value='2027-01-06';e.dispatchEvent(new Event('change',{bubbles:true}))}"); w(p,800); ok('tidligst start',T('Beta')['fra']=='2027-01-06' and '6. jan' in p.inner_text('#sel'),p.inner_text('#sel')[:300])
    # søk
    p.keyboard.press('Escape'); w(p); p.locator('body').press('/'); w(p); p.keyboard.type('gam'); w(p); ok('søk',p.locator('#sok-l .tr').count()==1 and 'Gamma' in p.inner_text('#sok-l'),p.inner_text('#sok')); p.fill('#sok-t',''); p.select_option('#sok-v','sen'); w(p); ok('filter',0<p.locator('#sok-l .tr').count()<6,p.inner_text('#sok-l')); p.screenshot(path='q3.png'); p.locator('#sok-l .tr').first.click(); w(p); ok('søk åpner oppgaven',p.is_visible('#sel'))
    # fravær
    f0=B('Beta').bounding_box(); fan(p,'gru'); p.evaluate("()=>{document.querySelector('#fr-a').value='2027-01-07';document.querySelector('#fr-b').value='2027-01-08'}"); p.fill('#fr-t','Hytte'); p.click('#fr-f button.b:not([aria-label])'); w(p,900); ok('fravær lagres','Hytte' in p.inner_text('#fr-l'),p.inner_text('#fr')); p.screenshot(path='q4.png',full_page=True); fan(p,'opp'); w(p,500); f1=B('Beta').bounding_box(); ok('fravær gjør oppgaven lengre',f1['width']>f0['width']*1.2,(f0,f1)); ok('fravær vises','Hytte' in p.inner_text('#bort'))
    # milepæl
    fan(p,'inn'); p.fill('#mp-t','Førsteutkast'); p.evaluate("()=>{document.querySelector('#mp-d').value='2027-01-11'}"); p.click('#mp-k'); w(p,900); ok('milepæl lagres',hent()['plan']['milepaeler']==[{'t':'Førsteutkast','d':'2027-01-11'}],hent()['plan']); p.screenshot(path='q5.png',full_page=True); fan(p,'opp'); w(p,500); ok('milepæl vises','Førsteutkast' in p.inner_text('#bort')); p.screenshot(path='q6.png',full_page=True)
    # nettbrudd
    B('Alfa').click(); w(p); p.context.set_offline(True); p.context.unroute('**/*'); p.context.route('**/*',lambda r:r.abort()); p.fill('#sj-t','Uten nett'); p.keyboard.press('Enter'); w(p,600); n1=p.inner_text('#note'); ok('sier fra uten nett','uten nett' in n1,n1); p.context.unroute('**/*'); p.context.route('**/*',serve); p.context.set_offline(False); w(p,1500); ok('lagres når nettet er tilbake',any(x['t']=='Uten nett' for x in T('Alfa')['sjekk']) and not p.inner_text('#note').strip(),p.inner_text('#note'))
    # utskrift
    p.emulate_media(media='print'); p.evaluate("dispatchEvent(new Event('beforeprint'))"); w(p,300); p.screenshot(path='q7.png',full_page=True); z=p.evaluate("[document.querySelector('#cv').scrollWidth,document.querySelector('#box').clientWidth]"); ok('utskrift får plass i bredden',z[0]<=z[1]+2,z); p.evaluate("dispatchEvent(new Event('afterprint'))"); p.emulate_media(media=None); p.pdf(path='q7.pdf',prefer_css_page_size=True); p.emulate_media(media='screen'); w(p)
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(p.url); q.wait_for_selector('#uker .ub'); w(q,600); q.screenshot(path='q8.png',full_page=True); ok('mobil viser milepæl og bredde','Førsteutkast' in q.inner_text('#uker') and bred(q))
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
