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
    u=r.request.url.split('#')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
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
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    k0=ny(**MOB); k0.fill('#r-u','a@b.no'); k0.fill('#r-n','A'); k0.fill('#r-p','kort'); k0.click('#r-ok'); w(k0,200); ok('innlogging uten hjelpetekst, men kort passord sier fra',k0.locator('#reg .small:visible').count()==1 and '8 tegn' in k0.inner_text('#r-e'),k0.inner_text('#r-e')); k0.screenshot(path='l1.png'); k0.close()
    ok('startsiden er ryddig',not any(p.is_visible(i) for i in('#new','#deg','#bli','#bek'))); p.screenshot(path='a1.png')
    # meny
    (p.is_visible('#meny-k') and p.click('#meny-k')); w(p,100); ok('menyen åpnes',[x for x in p.locator('#meny button').all_inner_texts() if x in('I dag','Fokus','Repetisjon','Fag og notater','Nytt prosjekt','Avtal møte','Varsler','Profil')]==['I dag','Fokus','Repetisjon','Fag og notater','Nytt prosjekt','Avtal møte','Varsler','Profil']); p.screenshot(path='m1.png'); ok('menyen står framme på PC',p.is_visible('#meny') and not p.is_visible('#meny-k')); (p.is_visible('#meny-k') and p.click('#meny-k')); p.click('#meny [data-n="profil"]'); w(p); ok('profil',p.inner_text('#title')=='Profil' and p.input_value('#u-u')=='kari@example.com' and not p.is_visible('#mine')); p.screenshot(path='m2.png'); (p.is_visible('#meny-k') and p.click('#meny-k')); p.click('#meny [data-n=""]'); hjem(p); w(p)
    # nytt prosjekt, helger
    p.click('#ny-p'); p.wait_for_selector('#new:not([hidden])'); w(p); ok('nytt prosjekt er egen side',not p.is_visible('#mine') and p.inner_text('#title')=='Nytt prosjekt'); p.screenshot(path='n1.png'); ok('tre steg, lukket',[x.strip() for x in p.locator('.steg>button').all_inner_texts()]==['Tomt prosjekt','Fra en mal','Lese til eksamen','Prompt til arbeidsplan','Fra en gjøremålsapp','Importer'] and not p.is_visible('#b-a') and not p.is_visible('#np')); p.click('#type [data-s="0"]'); p.click('#pr-k'); w(p,250);  y=[p.locator(i).bounding_box()['y'] for i in('#q-n','#q-a','#q-b')]; ok('tre bokser på én linje',max(y)-min(y)<1 and p.is_visible('#q-c') and not p.is_visible('#q-t'),y); p.locator('#q-a input').first.press_sequentially('110127'); p.locator('#q-b input').first.press_sequentially('12.2.27'); p.keyboard.press('Tab'); w(p,100); ok('dato skrives dd-mm-åå',p.input_value('#q-a input >> nth=0')=='11-01-27' and p.input_value('#q-b input >> nth=0')=='12-02-27' and '#start;2027-01-11' in p.input_value('#q-t') and '#frist;2027-02-12' in p.input_value('#q-t')); p.click('#q-c'); w(p,150); ok('prompt kopieres','Start: 2027-01-11' in p.evaluate('navigator.clipboard.readText()')); p.screenshot(path='n2.png')
    p.click('[data-o="tomt"]'); w(p,150); p.fill('#b-a input >> nth=0','11-01-27'); p.locator('#b-a input').first.blur(); ok('trenger frist også',not p.is_visible('#np')); p.fill('#b-b input >> nth=0','01-01-27'); p.locator('#b-b input').first.blur(); w(p,80); ok('frist før start stoppes','etter start' in p.inner_text('#b-e') and not p.is_visible('#np')); p.fill('#b-b input >> nth=0','31-02-27'); p.locator('#b-b input').first.blur(); w(p,80); ok('umulig dato avvises',not p.is_visible('#np')); p.fill('#b-b input >> nth=0','12-02-27'); p.locator('#b-b input').first.blur(); w(p,80); ok('Opprett prosjekt dukker opp',p.is_visible('#np-k')); p.click('#np-k'); ok('spør om navn og passord',p.is_visible('#np-t') and p.is_visible('#np-p')); p.fill('#np-t','Tomt'); p.click('#np-ok'); ok('passord må fylles ut','minst 8' in p.inner_text('#np-e')); p.screenshot(path='n3.png'); p.fill('#np-p','        '); p.click('#np-ok'); p.wait_for_selector('#fane button'); w(p); ok('tomt prosjekt, passord på 8 tegn',list(rad(p))==['Kari (du)'] and p.inner_text('#title')=='Tomt',rad(p)); fan(p,'inn'); ok('datoer i innstillinger',p.input_value('#p-start input >> nth=0')=='11-01-27'); p.click('#p-del'); p.click('#p-yes'); hjem(p); p.click('#ny-p'); w(p); ok('skjemaet er nullstilt',not p.is_visible('#np') and p.input_value('#q-a input >> nth=0')!='x')
    p.click('#type [data-s="0"]'); fil(p,'id;oppgave\n1;x'); ok('dårlig fil gir feil og ingen knapp','person' in p.inner_text('#i-e') and not p.is_visible('#np'))
    ok('helger er på som standard',p.is_checked('#helg')); ok('prompten kjenner helger',"#helger;ja" in p.input_value('#q-t') and 'kalenderdager' in p.input_value('#q-t'))
    fil(p,'#prosjekt;Helg\n#start;2027-01-09\nid;oppgave;person;dager;avhengig_av\n1;A;Kari;3;\n2;B;Ola;2;1'); opp(p,'bjelke27'); d=p.locator('#days span').all_inner_texts()[:4]; ok('helgedager er med',d==['9','10','11','12'],d); ok('to personer gir ingen krone',p.locator('#rows .kr').count()==0); helg=p.evaluate('location.hash')
    fan(p,'inn'); p.uncheck('#p-helg'); w(p); fan(p,'opp'); d=p.locator('#days span').all_inner_texts()[:3]; ok('helger kan slås av',d==['11','12','13'],d); fan(p,'inn'); p.check('#p-helg'); w(p)
    p.click('#hjem'); hjem(p); p.go_back(); p.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); ok('tilbakeknappen virker',p.evaluate('location.hash')==helg); p.click('#hjem'); hjem(p)
    # gruppe på fire
    p.click('#ny-p'); w(p); p.uncheck('#helg'); d0=p.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()-14);return d.toISOString().slice(0,10)})()")
    fil(p,f'#prosjekt;Labrapport\n#start;{d0}\n#frist;2027-02-12\nid;oppgave;person;dager;avhengig_av\n1;Teori;Kari;4;\n2;Forsøk;Person 2;5;\n3;Analyse;Person 2;5;2\n4;Metode;Person 3;4;\n5;Figurer;Person 3;4;\n6;Diskusjon;Person 4;4;3'); opp(p,'bjelke27'); k=p.evaluate('location.hash.slice(1)')
    ok('gruppeleder har krone',p.locator('#rows .kr').count()==1 and 'Kari' in p.locator('#rows .who:has(.kr)').text_content()); ok('fanene til gruppeleder',faner(p)==['Oppgaver','Felles','Gruppa','Innstillinger'],faner(p)); p.screenshot(path='a3.png',full_page=True); p.locator('#rows .who').first.screenshot(path='krone.png')
    # leder flytter mellom andre
    p.locator(':is(#bls .bl,#uker .ub):has-text("Diskusjon")').scroll_into_view_if_needed(); a=p.locator(':is(#bls .bl,#uker .ub):has-text("Figurer")').bounding_box(); c2=p.locator(':is(#bls .bl,#uker .ub):has-text("Diskusjon")').bounding_box(); p.mouse.move(a['x']+20,a['y']+20); p.mouse.down(); p.mouse.move(a['x']+60,a['y']+60,steps=4); p.mouse.move(c2['x']+c2['width']+30,c2['y']+20,steps=6); p.mouse.up(); w(p,900); ok('leder drar mellom andre','Figurer' in rad(p)['[Person 4]'],rad(p))
    p.click(':is(#bls .bl,#uker .ub):has-text("Figurer")'); w(p,150); p.select_option('#a-hvem',label='[Person 2]'); w(p,1100); ok('leder flytter fra listen','Figurer' in rad(p)['[Person 2]'],rad(p)); p.screenshot(path='a4.png',full_page=True)
    # dra en pil fra prikken
    B=lambda n:p.locator(f':is(#bls .bl,#uker .ub):has-text("{n}")'); mid=lambda n:(lambda q:(q['x']+q['width']/2,q['y']+q['height']/2))(B(n).bounding_box())
    def dra(fra,til,slipp=True):
        B(fra).scroll_into_view_if_needed(); p.mouse.move(5,5); p.mouse.move(*mid(fra)); w(p,60); q=p.locator('#prk').bounding_box(); p.mouse.move(q['x']+16,q['y']+16,steps=3); assert p.is_visible('#prk'); p.mouse.down(); p.mouse.move(*mid(til),steps=8)
        if slipp: p.mouse.up(); w(p,500)
    har=lambda:[p.inner_text('#sel')]
    p.mouse.move(*mid('Metode')); w(p,80); ok('ingen prikk på andres blokk',not p.is_visible('#prk')); B('Teori').scroll_into_view_if_needed(); p.mouse.move(*mid('Teori')); w(p,400);  a=B('Teori').bounding_box(); q=p.locator('#prk').bounding_box(); ok('prikk midt på toppen av egen blokk',p.is_visible('#prk') and abs(q['x']+16-a['x']-a['width']/2)<2 and abs(q['y']+16-a['y'])<3,(a,q))
    dra('Teori','Metode',False); p.screenshot(path='p1.png'); ok('målet er markert',B('Metode').evaluate("e=>e.classList.contains('mal')")); p.keyboard.press('Escape'); p.mouse.up(); w(p,200); n0=p.locator('#ar path').count(); dra('Teori','Metode'); ok('pilen gir avhengighet','Venter på' in har()[0] and 'Metode' in p.locator('#sel .fk .lenke').first.inner_text() and p.locator('#sel .deps').count()==0 and p.locator('#ar path').count()==n0+3,har()); p.screenshot(path='p2.png')
    dra('Teori','Metode'); ok('samme pil på nytt fjerner den',p.locator('#ar path').count()==n0); dra('Teori','Metode'); dra('Teori','Teori'); ok('kan ikke peke på seg selv',p.locator('#ar path').count()==n0+3)
    p.click('#ny-k'); p.fill('#ny-navn','Etterpå'); p.click('#ny-ok'); w(p,900); dra('Etterpå','Teori'); dra('Teori','Etterpå'); ok('ring avvises',p.locator('#ar path').count()==n0+6 and 'ring' in p.inner_text('#note'),p.inner_text('#note')); p.click(':is(#bls .bl,#uker .ub):has-text("Etterpå")'); w(p,100); p.click('#a-del'); w(p,600); p.click(':is(#bls .bl,#uker .ub):has-text("Teori")'); w(p,100); dra('Teori','Metode'); ok('pilen kan tas bort',p.locator('#ar path').count()==n0)
    # vanlig bruker
    q=ny(**MOB); reg(q,'ola@example.com','Ola'); hjem(q); q.click('#bli-v'); w(q,100); y=[q.locator(i).bounding_box() for i in('#k-inn','#k-p','#k-ok')]; ok('bli med på én linje, også på mobil',max(a['y']+a['height'] for a in y)-min(a['y']+a['height'] for a in y)<2 and bred(q),y); q.screenshot(path='n5.png'); q.fill('#k-inn',k); q.fill('#k-p','bjelke27'); q.click('#k-ok'); q.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(q); v=q.locator('#who button').all_inner_texts(); ok('bare ledige personer kan velges',v==['[Person 2]','[Person 3]','[Person 4]'],v)
    q.click('#who [data-w="m1"]'); w(q,500); ok('personen får profilnavnet','Ola (du)' in rad(q),rad(q)); ok('fanene til vanlig medlem',faner(q)==['Oppgaver','Felles','Gruppa'],faner(q)); ok('mobil uten sideveis rulling',bred(q)); (q.is_visible('#meny-k') and q.click('#meny-k')); w(q,100); q.screenshot(path='m3.png'); ok('mobil med meny',bred(q)); q.click('#meny [data-n="profil"]'); w(q); q.screenshot(path='m4.png'); q.go_back(); q.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(q)
    q.click(':is(#bls .bl,#uker .ub):has-text("Diskusjon")'); w(q,150); ok('medlem kan ikke fordele til andre',q.locator('#a-hvem').count()==0 and q.locator('#a-take').count()==0); q.click(':is(#bls .bl,#uker .ub):has-text("Teori")'); w(q,100)
    tk=json.loads(q.evaluate("localStorage.getItem('gp-bruker')"))['token']; h=rpc('gp_hent',{'token':tk,'kode':k})[1]; tid=[i for i,t in h['tasks'].items() if t['title']=='Diskusjon'][0]
    ok('databasen stopper flytting mellom andre',rpc('gp_lagre',{'token':tk,'kode':k,'endringer':[{'c':'tasks','id':tid,'data':{**h['tasks'][tid],'who':'m2'}}]})[1].get('message')=='bare_egne'); ok('databasen stopper medlem i innstillinger',rpc('gp_lagre',{'token':tk,'kode':k,'endringer':[{'c':'plan','data':{**h['plan'],'title':'Hacket'}}]})[1].get('message')=='bare_eier')
    ok('firkantparentes avvises i navn',all(r[1].get('message')=='ugyldig_navn' for r in(rpc('gp_bytt_navn',{'token':tk,'navn':'[Ola]'}),rpc('gp_ny_bruker',{'epost':'x@example.com','navn':'Per]','passord':'langtpassord'}))))
    ok('opptatt person avvises',rpc('gp_jeg_er',{'token':tk,'kode':k,'person':'m0'})[1].get('message')=='bare_eier')
    fan(q,'gru'); t=q.inner_text('#s-g'); ok('medlem ser gruppa uten knapper','Gruppeleder' in t and q.locator('#s-g input').count()==0 and q.locator('#s-g button').count()==1 and q.locator('#s-g select').count()==0 and 'kari@' not in t,t)
    # gjestelenke
    q.click('#gl-h'); q.wait_for_selector('#gl'); gl=q.input_value('#gl'); fan(q,'opp'); print(gl)
    g=ny(gl,**MOB); g.wait_for_selector('#gjest:not([hidden])'); w(g); ok('gjest ser bare ledige',g.locator('#gj-p button').all_inner_texts()==['[Person 3]','[Person 4]']); g.screenshot(path='a6.png'); g.fill('#gj-n','Nora'); g.click('#gj-p [data-g="m2"]'); g.click('#gj-ok'); g.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g); ok('gjest er inne med grått navn','Nora (du)' in rad(g) and g.locator('#uker .gj').count()>=1,rad(g)); ok('fanene til gjest',faner(g)==['Oppgaver','Felles','Gruppa'],faner(g)); ok('gjest har ingen meny',not g.is_visible('#meny-k')); ok('gjest ser ikke forsiden',g.inner_text('#hjem')=='Lag egen bruker' and not g.is_visible('#kode')); g.screenshot(path='a7.png',full_page=True)
    g.reload(); g.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g); ok('gjest huskes','Nora (du)' in rad(g)); g.goto(gl); g.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g); ok('lenken gir samme plass igjen','Nora (du)' in rad(g) and len(rad(g))==4)
    gt=json.loads(g.evaluate("localStorage.getItem('gp-bruker')"))['token']; ok('gjest er stengt ute av resten',all(rpc(f,{'token':gt,**a})[1].get('message')=='bare_bruker' for f,a in(('gp_hjem',{}),('gp_adresser',{'kode':k}),('gp_gjestelenke',{'kode':k,'ny':False}),('gp_bli_med',{'kode':helg[1:],'passord':'bjelke27'}))))
    g2=ny(gl); g2.wait_for_selector('#gj-p button'); g2.fill('#gj-n','Per'); g2.click('#gj-ok'); g2.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g2)
    g3=ny(gl); g3.wait_for_selector('#gj-p button'); w(g3); ok('fullt prosjekt gir pluss',g3.locator('#gj-p button').all_inner_texts()==['+ Ny person']); g3.screenshot(path='a8.png'); g3.fill('#gj-n','Siri'); g3.click('#gj-ok'); g3.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g3); r=rad(g3); ok('ny person uten oppgaver',r.get('Siri (du)')==[],r)
    g3.click(':is(#bls .bl,#uker .ub):has-text("Analyse")'); w(g3,150); g3.click('#a-take'); w(g3,1200); bl=g3.locator(':is(#bls .bl,#uker .ub):has-text("Analyse")').bounding_box()['x']; nu=g3.locator('#now').bounding_box()['x']; ok('det som venter på en annen, starter når den er ferdig',bl>=nu-4,(bl,nu)); g3.screenshot(path='a9.png')
    # siden sist
    p.reload(); p.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(p,500); t=p.inner_text('#nytt'); print(t); ok('siden sist','Nora ble med som gjest' in t and 'Siri tok over «Analyse» fra Ola' in t); p.screenshot(path='a10.png'); p.click('#nytt-ok'); w(p); p.reload(); p.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(p); ok('sett blir husket',not p.is_visible('#nytt'))
    w(q); akt(q); ok('andre ser endringen',any('Siri' in x for x in rad(q)))
    # gjest blir bruker
    g.click('#hjem'); g.wait_for_selector('#inn:not([hidden])'); w(g,150); ok('navnet er fylt ut',g.input_value('#r-n')=='Nora'); g.fill('#r-u','nora@example.com'); g.fill('#r-p','langtpassord'); g.click('#r-ok'); g.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g,500); ok('gjest ble bruker med samme plass','Nora (du)' in rad(g) and 'Gruppa' in faner(g),faner(g))
    # leder: fjerne, ny lenke
    fan(p,'gru'); akt(p); p.screenshot(path='a11.png',full_page=True); pr=p.locator('.prow:has(strong:has-text("Siri"))'); pr.locator('[data-m="spor"]').click(); w(p,100); p.locator('.prow:has(strong:has-text("Siri")) [data-m="fjern"]').click(); w(p,600); akt(g3); ok('fjernet gjest mister tilgangen',not g3.is_visible('#plan')); x9=ny(gl); w(x9,500); ok('gammel gjestelenke er stengt','virker ikke' in x9.inner_text('#note'))
    p.locator('.prow:has(strong:has-text("Nora")) [data-m="eier"]').click(); w(p,500); fan(p,'opp'); ok('to gruppeledere gir to kroner',p.locator('#rows .kr').count()==2)
    # møter og samtidig skriving
    p.click('#mote-k'); p.click('#mn-v'); p.fill('#mn-t','Oppstart'); p.locator('#mn-a dato-felt input').first.press_sequentially('120127'); p.locator('#mn-a > input').press_sequentially('1015'); p.click('#m-n .p'); p.wait_for_selector('#me-n'); ok('klokkeslett skrives tt:mm',p.input_value('#me-a > input')=='10:15' and 'kl. 10.15' in p.inner_text('#m-l'),p.inner_text('#m-l')); p.click('#me-i'); p.wait_for_selector('#mi-g'); t=p.inner_text('#m-i'); ok('invitasjon til brukere, ikke gjester','ola@example.com' in t and 'nora@example.com' in t and 'Per' in t.split('Mangler')[1],t)
    akt(q); q.click('#mote-k'); q.click('#m-l [data-v]'); w(q); p.click('#me-n'); p.keyboard.type('Fra Kari.'); q.click('#me-n'); q.keyboard.type('Fra Ola.'); w(p,2300); akt(p); t=max(p.input_value('#me-n'),q.input_value('#me-n'),key=len); ok('samtidig referat',all(z in t for z in('Fra Kari.','Fra Ola.')),t); akt(g2); g2.click('#mote-k'); g2.click('#m-l [data-v]'); w(g2); ok('gjest legger i egen kalender','Legg i kalenderen' in g2.inner_text('#m-v'))
    # innstillinger og kopi
    fan(p,'inn'); p.click('#s-c'); w(p,200); z=p.evaluate('navigator.clipboard.readText()'); ok('planen kopieres','#prosjekt;Labrapport' in z and z.startswith('Dette er arbeidsplanen') and z.rstrip().endswith('Endringene jeg vil ha:') and 'Kopiert' in p.inner_text('#s-cs')); p.screenshot(path='a12.png',full_page=True)
    p.click('#hjem'); hjem(p); w(p); print('ALT',p.locator('#alt .bl').count(),p.locator('#alt .who').all_inner_texts()); ok('forsiden viser bare egne oppgaver',p.locator('#alt h2,#alt button.velg,#alt .kr,[data-h]').count()==0 and p.locator('#alt .bl').count()>0 and all('Person' not in x for x in p.locator('#alt .who').all_inner_texts())); p.screenshot(path='a13.png',full_page=True)
    # kalenderfil fra Canvas
    p.click('#ny-p'); w(p); f='BEGIN:VCALENDAR\r\n'+bev('Øving 3 [TMA4100 Matte 1]','event-assignment-11','DTSTART:20270122T225900Z')+bev('Labrapport\\, del 2 [TKJ4102]','event-assignment-12','DTSTART;VALUE=DATE;VALUE=DATE:20270118')+bev('Gammel [TMA4100]','event-assignment-13','DTSTART;VALUE=DATE:20261001')+bev('Forelesning med et langt navn som br\r\n ytes','event-calendar-event-9','DTSTART:20270111T081500Z')+'END:VCALENDAR'
    fil(p,f,'canvas.ics'); w(p,300); t=p.inner_text('#i-c'); print(t.replace('\n',' | '),'|',p.inner_text('#i-s'),p.inner_text('#i-e')); ok('Canvas-fil leses','Labrapport, del 2' in t and '22. jan' in t and 'Forelesning' not in t and 'Gammel' not in t); p.screenshot(path='a14.png',full_page=True); p.locator('#i-c input[type=number]').first.fill('2'); p.locator('#i-c input[type=number]').first.blur(); w(p,150); opp(p,None); t=p.inner_text('#bls'); ok('innleveringer blir soloprosjekt','frist 18. jan' in t and 'frist 22. jan' in t and faner(p)==['Oppgaver','Gjøremål','Fravær','Innstillinger'],(faner(p),t))
    p.click('#kode button'); w(p,100); ok('solo spør om gruppeprosjekt','gruppeprosjekt' in p.inner_text('#omg')); p.screenshot(path='n4.png'); p.click('#omg-x'); ok('avbryt holder det solo',not p.is_visible('#omg') and len(faner(p))==4); p.click('#kode button'); p.fill('#omg-p','gruppe12'); p.click('#omg-f .p'); p.wait_for_selector('#gl'); w(p); ok('solo ble gruppe med møter og lenke',faner(p)==['Oppgaver','Felles','Gruppa','Innstillinger'],faner(p))
    p.fill('#ny-navn','x') if p.is_visible('#ny-navn') else None; fan(p,'inn'); p.click('#p-del'); p.click('#p-yes'); hjem(p)
    # navnebytte, passord, sletting
    ((p.is_visible('#meny-k') and p.click('#meny-k')),p.click('#meny [data-n="profil"]')); w(p); p.fill('#u-n','Karianne'); p.click('#u-ok'); w(p); p.go_back(); w(p); p.goto(url+'#'+k); p.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(p); ok('nytt navn følger med',any('Karianne' in x for x in rad(p)))
    p.click('#hjem'); hjem(p); ((p.is_visible('#meny-k') and p.click('#meny-k')),p.click('#meny [data-n="profil"]')); w(p); p.click('#u-ut'); w(p); p.fill('#r-u','kari@example.com'); p.click('#r-g'); p.click('#g-ok'); p.wait_for_selector('#g-2:not([hidden])'); p.fill('#g-k',brev()[-1]['subject'][:6]); p.fill('#g-p','heltnyttpassord'); p.click('#g-ok'); w(p,700); ok('glemt passord',p.is_visible('#hjem') or p.is_visible('#mine'))
    if not p.is_visible('#deg'): ((p.is_visible('#meny-k') and p.click('#meny-k')),p.click('#meny [data-n="profil"]')); w(p)
    p.click('#u-x'); p.fill('#pd-p','heltnyttpassord'); p.click('#pd-ok'); w(p,700); akt(q); ok('leder borte: den andre lederen tar over',any('Labrapport'==q.inner_text('#title') for _ in [0]) and not any('Karianne' in x for x in rad(q)),rad(q))
    fan(q,'gru'); q.click('#p-out'); w(q,150); ok('forlat spør først',q.is_visible('#pd-ok') and q.is_visible('#plan')); q.click('#pd-ok'); hjem(q); g.goto(url+'#'+k); g.reload(); g.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(g); fan(g,'gru'); g.click('#p-out'); w(g,150); ok('sier fra at prosjektet havner i papirkurven','papirkurven' in g.inner_text('#pd')); g.click('#pd-ok'); hjem(g); akt(g2); w(g2,600); ok('prosjekt uten brukere går i papirkurven',not g2.is_visible('#plan'))
    c.execute('reset role'); c.execute('select count(*) from gp.plans where slettet is not null'); ok('og kan hentes tilbake',c.fetchone()[0]>=1); c.execute("update gp.plans set slettet=now()-interval '31 days' where slettet is not null; select gp.rydd()"); c.execute('select (select count(*) from gp.plans),(select count(*) from gp.users where gjest)'); n2=c.fetchone(); c.execute('set role anon'); ok('ingen gjester igjen',n2[1]==0,n2)
    for t in ('users','tokens','meetings','koder','logg','people'):
        try: c.execute(f'select * from gp.{t}'); ok('tabell lukket '+t,False)
        except psycopg2.Error: ok('tabell lukket '+t,True)
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
