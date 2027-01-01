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
        p.click('#np-ok'); w(p,1500); print(p.inner_text('body')[-700:]) if p.is_hidden('#fane') else 0; p.wait_for_selector('#fane:not([hidden]) button',timeout=5000); w(p)


    import os,datetime as dt
    os.makedirs('/tmp/hj',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/hj/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def lag(navn,rader):
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); fil(p,f"#prosjekt;{navn}\n#start;{iso(-3)}\n#frist;{iso(30)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n"+rader); opp(p,'gruppe12'); w(p,500)
    lag('Bru','1;Laster;Kari;5;;;\n2;Geometri;Ola;6;;;\n'); k1=p.evaluate('location.hash.slice(1)'); lag('Fabrikk','1;Tegning;Kari;6;;;\n'); k2=p.evaluate('location.hash.slice(1)')
    def F():
        c.execute('reset role'); c.execute("select x.title,q.name,q.borte from gp.people q join gp.plans x on x.id=q.plan where jsonb_array_length(q.borte)>0 order by 1,2"); r=c.fetchall(); c.execute('set role anon'); return [(a,n,[(y['fra'],y['til'],y['t'],'g' in y) for y in l]) for a,n,l in r]
    def apne(k,s=p): s.evaluate(f"location.hash='#{k}'"); s.wait_for_selector('#fane:not([hidden]) button'); w(s,900); fan(s,'gru')
    def legg(a,b_,t='',alle=True,s=p):
        s.evaluate(f"()=>{{document.querySelector('#fr-a').value='{iso(a)}';document.querySelector('#fr-b').value='{iso(b_)}'}}"); s.fill('#fr-t',t); s.set_checked('#fr-g',alle); s.click('#fr-f button.b:not([aria-label])'); w(s,900)
    apne(k1); ok('avhuking på for egen rad',p.is_visible('#fr-g') and p.is_checked('#fr-g')); p.screenshot(path='/tmp/frav1.png',full_page=True); legg(3,5,'Legetime'); ok('gjelder begge, grunnen bare her',F()==[('Bru','Kari',[(iso(3),iso(5),'Legetime',True)]),('Fabrikk','Kari',[(iso(3),iso(5),'',True)])],F()); ok('merket i lista','Alle prosjektene dine' in p.inner_text('#fr-l') and 'Legetime' in p.inner_text('#fr-l'),p.inner_text('#fr-l')); p.screenshot(path='/tmp/frav2.png',full_page=True)
    p.select_option('#fr-w',label='[Ola]'); w(p,200); ok('ikke for andre',not p.is_visible('#fr-g')); p.select_option('#fr-w',label='Kari'); w(p,200); ok('tilbake for meg',p.is_visible('#fr-g'))
    legg(9,9,'Bare her',False); ok('kan begrenses til ett',len(F()[0][2])==2 and len(F()[1][2])==1 and F()[0][2][0][3],F())
    lag('Tunnel','1;Boring;Kari;6;;;\n'); k3=p.evaluate('location.hash.slice(1)'); ok('nytt prosjekt får det med',('Tunnel','Kari',[(iso(3),iso(5),'',True)]) in F(),F())
    # et annet medlem ser aldri grunnen i det andre prosjektet, og beholder sin egen
    q=ny(); reg(q,'ola@example.com','Ola'); hjem(q); q.click('#bli-v'); q.fill('#k-inn',k1); q.fill('#k-p','gruppe12'); q.click('#k-ok'); q.wait_for_selector('#fane:not([hidden]) button'); w(q,900); fan(q,'gru'); ok('Ola ser Karis plan uten å få hennes fravær',q.is_visible('#fr-g') and 'Alle' not in q.inner_text('#fr-l'),q.inner_text('#fr-l')); legg(6,7,'Ferie',s=q); ok('Olas fravær treffer bare Ola',[x[:2] for x in F()]==[('Bru','Kari'),('Bru','Ola'),('Fabrikk','Kari'),('Tunnel','Kari')],F())
    apne(k1); w(p,400); r=p.locator('#fr-l .lenke').filter(has_text='Ola'); ok('lederen fjerner bare her',r.count()==1); r.locator('button').click(); w(p,900); ok('borte i Bru',('Bru','Ola') not in [x[:2] for x in F()],F()); ok('Karis merke er beholdt',F()[0][2][0][3],F())
    c.execute('reset role'); c.execute("select fravar from gp.users where name='Ola'"); ok('Olas egen liste står',len(c.fetchone()[0])==1); c.execute('set role anon')
    p.evaluate(f"location.hash='#{k2}'"); w(p,1200); fan(p,'gru'); p.locator('#fr-l button').first.click(); w(p,900); ok('fjernes alle steder',F()==[('Bru','Kari',[(iso(9),iso(9),'Bare her',False)])],F())
    apne(k1); legg(12,13,'X'); fan(p,'inn'); p.screenshot(path='/tmp/x.png')
    # forlater man prosjektet, blir ikke fraværet igjen på raden
    c.execute('reset role'); c.execute("delete from gp.members m using gp.users u where u.id=m.usr and u.name='Kari' and m.plan=(select id from gp.plans where code=%s)",(k3,)); c.execute('set role anon'); ok('raden er ren etter at noen går','Tunnel' not in [x[0] for x in F()] and len(F())==2,F())
    T=p.evaluate("Object.values(localStorage).join(' ')"); st,j=rpc('gp_fravar_alle',{'token':'feil','kode':k1,'legg':None,'fjern':'abc'}); ok('krever innlogging',st==400,j)
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.goto(url+'#'+k1); q.wait_for_selector('#fane:not([hidden]) button'); w(q,900); fan(q,'gru'); q.locator('#fr').scroll_into_view_if_needed(); ok('mobil passer',bred(q)); q.screenshot(path='/tmp/frav3.png')
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
