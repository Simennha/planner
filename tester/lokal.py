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
with sync_playwright() as pw:
    x=glob.glob('/opt/pw-browsers/chromium-*/*/chrome'); b=pw.chromium.launch(executable_path=x[0] if x else '/usr/bin/google-chrome')
    def ny(**k):
        q=b.new_context(accept_downloads=True,timezone_id='Europe/Oslo',**k); q.route('**/*',serve); p=q.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(url); return p
    def reg(p,e,navn,pw='langtpassord'):
        p.fill('#r-u',e); p.fill('#r-n',navn); p.fill('#r-p',pw); p.click('#r-ok')
    hjem=lambda p:p.wait_for_selector('#mine:not([hidden])',timeout=9000)
    p=ny(viewport={'width':1280,'height':1000}); reg(p,'kari','Kari'); p.wait_for_timeout(300); 
    ok('ugyldig e-post',('gyldig' in p.inner_text('#r-e')) or p.evaluate("!document.getElementById('r-u').validity.valid")); 
    reg(p,'kari@example.com','Kari','kort'); ok('kort passord','8 tegn' in p.inner_text('#r-e')); p.screenshot(path='1.png'); reg(p,'Kari@Example.com','Kari'); hjem(p); p.wait_for_timeout(300); ok('ny bruker',p.input_value('#u-u')=='kari@example.com')
    p.wait_for_timeout(400); m=brev()[-1]; ok('bekreftelse sendt',m['to'][0]['email']=='kari@example.com' and m['subject'][:6].isdigit() and 'http' not in m['textContent']+m['htmlContent'],m); p.screenshot(path='8.png'); p.fill('#bek-k','000000' if m['subject'][:6]!='000000' else '111111'); p.click('#bek-f .p'); p.wait_for_timeout(300); ok('feil kode avvist','feil' in p.inner_text('#bek-e')); p.fill('#bek-k',m['subject'][:3]+' '+m['subject'][3:6]); p.click('#bek-f .p'); p.wait_for_timeout(300); ok('e-post bekreftet',not p.is_visible('#bek'))
    # prompt
    ok('prompten er skjult',not p.is_visible('#q-t') and p.is_visible('#q-c')); p.locator('#new').screenshot(path='11.png'); p.context.grant_permissions(['clipboard-read','clipboard-write']); p.click('#q-c'); p.wait_for_timeout(200); z=p.evaluate('navigator.clipboard.readText()'); ok('prompten kopieres','Antall personer: 4' in z and 'id;oppgave;person;dager' in z and 'Kopiert' in p.inner_text('#q-s'),p.inner_text('#q-s')); p.locator('.prompt').screenshot(path='12.png')
    # solo
    p.click('#i-x'); p.click('[data-s="1"]'); p.click('#i-ok'); p.wait_for_selector('#plan .bl'); p.wait_for_timeout(300)
    ok('solo: 13 oppgaver, én rad',p.locator('#plan .bl').count()==13 and p.locator('#plan .who').count()==1); ok('solo: ingen brudd','riktig rekkefølge' in p.inner_text('#clash'),p.inner_text('#clash')); ok('solo: id skjult',not p.is_visible('#kode'))
    solo=p.evaluate("location.hash.slice(1)"); p.screenshot(path='2.png',full_page=True); p.click('#hjem'); p.wait_for_timeout(300); ok('solo på forsiden','Bare for deg' in p.inner_text('#pl'))
    # gruppe
    p.click('[data-s="0"]'); p.click('#i-x'); p.fill('#n-0','Kari'); p.fill('#n-1','Ola'); p.fill('#i-p','bjelke27'); p.click('#i-ok'); p.wait_for_selector('#kode b'); p.wait_for_timeout(300); k=p.inner_text('#kode b')
    q=ny(viewport={'width':390,'height':844},has_touch=True,is_mobile=True); reg(q,'KARI@example.com','Ola'); q.wait_for_timeout(400); ok('opptatt e-post','allerede' in q.inner_text('#r-e')); reg(q,'ola@example.com','Ola'); hjem(q)
    q.fill('#k-inn',solo); q.fill('#k-p','x'*8); q.click('#k-ok'); q.wait_for_timeout(300); ok('solo lukket for andre','Feil' in q.inner_text('#k-e'))
    q.fill('#k-inn',k); q.fill('#k-p','bjelke27'); q.click('#k-ok'); q.wait_for_selector('#plan .bl'); q.wait_for_timeout(300); ok('Ola koblet','Ola' in q.inner_text('#who'))
    ok('Ola ser ikke medlemslisten',not q.is_visible('#s-mb'))
    # møte
    p.fill('#mn-t','Oppstart; plan, del 1'); p.fill('#mn-a','2027-01-12T10:15'); p.fill('#mn-m','45'); p.fill('#mn-p','Rom B205'); p.click('#m-n button'); p.wait_for_selector('#me-n'); p.fill('#me-g','Fordele oppgaver'); p.locator('#me-g').blur(); p.wait_for_timeout(200); p.locator('[data-pr]').first.check(); p.fill('#me-n','Kari skrev dette.'); p.locator('#me-n').blur(); p.wait_for_timeout(300)
    akt=lambda y:(y.evaluate("document.dispatchEvent(new Event('visibilitychange'))"),y.wait_for_timeout(500))
    akt(q); q.click('[data-v]'); q.wait_for_timeout(200); ok('Ola ser referatet',q.input_value('#me-n')=='Kari skrev dette.')
    # begge skriver samtidig
    p.click('#me-n'); p.keyboard.press('Control+End'); p.keyboard.type(' Mer fra Kari.'); q.click('#me-n'); q.keyboard.press('Control+End'); q.keyboard.type(' Mer fra Ola.'); p.wait_for_timeout(2100); 
    c.execute('reset role'); c.execute("select data->>'notes' from gp.meetings"); t=c.fetchone()[0]; c.execute('set role anon'); ok('ingenting går tapt ved samtidig skriving',all(z in t for z in('Mer fra Kari','Mer fra Ola')),t); 
    s1,s2=p.input_value('#me-n'),q.input_value('#me-n'); (p if 'Ola' in s1 else q).keyboard.type(' Slutt.'); p.wait_for_timeout(2000); p.locator('#me-n').blur(); q.locator('#me-n').blur(); akt(p); akt(q)
    v=p.input_value('#me-n'); ok('begge ender med samme tekst',v==q.input_value('#me-n') and v.count('samtidig')==1 and 'Slutt.' in v,repr(v))
    p.click('#me-i'); p.wait_for_selector('#mi-g'); print(p.inner_text('#m-i')); g=p.get_attribute('#mi-g','href'); o=p.get_attribute('#mi-o','href'); print(g); print(o)
    ok('Google-lenke','add=ola%40example.com' in g and '20270112T091500Z%2F20270112T100000Z' in g); ok('Outlook-lenke','to=ola%40example.com' in o and 'startdt=2027-01-12T09%3A15' in o)
    with p.expect_download() as d: p.click('#mi-f')
    f=open(d.value.path(),newline='').read(); ok('kalenderfil','DTSTART:20270112T091500Z\r\n' in f and 'Oppstart\\; plan\\, del 1' in f,f)
    p.screenshot(path='3.png',full_page=True); q.locator('#mo').scroll_into_view_if_needed(); q.screenshot(path='4.png',full_page=True)
    ok('mobil uten sideveis rulling',q.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    # samlet tidslinje
    q.click('#hjem'); q.wait_for_selector('#alt .bl'); q.wait_for_timeout(200); ok('forsiden: bare Olas oppgaver',q.locator('#alt .bl').count()==4,q.locator('#alt .bl').count()); ok('mobil forside uten sideveis rulling',q.evaluate('document.documentElement.scrollWidth<=innerWidth')); q.screenshot(path='6.png')
    q.locator('#alt .bl').nth(2).click(); q.wait_for_selector('#plan .bl'); q.wait_for_timeout(300); ok('blokk åpner oppgaven',q.inner_text('#sel h2')=='Databehandling',q.inner_text('#sel')); 
    farge=p.evaluate("Object.fromEntries([...document.querySelectorAll('#bls .bl')].map(b=>[b.querySelector('b').textContent,b.className.match(/k-\\w+/)[0]]))")
    p.click('#hjem'); p.wait_for_selector('#alt .bl'); p.wait_for_timeout(300); print(p.inner_text('#sum')); ok('Kari: solo og gruppe',p.locator('#alt .bl').count()==18 and p.locator('#alt .who').count()==2,p.locator('#alt .bl').count()); p.screenshot(path='5.png',full_page=True)
    p.click('[data-h="1"]'); p.wait_for_timeout(200); ok('hele gruppa',p.locator('#alt .bl').count()==26); g2=p.evaluate("[...document.querySelectorAll('#alt .bl')].filter(b=>b.dataset.k==='"+k+"').map(b=>[b.querySelector('b').textContent,b.className.match(/k-\\w+/)[0]])"); ok('samme farger som i prosjektet',len(g2)==13 and all(farge[a]==f for a,f in g2)); p.screenshot(path='7.png'); p.click('[data-h="0"]')
    p.locator('#pl [data-k="'+k+'"]').click(); p.wait_for_selector('#plan .bl'); p.wait_for_timeout(300)
    # frister
    p.click('#hjem'); hjem(p); p.click('[data-s="1"]'); p.fill('#i-t','#prosjekt;Frister\n#start;2027-01-11\nid;oppgave;person;dager;avhengig_av;frist\n1;Sen;Ola;4;;2027-01-29\n2;Forarbeid;Kari;2;;\n3;Rapport;Ola;3;2;15.01.2027\n4;Tidlig;;;;2027-01-13'); print(p.inner_text('#i-e'),p.inner_text('#i-s')); p.click('#i-ok'); p.wait_for_selector('#plan .bl'); p.wait_for_timeout(400)
    rad=p.evaluate("[...document.querySelectorAll('#bls .bl')].sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left)).map(b=>b.querySelector('b').textContent)"); ok('sortert etter frist',rad==['Tidlig','Forarbeid','Rapport','Sen'],rad); c1=p.inner_text('#clash'); ok('varsler om frister som ryker','Tidlig' in c1 and 'Rapport' in c1 and 'Sen' not in c1,c1); print(c1)
    p.locator('#bls .bl:has-text("Sen")').click(); p.fill('#e-due','2027-01-15'); p.locator('#e-due').blur(); p.wait_for_timeout(400); ok('frist kan endres','Sen' in p.inner_text('#clash')); p.reload(); p.wait_for_selector('#plan .bl'); p.wait_for_timeout(400); ok('frist lagret','frist 15. jan' in p.locator('#bls .bl:has-text("Sen")').inner_text()); p.screenshot(path='10.png',full_page=True); p.click('#p-del'); p.click('#p-yes'); p.wait_for_selector('#mine:not([hidden])'); p.click('[data-s="1"]'); p.click('#i-x'); p.wait_for_timeout(100); ok('eksempel med frister','4 oppgaver' in p.inner_text('#i-s'),p.inner_text('#i-e')); p.click('[data-s="0"]'); p.locator('#pl [data-k="'+k+'"]').click(); p.wait_for_selector('#plan .bl'); p.wait_for_timeout(400)
    # eiere
    p.locator('[data-m="eier"]').click(); p.wait_for_timeout(400); akt(q); ok('Ola er eier',q.is_visible('#s-mb') and q.locator('#p-del').count()==1)
    q.locator('[data-m="spor"]').click(); q.wait_for_timeout(100); q.locator('[data-m="fjern"]').click(); q.wait_for_timeout(400); akt(p); p.wait_for_timeout(300); ok('Kari er fjernet',p.is_visible('#mine') and 'tilgang' in p.inner_text('#note'))
    q.click('[data-v]'); q.wait_for_timeout(200); q.click('#me-d'); q.click('#me-y'); q.wait_for_timeout(400); ok('møte slettet','Ingen møter' in q.inner_text('#m-l'))
    # innlogging på ny enhet, passordbytte, utlogging
    r=ny(viewport={'width':1000,'height':800}); r.click('[data-i="1"]'); r.fill('#r-u','kari@example.com'); r.fill('#r-p','feilpassord'); r.click('#r-ok'); r.wait_for_timeout(400); ok('feil passord avvist','Feil' in r.inner_text('#r-e')); r.fill('#r-p','langtpassord'); r.click('#r-ok'); hjem(r); r.wait_for_timeout(400); ok('soloprosjektet følger med til ny enhet','Bare for deg' in r.inner_text('#pl'))
    r.fill('#u-p','nyttlangtpassord'); r.click('#u-pb'); r.wait_for_timeout(400); ok('passord byttet','byttet' in r.inner_text('#u-s')); p.reload(); p.wait_for_timeout(600); ok('andre enheter logget ut',p.is_visible('#inn')); 
    r.click('#pl [data-k]'); r.wait_for_selector('#plan .bl'); r.fill('#p-pw','delt1234'); r.click('#p-pwb'); r.wait_for_timeout(500); ok('solo delt',r.is_visible('#kode')); r.click('#hjem'); r.wait_for_timeout(300); r.click('#u-ut'); r.wait_for_timeout(300); ok('logget ut',r.is_visible('#inn') and r.inner_text('#r-h')=='Logg inn')
    r.fill('#r-u','kari@example.com'); r.click('#r-g'); r.click('#g-ok'); r.wait_for_selector('#g-2:not([hidden])'); kode=brev()[-1]['subject'][:6]; r.fill('#g-k',kode); r.fill('#g-p','kort'); r.click('#g-ok'); ok('kort nytt passord','8 tegn' in r.inner_text('#g-e')); r.screenshot(path='9.png'); r.fill('#g-p','heltnyttpassord'); r.click('#g-ok'); hjem(r); r.wait_for_timeout(300); ok('nytt passord med kode',r.inner_text('#title')=='Hei, Kari')
    ok('koden virker bare én gang',rpc('gp_nytt_passord',{'epost':'kari@example.com','kode':kode,'passord':'enda et passord'})[1].get('feil')=='feil_kode')
    r.fill('#u-u','ola@example.com'); r.click('#u-eb'); r.wait_for_timeout(400); ok('kan ikke ta andres e-post','allerede' in r.inner_text('#u-s')); r.fill('#u-u','kari2@example.com'); r.click('#u-eb'); r.wait_for_timeout(600); ok('ny e-post må bekreftes',r.is_visible('#bek') and brev()[-1]['to'][0]['email']=='kari2@example.com')
    a=len(brev()); fn('POST',json.dumps({'slag':'passord','epost':'finnesikke@example.com'})); ok('ukjent e-post gir ingen utsending',len(brev())==a)
    sv=[json.loads(fn('POST',json.dumps({'slag':'passord','epost':'ola@example.com'}))[1]) for _ in range(5)]; ok('høyst fire per time',sum('ok' in x for x in sv)==3 and sv[-1].get('feil')=='for_mange',sv)
    kode=brev()[-1]['subject'][:6]; gal='%06d'%((int(kode)+1)%10**6); [rpc('gp_nytt_passord',{'epost':'ola@example.com','kode':gal,'passord':'langtpassord'}) for _ in range(5)]; ok('riktig kode stoppes etter fem gale',rpc('gp_nytt_passord',{'epost':'ola@example.com','kode':kode,'passord':'langtpassord'})[1].get('feil')=='feil_kode')
    ok('intern funksjon lukket for nettleseren',rpc('gp_intern_kode',{'slag':'passord','epost':'ola@example.com','token':None,'ip':'1'})[0]==400)
    for i in range(11): z=rpc('gp_logg_inn',{'epost':'ola@example.com','passord':'gjett'+str(i)})[1]
    ok('gjetting stoppes',z.get('feil')=='for_mange'); 
    for t in ('users','tokens','meetings','koder'):
        try: c.execute(f'select * from gp.{t}'); ok('tabell lukket '+t,False)
        except psycopg2.Error: ok('tabell lukket '+t,True)
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
