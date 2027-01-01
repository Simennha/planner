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
lager={}
class S(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def go(self):
        b=self.rfile.read(int(self.headers.get('content-length') or 0)); p=self.path.split('?')[0]; st,j=200,{}
        if '/rpc/' in p:
            a=json.loads(b); f=p.split('/rpc/')[1]; assert re.match('gp_fil_[a-z]+$',f)
            try: lc.execute(f'select public.{f}('+','.join(f'{k} => %s' for k in a)+')',list(a.values())); j=lc.fetchone()[0]
            except psycopg2.Error as e: st,j=400,{'message':e.diag.message_primary}
        elif '/upload/sign/' in p: j={'url':'/object/opp/'+p.split('/')[-1]+'?token=t'}
        elif '/object/list/' in p: i=json.loads(b)['search']; j=[{'name':i,'metadata':{'size':len(lager[i])}}] if i in lager else []
        elif '/object/sign/' in p: j={'signedURL':'/object/ned/'+p.split('/')[-1]+'?token=t'}
        elif self.command=='DELETE': [lager.pop(i,0) for i in json.loads(b)['prefixes']]
        self.send_response(st); self.end_headers(); self.wfile.write(json.dumps(j).encode())
    do_POST=do_DELETE=go
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',5604),S).serve_forever,daemon=True).start();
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
    elif '/functions/v1/fil' in u:
        try: q=urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:5603/',r.request.post_data.encode(),method='POST')); st,b=q.status,q.read()
        except urllib.error.HTTPError as e: st,b=e.code,e.read()
        r.fulfill(status=st,body=b.decode(),content_type='application/json')
    elif '/object/opp/' in u: lager[u.split('?')[0].split('/')[-1]]=r.request.post_data_buffer; r.fulfill(body='{}')
    elif '/object/ned/' in u: hentet.append(u); r.fulfill(body=lager[u.split('?')[0].split('/')[-1]],headers={'content-disposition':'attachment; filename="x"'})
    else: r.abort()
n=[0]; hentet=[]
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
    fil(p,'#prosjekt;Bjelke\n#start;2026-12-28\n#frist;2027-01-15\nid;oppgave;person;dager;avhengig_av\n1;Alfa;Kari;4;\n2;Beta;Kari;4;\n3;Gamma;Person 2;5;1\n4;Delta;Person 3;3;'); opp(p,'gruppe12'); w(p,700); kode=p.url.split('#')[1]
    TK=lambda q:json.loads(q.evaluate("localStorage.getItem('gp-bruker')"))['token']; B=lambda t,q=p:q.locator(f':is(#bls .bl,#uker .ub):has-text("{t}"):visible').first; hent=lambda:rpc('gp_hent',{'token':TK(p),'kode':kode})[1]
    q=ny(); reg(q,'ola@example.com','Ola'); hjem(q); rpc('gp_bli_med',{'token':TK(q),'kode':kode,'passord':'gruppe12'}); q.evaluate(f"location.hash='#{kode}'"); q.wait_for_selector('#plan .bl:visible'); w(q); 
    if q.locator('#who [data-w="m1"]').count(): q.click('#who [data-w="m1"]')
    w(q,700); print(rad(q))
    # rettigheter i databasen
    h=hent(); alfa=next(i for i,t in h['tasks'].items() if t['title']=='Alfa'); lag=lambda q,i,d:rpc('gp_lagre',{'token':TK(q),'kode':kode,'endringer':[{'c':'tasks','id':i,'data':d}]})
    ok('medlem kan ikke slette andres',lag(q,alfa,None)[1].get('message')=='bare_egne'); ok('medlem kan ikke endre andres',lag(q,alfa,{**h['tasks'][alfa],'title':'X'})[1].get('message')=='bare_egne'); ok('leder satte ham på',lag(p,alfa,{**h['tasks'][alfa],'med':['m1']})[0]==200); ok('hjelper kan endre',lag(q,alfa,{**hent()['tasks'][alfa],'sjekk':[{'t':'a','ok':True}]})[0]==200,lag(q,alfa,hent()['tasks'][alfa]))
    # varsler
    v=rpc('gp_varsler',{'token':TK(q)})[1]; ok('varsel når noen setter deg på',any('satte deg på «Alfa»' in x['tekst'] for x in v),v)
    akt(p); B('Gamma').click(); w(p); p.fill('#k-t','Husk enheter'); p.click('#k-f button.b'); w(p,900); lag(p,alfa,{**hent()['tasks'][alfa],'done':True}); v=rpc('gp_varsler',{'token':TK(q)})[1]; ok('varsel om kommentar og klar oppgave',any('Husk enheter' in x['tekst'] for x in v) and any('er klart' in x['tekst'] for x in v),v); ok('ingen varsel til den som gjorde det',rpc('gp_varsler',{'token':TK(p)})[1]==[],rpc('gp_varsler',{'token':TK(p)})[1]); lag(p,alfa,{**hent()['tasks'][alfa],'done':False})
    q.click('#hjem'); hjem(q); w(q,600); ok('merke på menyen',q.inner_text('#meny-v')!=''); (q.is_visible('#meny-k') and q.click('#meny-k')); q.screenshot(path='r1.png'); q.click('#meny [data-n="varsler"]'); w(q,900); t=q.inner_text('#v-l'); ok('varslene vises',t.count('Alfa')>=2,t); q.screenshot(path='r2.png'); ok('de er lest',not q.is_visible('#meny-p')); q.locator('#v-l .tr').last.click(); q.wait_for_selector('#plan .bl:visible'); w(q,900); ok('varselet åpner oppgaven','Alfa' in q.inner_text('#sel'),q.inner_text('#sel')[:200])
    # filer
    akt(p); w(p,500); B('Alfa').click(); w(p); p.fill('#fil-u','https://evil.example/sharepoint.com/x'); p.locator('#fil-f .b').scroll_into_view_if_needed(); w(p,300); p.click('#fil-f .b'); w(p,300); ok('bare OneDrive godtas','OneDrive' in p.inner_text('#fil-e')); p.fill('#fil-u','https://studntnu-my.sharepoint.com/:w:/g/personal/kari/Eabc?e=1'); p.fill('#fil-n','Rapport & data'); p.locator('#fil-f .b').scroll_into_view_if_needed(); w(p,300); p.click('#fil-f .b'); w(p,900); fr=p.locator('#fil-l iframe.od'); ok('Word-filen vises i ramme',fr.count()==1 and 'action=embedview' in fr.get_attribute('src'),p.inner_html('#fil-l')); p.screenshot(path='r3.png')
    p.fill('#fil-u','<iframe src="https://onedrive.live.com/embed?resid=A%2112&amp;authkey=%21x&amp;em=2" width="402"></iframe>'); p.locator('#fil-f .b').scroll_into_view_if_needed(); w(p,300); p.click('#fil-f .b'); w(p,900); ok('innbyggingskode',p.locator('#fil-l iframe.od').count()==2 and 'authkey=%21x' in p.locator('#fil-l iframe.od').nth(1).get_attribute('src'),p.inner_html('#fil-l')); p.fill('#fil-u','https://studntnu-my.sharepoint.com/:b:/g/personal/kari/Epdf?e=1'); p.locator('#fil-f .b').scroll_into_view_if_needed(); w(p,300); p.click('#fil-f .b'); w(p,900); ok('PDF-lenke får forklaring, ikke tom ramme',p.locator('#fil-l iframe.od').count()==2 and 'innbyggingskoden' in p.inner_text('#fil-l') and 'PDF' in p.inner_text('#fil-l'))
    akt(q); w(q,600); ok('andre ser lenkene',q.locator('#fil-l .lk').count()==3 and q.locator('#fil-l [data-fs]').count()==0); fid=hent()['filer'][0]['id']; ok('andre kan ikke fjerne dem',rpc('gp_fil_slett',{'token':TK(q),'kode':kode,'id':fid})[0]==400); ok('databasen avviser andre adresser',rpc('gp_fil_ny',{'token':TK(p),'kode':kode,'oppgave':'t1','navn':'x','lenke':'https://sharepoint.com.evil.no/x'})[1]['message']=='ugyldig_onedrive')

    p.locator('#fil-l [data-fs]').first.scroll_into_view_if_needed(); w(p,300); p.locator('#fil-l [data-fs]').first.click(); p.locator('#fil-l [data-fs]').first.click(); w(p,1000); ok('lenke fjernes',p.locator('#fil-l .lk').count()==2)
    # papirkurv og historikk
    B('Beta').click(); w(p); p.click('#a-del'); w(p,900); fan(p,'gru'); p.click('[data-his="0"]'); w(p,600); t=p.inner_text('#his-v'); ok('historikk og papirkurv','Beta' in t and 'slettet «Beta»' in t,t); p.screenshot(path='r4.png',full_page=True); p.click('[data-kurv]'); w(p,1200); ok('oppgave hentes tilbake',any(x['title']=='Beta' for x in hent()['tasks'].values()) and p.locator('[data-kurv]').count()==0)
    # leselenke
    p.click('[data-ll="hent"]'); w(p,900); ll=p.input_value('#ll'); r1=ny(ll); r1.wait_for_selector('#plan .bl:visible'); w(r1,500); r1.screenshot(path='r5.png'); B('Alfa',r1).click(); w(r1); r1.screenshot(path='r6.png')
    ok('leser ser planen uten knapper',r1.is_hidden('#fane') and r1.is_hidden('#ny-k') and r1.is_hidden('#kode') and r1.is_hidden('#komm') and r1.is_hidden('#fil') and r1.locator('#sel button:visible,#sel input:visible:enabled').count()==0,r1.inner_text('body')[:300]); a=B('Beta',r1).bounding_box(); r1.mouse.move(a['x']+30,a['y']+20); r1.mouse.down(); r1.mouse.move(a['x']+30,a['y']+140,steps=6); r1.mouse.up(); w(r1,500); ok('leser kan ikke dra',abs(B('Beta',r1).bounding_box()['y']-a['y'])<3)
    d=rpc('gp_les',{'lenke':ll.split('l=')[1]})[1]; ok('leser får ikke e-post, kommentarer eller møter','@' not in json.dumps(d) and d['kommentarer']==[] and d['meetings']=={},d)
    p.click('[data-ll="av"]'); w(p,800); r2=ny(ll); w(r2,900); ok('avslått lenke stenger','virker ikke' in r2.inner_text('#note'),r2.inner_text('#note'))
    # slett prosjekt og hent tilbake
    fan(p,'inn'); p.click('#p-del'); p.click('#p-yes'); hjem(p); w(p,600); ok('prosjektet er borte',p.locator('.pn:visible').count()==0 and p.locator('#sl-l [data-sl]').count()==1); ok('andre når det ikke',rpc('gp_hent',{'token':TK(q),'kode':kode})[1].get('message')=='ingen_tilgang'); p.click('#sl-l summary'); p.screenshot(path='r7.png'); p.click('#sl-l [data-sl]'); w(p,900); ok('prosjektet er tilbake',p.locator('#alt .pn').count()==1)
    # kalender med samme datoer som planen
    nk=rpc('gp_kalendernokkel',{'token':TK(q),'ny':True})[1]['nokkel']; j=rpc('gp_kalender',{'nokkel':nk})[1]; open('/tmp/kal.json','w').write(json.dumps(j)); open('/tmp/kal.mjs','w').write("import fs from 'node:fs'; const {lag}=await import('file://'+process.cwd()+'/../db/kalender.ts'); console.log(lag(JSON.parse(fs.readFileSync('/tmp/kal.json')).planer,new Date('2027-01-05T10:00:00Z')))"); o=subprocess.run(['node','--experimental-strip-types','--no-warnings','/tmp/kal.mjs'],capture_output=True,text=True); k=o.stdout; ok('kalenderen har egne og felles oppgaver','SUMMARY:Gamma' in k and 'SUMMARY:Alfa' in k and 'SUMMARY:Delta' not in k,k+o.stderr); ok('kalenderen strekker det forsinkede',re.search(r'DTSTART;VALUE=DATE:20261228\r?\nDTEND;VALUE=DATE:20270106\r?\nSUMMARY:Alfa',k) is not None and re.search(r'DTSTART;VALUE=DATE:20270106\r?\nDTEND;VALUE=DATE:20270111\r?\nSUMMARY:Gamma',k) is not None,k)
    print(n[0],'sjekker. FEIL:',errs)
node.kill()
