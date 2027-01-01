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


    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); p.click('#type [data-s="0"]')
    if p.is_checked('#helg'): p.uncheck('#helg')
    fil(p,'#prosjekt;Bjelke\n#start;2027-01-04\n#frist;2027-02-12\nid;oppgave;person;dager;avhengig_av\n1;Alfa;Kari;4;\n2;Beta;Kari;4;\n3;Gamma;Kari;3;\n4;Delta;Kari;2;\n5;Epsilon;Person 2;5;'); opp(p,'gruppe12'); w(p,700)
    kode=p.url.split('#')[1]; tk=json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']; hent=lambda:{t['title']:t for t in rpc('gp_hent',{'token':tk,'kode':kode})[1]['tasks'].values()}; B=lambda t,q=p:q.locator(f'#bls .bl:has-text("{t}")').first
    def pos(q=p): return {t:(round(b['x']),round(b['width'])) for t in('Alfa','Beta','Gamma','Delta') for b in [B(t,q).bounding_box()]}
    P0=pos(); D=(P0['Beta'][0]-P0['Alfa'][0])/4; dag=lambda P:{t:round((P[t][0]-P0['Alfa'][0])/D,1) for t in P}
    def dra(t,d,slipp=True):
        b_=B(t).bounding_box(); x,y=b_['x']+20,b_['y']+b_['height']-12; p.mouse.move(x,y); p.mouse.down(); p.mouse.move(x+d*D/2,y,steps=4); p.mouse.move(x+d*D,y,steps=4)
        if slipp: p.mouse.up(); w(p,900)
    dra('Delta',3); ok('siste blokk starter 3 dager senere',dag(pos())=={'Alfa':0,'Beta':4,'Gamma':8,'Delta':14} and hent()['Delta']['fra']=='2027-01-22',(dag(pos()),hent()['Delta']))
    dra('Alfa',1); ok('opptatt plass avvises stille',dag(pos())['Alfa']==0 and dag(pos())['Beta']==4 and hent()['Alfa']['fra']=='' and not p.is_visible('#toast') or 'Delta' in p.inner_text('#toast'),(dag(pos()),p.inner_text('#note')))
    dra('Gamma',2); ok('midtblokk inn i mellomrommet, de andre står',dag(pos())=={'Alfa':0,'Beta':4,'Gamma':10,'Delta':14},dag(pos()))
    dra('Gamma',2,False); w(p,150); p.mouse.up(); w(p,700); ok('for langt avvises',dag(pos())['Gamma']==10,dag(pos()))
    p.screenshot(path='l1.png')
    b_=B('Gamma').bounding_box(); x,y=b_['x']-D,b_['y']+20; p.mouse.dblclick(x,y); w(p,600); p.keyboard.press('Escape'); w(p,300); ok('dobbelttrykk i mellomrom flytter ikke blokker',dag(pos())=={'Alfa':0,'Beta':4,'Gamma':10,'Delta':14},dag(pos()))
    dra('Gamma',-2); dra('Delta',-2)
    dra('Gamma',1); dra('Gamma',-1); ok('tilbake inntil blir uten dato',dag(pos())['Gamma']==8 and hent()['Gamma']['fra']=='' and dag(pos())['Delta']==12,(dag(pos()),hent()['Gamma']))
    dra('Alfa',5); ok('forbi midten bytter rekkefølge',dag(pos())['Beta']==0 and dag(pos())['Alfa']==4 and dag(pos())['Delta']==12,dag(pos()))
    dra('Delta',-4); d=dag(pos()); ok('Delta foran Gamma, uten gammel dato',d['Delta']<d['Gamma'] and hent()['Delta']['fra']=='',d)
    ok('ingen feilmelding',not p.inner_text('#note').strip())
    dra('Gamma',3); P=dag(pos()); e0=hent()['Delta']['days']; h=B('Delta').locator('.hk'); B('Delta').hover(); hb=B('Delta').bounding_box(); kx,ky=hb['x']+hb['width']-4,hb['y']+hb['height']/2
    p.mouse.click(kx,ky); w(p,700); ok('ett trykk på kanten endrer ikke',hent()['Delta']['days']==e0); p.mouse.dblclick(kx,ky); w(p,900); q1=pos(); ok('dobbelttrykk på kanten fyller til neste',abs(q1['Delta'][0]+q1['Delta'][1]-q1['Gamma'][0])<=4 and hent()['Delta']['days']>e0 and dag(q1)['Gamma']==P['Gamma'],(dag(q1),hent()['Delta'])); hb=B('Gamma').bounding_box(); g0=hent()['Gamma']['days']; p.mouse.dblclick(hb['x']+hb['width']-4,hb['y']+20); w(p,700); ok('siste blokk har ikke noe å fylle',hent()['Gamma']['days']==g0 and not hent()['Gamma']['done'])
    ok('utvidet blokk er ikke merket ferdig',not hent()['Delta']['done'])
    B('Gamma').hover(); dra('Gamma',1)
    # et vanlig medlem kan ikke tette andres rad, og mobil virker i ukevisningen
    dra('Gamma',2); d=dag(pos()); m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(p.url); q.wait_for_selector('#uker .ub'); w(q,600)
    fra=hent()['Gamma']['fra']; q.locator('#uker .ub:has-text("Gamma")').first.scroll_into_view_if_needed(); s_=q.evaluate("""()=>{const u=[...document.querySelectorAll('#uker .ub')].find(e=>e.textContent.includes('Gamma')),l=u.closest('.ul').getBoundingClientRect(),b=u.getBoundingClientRect();return {x:b.x,y:b.y+15,w:l.width/5,lx:l.x}}"""); x=s_['x']-s_['w']/2
    if x<s_['lx']: x=None
    print('fra',fra,s_,x)
    q.screenshot(path='l2.png',full_page=True)
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
