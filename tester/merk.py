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
    os.makedirs('/tmp/mk',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/mk/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])')
    csv=f"#prosjekt;Bru\n#start;{iso(0)}\n#frist;{iso(20)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;frist\n1;Laster;Kari;3;;;{iso(3)}\n2;Rapport;Kari;3;;;\n3;Geometri;Ola;4;;;{iso(3)}\n"
    fil(p,csv); opp(p,'gruppe12'); w(p,600)
    T=lambda p,n:p.locator(f':is(#bls .bl,#uker .ub):has-text("{n}")')
    H=lambda p:p.evaluate("Object.values(D).length") if 0 else None
    ok('ferdig dagen før fristen går opp','feil' not in T(p,'Laster').get_attribute('class'),T(p,'Laster').get_attribute('class')); ok('ferdig på fristdagen går ikke opp','feil' in T(p,'Geometri').get_attribute('class')); ok('teksten sier det','må være ferdig' in p.inner_text('#ikke') or p.click('#ikk-t') or 'må være ferdig' in p.inner_text('#ikke'),p.inner_text('#ikke'))
    g=T(p,'Laster').bounding_box(); D=(g['width']+2)/3; x0=g['x']-1; y=g['y']+20; X=lambda d:x0+d*D+D/2; Y2=T(p,'Geometri').bounding_box()['y']+20
    dagb=lambda n:(round((T(p,n).bounding_box()['x']-x0)/D),round((T(p,n).bounding_box()['width']+2)/D))
    p.mouse.click(X(8),y); w(p,200); print(p.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return [e.id,e.className,e.tagName,e.parentNode.id,innerHeight,document.querySelector('#merk').outerHTML]}",[X(8),y]),y,errs); ok('ett trykk merker én dag',p.is_visible('#merk') and abs(p.locator('#merk').bounding_box()['width']-D+2)<2); w(p,500)
    p.mouse.move(X(7),y); p.mouse.down(); p.mouse.move(X(8),y,steps=4); p.mouse.move(X(9),y,steps=4); p.mouse.up(); w(p,300); mb=p.locator('#merk').bounding_box(); ok('dra merker tre dager',abs(mb['x']-x0-7*D)<3 and abs(mb['width']-3*D+2)<3 and p.inner_text('#merk')=='3 dager',(mb,p.inner_text('#merk'))); ta(p,'1')
    p.mouse.dblclick(X(8),y); w(p,300); ok('felt åpent og aktivt',p.evaluate("document.activeElement.id")=='nyb-t'); p.keyboard.type('Nedbøyning'); ta(p,'2'); p.keyboard.press('Enter'); w(p,800)
    ok('laget der det var merket',dagb('Nedbøyning')==(7,3),dagb('Nedbøyning')); ok('de andre står',dagb('Laster')==(0,3) and dagb('Rapport')==(3,3),(dagb('Laster'),dagb('Rapport'))); ok('merket og panelet er borte',p.is_hidden('#merk') and p.is_hidden('#ark') and p.is_hidden('#nyb')); ta(p,'3')
    p.mouse.dblclick(X(6),y); w(p,300); p.keyboard.type('Kort'); p.keyboard.press('Enter'); w(p,800); ok('i mellomrom, én dag',dagb('Kort')==(6,1) and dagb('Nedbøyning')==(7,3),(dagb('Kort'),dagb('Nedbøyning')))
    p.keyboard.press('Control+z'); w(p,800); ok('kan angres',T(p,'Kort').count()==0 and dagb('Nedbøyning')==(7,3))
    p.mouse.click(X(12),y); w(p,200); p.keyboard.type('nytt navn'); ok('skrive rett etter markering',p.input_value('#nyb-t')=='nytt navn',p.input_value('#nyb-t')); p.keyboard.press('Escape'); w(p,300); ok('Escape avbryter',p.is_hidden('#nyb') and T(p,'nytt').count()==0)
    p.mouse.move(X(11),y); p.mouse.down(); p.mouse.move(X(5),y,steps=6); p.mouse.up(); w(p,200); mb=p.locator('#merk').bounding_box(); ok('stopper ved nabo',abs(mb['x']-x0-10*D)<3 and abs(mb['width']-2*D+2)<3,(mb,x0,D)); p.click('#ny-k'); w(p,300); ok('Ny oppgave-knappen bruker markeringen',p.evaluate("document.activeElement.id")=='nyb-t' and p.is_hidden('#ark')); p.keyboard.type('Knapp'); p.mouse.click(700,30); w(p,800); ok('klikk utenfor lagrer',dagb('Knapp')==(10,2),T(p,'Knapp').count())
    p.click('#ny-k'); w(p,300); ok('uten markering åpnes panelet',p.is_visible('#ny-navn')); p.click('#ark-x'); w(p,300)
    p.mouse.dblclick(X(9),Y2); w(p,300); p.keyboard.type('Hos Ola'); p.screenshot(path='/tmp/mk/x.png'); p.keyboard.press('Enter'); w(p,800); print(p.inner_text('#note'),p.inner_text('#toast'),p.locator('#bls .bl').all_inner_texts()); ok('leder kan lage hos andre',abs(T(p,'Hos Ola').bounding_box()['y']-T(p,'Geometri').bounding_box()['y'])<2 and dagb('Hos Ola')==(9,1),dagb('Hos Ola'))
    p.mouse.click(X(14),y); w(p,150); p.keyboard.press('Escape'); w(p,150); ok('Escape fjerner merket',p.is_hidden('#merk')); p.mouse.click(X(14),y); w(p,600); T(p,'Laster').click(); w(p,600); ok('trykk på blokk fjerner merket',p.is_hidden('#merk') and p.is_visible('#e-title'))
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(p.url); q.wait_for_selector('#uker .ub'); w(q,600)
    z=q.evaluate("""()=>{const l=[...document.querySelectorAll('#uker .ul')].filter(l=>!l.querySelector('.ub')).at(-1);l.scrollIntoView({block:'center'});const r=l.getBoundingClientRect();return [r.x,r.y+20,r.width/7]}"""); w(q,300); mx,my=z[0]+z[2]*2.5,z[1]
    q.touchscreen.tap(mx,my); w(q,130); ok('mobil: merket',q.locator('#uker .merk').count()==1); q.touchscreen.tap(mx,my); w(q,400); ok('mobil: felt aktivt',q.evaluate("document.activeElement.id")=='nyb-t'); q.keyboard.type('Mobil'); ta(q,'m1'); q.keyboard.press('Enter'); w(q,900); ok('mobil: laget',T(q,'Mobil').count()==1 and bred(q))
    z=q.evaluate("""()=>{const l=[...document.querySelectorAll('#uker .ub')].find(e=>e.textContent.includes('Mobil')).closest('.ul');l.scrollIntoView({block:'center'});const r=l.getBoundingClientRect();return [r.x,r.y+20,r.width/7]}"""); my=z[1]; w(q,300)
    q.evaluate("document.querySelector('#toast').hidden=true")
    cdp=m.new_cdp_session(q); tp=lambda t,x:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':my}]}); tp('touchStart',z[0]+z[2]*3.5); w(q,400); tp('touchMove',z[0]+z[2]*4.5); w(q,60); tp('touchMove',z[0]+z[2]*5.5); w(q,60); tp('touchEnd',0); w(q,300); ok('mobil: hold og dra merker tre',q.locator('#uker .merk').count()==1 and q.inner_text('#uker .merk')=='3 dager',q.locator('#uker .merk').all_inner_texts()); ta(q,'m2')
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
