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
    fil(p,'#prosjekt;Bjelke\n#start;2026-12-28\n#frist;2027-01-22\nid;oppgave;person;dager;avhengig_av;beskrivelse;ferdig;frist\n1;Alfa;Kari;4;;Hemmelig notat;;2027-01-08\n2;Beta;Kari;4;;;;\n3;Gamma;Person 2;5;1;;;\n4;Delta;Person 3;3;;;;'); opp(p,'gruppe12'); w(p,700); kode=p.url.split('#')[1]
    TK=lambda q:json.loads(q.evaluate("localStorage.getItem('gp-bruker')"))['token']; hent=lambda q=p:rpc('gp_hent',{'token':TK(q),'kode':kode})[1]
    fan(p,'inn'); p.fill('#mp-t','Internt'); p.evaluate("()=>{document.querySelector('#mp-d').value='2027-01-11'}"); p.click('#mp-k'); w(p,700); fan(p,'gru'); p.click('#gl-h'); w(p,700); gl=p.input_value('#gl')
    d=rpc('gp_gjest_se',{'lenke':gl.split('g=')[1]})[1]; j=json.dumps(d,ensure_ascii=False); ok('lenken gir bare datolinje og blokker','Hemmelig' not in j and 'Internt' not in j and '@' not in j and '2027-01-08' not in j and len(d['tasks'])==4,j[:400])
    g=ny(gl); g.wait_for_selector('#gj-f:visible'); g.wait_for_selector('#bls .bl'); w(g,600); g.screenshot(path='g1.png'); ok('gjesten ser blokkene og ikke mer',g.locator('#bls .bl:visible').count()==4 and g.locator('#ar path:visible').count()==0 and not any(g.is_visible(x) for x in('.verk','#naa','#ikke','#hj-b','#ark','#nytt','#meny-k')) and 'Internt' not in g.inner_text('body') and g.inner_text('#hjem')=='Jeg har bruker')
    g.locator('#bls .bl:has-text("Alfa")').click(); w(g); ok('opptatt rad kan ikke velges',g.locator('#gj-p [aria-pressed=true]').count()==0 and not g.is_visible('#ark')); g.locator('#bls .bl:has-text("Gamma")').click(); w(g); ok('trykk på en blokk velger personen',g.locator('#gj-p [aria-pressed=true]').inner_text()=='[Person 2]' and g.locator('.vrad').count()==1); g.fill('#gj-n','Nora'); w(g,300); g.screenshot(path='g2.png')
    y=lambda s:s.locator('#bls .bl:has-text("Gamma")').bounding_box(); a=y(g); g.evaluate("""()=>{window.S=[];const f=()=>{const e=[...document.querySelectorAll('#bls .bl')].find(x=>x.textContent.includes('Gamma'));S.push(e?Math.round(e.getBoundingClientRect().top)+'/'+Math.round(e.getBoundingClientRect().left)+'/'+Math.round(e.getBoundingClientRect().width):'borte');requestAnimationFrame(f)};f()}"""); g.click('#gj-ok'); g.wait_for_selector('#naa:not([hidden])'); w(g,1000); S=g.evaluate('S'); c_=y(g); g.screenshot(path='g3.png'); T=[int(x.split('/')[0]) for x in S if x!='borte']
    ok('blokkene er aldri borte og hopper ikke','borte' not in S and max(abs(T[i+1]-T[i]) for i in range(len(T)-1))<40 and abs(a['x']-c_['x'])<2 and abs(a['width']-c_['width'])<2,(a,c_,list(dict.fromkeys(S))[:40])); print('flyttet',c_['y']-a['y']); ok('gjesten er inne','Nora' in g.inner_text('#rows') and g.url.endswith('#'+kode) and g.is_visible('#fane') and g.locator('#ar path').count()>0)
    # plassbytte: bare lederen
    fan(g,'gru'); w(g); ok('gjest har ingen bytteknapp',g.locator('.pls,#p-bytt').count()==0); ok('medlem kan ikke bytte i databasen',rpc('gp_jeg_er',{'token':TK(g),'kode':kode,'person':'m2'})[1].get('message')=='bare_eier'); uid=next(x['id'] for x in hent()['members'] if x['name']=='Nora'); ok('gjest kan ikke bytte andre',rpc('gp_plass',{'token':TK(g),'kode':kode,'bruker':uid,'person':'m2'})[1].get('message')=='bare_eier')
    akt(p); fan(p,'gru'); w(p,600); s_=p.locator(f'#pl-{uid}'); ok('lederen ser valgene',[x.strip() for x in s_.locator('option').all_inner_texts()]==['Bytt plass','Bytt med Kari','Flytt til [Person 3]'],s_.locator('option').all_inner_texts()); p.screenshot(path='g4.png',full_page=True); s_.select_option(label='Bytt med Kari'); w(p,900); h=hent(); ok('to bytter plass',h['people'][h['me']]['name']=='Kari' and [t['title'] for t in h['tasks'].values() if t['who']==h['me']]==['Gamma'],(h['me'],h['people'])); nid=next(x['person'] for x in h['members'] if x['name']=='Nora'); ok('navnene fulgte med',h['people'][nid]['name']=='Nora' and h['people'][nid]['gjest'])
    p.locator(f'#pl-{uid}').select_option(label='Flytt til [Person 3]'); w(p,900); h=hent(); fri=[x['name'] for x in h['people'].values() if not x['tatt']]; ok('flytt til ledig plass',len(fri)==1 and [t['title'] for t in h['tasks'].values() if h['people'][t['who']]['name']=='Nora']==['Delta'],h['people']); akt(g); fan(g,'opp'); w(g,900); ok('gjesten følger med','Delta' in g.inner_text('#naa'),g.inner_text('#naa'))
    # ta over og gi tilbake. Nå: Kari har Gamma, Nora har Delta, en ledig har Alfa og Beta
    H=lambda t:next((i,x) for i,x in hent()['tasks'].items() if x['title']==t); NM=lambda pid_:hent()['people'][pid_]['name']; lag=lambda q,i,d_:rpc('gp_lagre',{'token':TK(q),'kode':kode,'endringer':[{'c':'tasks','id':i,'data':d_}]})[1]
    g.locator('#bls .bl:has-text("Beta")').click(); w(g); g.click('#a-take'); w(g,900); i,x=H('Beta'); ok('tatt over, hører fortsatt hjemme hos den andre',NM(x['who'])=='Nora' and NM(x['home'])!='Nora',x); eier0=x['home']; ok('kan ikke gis til en tredje',lag(g,i,{**x,'who':hent()['me']}).get('message')=='bare_leder'); ok('kan ikke slettes',lag(g,i,None).get('message')=='ikke_slette' and g.locator('#a-del').count()==0); w(g,300); ok('knapp for å gi tilbake',g.inner_text('#a-back').startswith('Gi tilbake til'),g.inner_text('#sel')); g.screenshot(path='g8.png'); g.click('#a-back'); w(g,900); ok('gitt tilbake',H('Beta')[1]['who']==eier0)
    g.locator('#bls .bl:has-text("Delta")').click(); w(g,500); i,x=H('Delta'); ok('fått oppgave: ingen vei bort for medlemmet',g.locator('#a-back,#a-del,#a-hvem').count()==0 and lag(g,i,{**x,'who':eier0}).get('message')=='bare_leder' and lag(g,i,None).get('message')=='ikke_slette',g.inner_text('#sel')); ok('lederen kan flytte den, og da hører den til der',lag(p,i,{**x,'who':eier0}).get('rev') and H('Delta')[1]['home']==eier0); lag(p,i,{**x})
    akt(g); w(g,500); g.click('#ny-k'); g.fill('#ny-navn','Egen'); g.locator('#ny button.p').click(); w(g,900); g.locator('#bls .bl:has-text("Egen")').click(); w(g,500); ok('egen oppgave kan slettes',g.locator('#a-del').count()==1); g.click('#a-del'); w(g,900); ok('slettet',not any(t['title']=='Egen' for t in hent()['tasks'].values())); i=rpc('gp_historikk',{'token':TK(g),'kode':kode,'eldre':None})[1]['kurv'][0]['id']; rpc('gp_gjenopprett_oppgave',{'token':TK(g),'kode':kode,'id':i}); ok('hentet tilbake som sin egen',H('Egen')[1]['av']==H('Egen')[1]['who']); lag(g,H('Egen')[0],None)
    # mobil
    m=ny(gl,**MOB); m.wait_for_selector('#uker .ub'); w(m,500); m.screenshot(path='g5.png'); m.locator('#uker .ub').last.click(); w(m,100); n2=m.locator('#gj-p button').first.inner_text(); m.click('#gj-p button'); m.fill('#gj-n','Per'); w(m,200); m.screenshot(path='g6.png'); m.click('#gj-ok'); m.wait_for_selector('#naa:not([hidden])'); w(m,900); ok('mobil: inne',m.is_visible('#uker') and bred(m)); m.screenshot(path='g7.png')
    f=ny(gl); f.wait_for_selector('#gj-p button'); w(f,400); ok('fullt: egen rad','egen rad' in f.inner_text('#gj-t')); f.fill('#gj-n','Siri'); f.click('#gj-ok'); w(f,1500); ok('fullt: inne','Siri' in f.inner_text('#rows'),f.inner_text('#rows')); x=ny(url+'#g=0123456789abcdef01234567'); w(x,900); ok('ugyldig lenke',x.is_visible('#inn') and bool(x.inner_text('#note').strip()),x.inner_text('#note'))
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
