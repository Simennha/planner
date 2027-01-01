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
KALS={}
def hent(a):
    try:
        lc.execute('select public.gp_kal_start(%s,%s,%s)',(a.get('token'),a.get('lenke'),a.get('id'))); s=lc.fetchone()[0]
        if not s.get('lenke'): return 200,{'ok':True}
        t=KALS.get(s['lenke'])
        if not t: return 400,{'message':'kalender_avvist'}
        k=json.loads(subprocess.run(['node','--experimental-strip-types','--no-warnings','-e',"import('/home/claude/gp/db/hent.ts').then(m=>{let t='';process.stdin.on('data',d=>t+=d).on('end',()=>console.log(JSON.stringify(m.les(t))))})"],input=t,capture_output=True,text=True).stdout)
        lc.execute('select public.gp_kal_lagre(%s,%s,%s,%s,%s,null)',(s['usr'],s['lenke'],k['navn'],json.dumps(k['opptatt']),json.dumps(k['frister']))); return 200,{'ok':True,'opptatt':len(k['opptatt']),'frister':len(k['frister'])}
    except psycopg2.Error as e: return 400,{'message':e.diag.message_primary}
errs=[];url='https://gruppeplan.test/'
def serve(r):
    u=r.request.url.split('#')[0]; f={url:('index.html','text/html'),url+'personvern.html':('personvern.html','text/html'),url+'vilkar.html':('vilkar.html','text/html'),url+'app.js':('app.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif '/rpc/' in u:
        st,j=rpc(u.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
    elif '/functions/v1/hent' in u: st,j=hent(json.loads(r.request.post_data)); r.fulfill(**(dict(status=204,body="") if st==200 and j is None else dict(status=st,body=json.dumps(j),content_type="application/json")))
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
    def opp(p,pw='x',navn=None):
        p.click('#np-k'); 
        if navn: p.fill('#np-t',navn)
        if pw and not p.is_visible('#np-p'): p.click('#type [data-s="0"]')
        if pw: p.fill('#np-p',pw)
        p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)


    import os,datetime as dt
    os.makedirs('/tmp/pc',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/pc/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    def q(s,*a): lc.execute('reset role'); lc.execute(s,a); x=lc.fetchall(); lc.execute('set role service_role'); return x
    inn_=lambda: [r[0] for r in q('select data from gp.innboks order by laget')]
    N=dt.date.today(); neste=lambda k:(N+dt.timedelta((k-N.weekday())%7)).isoformat()
    ok('tom innboks har felt',p.is_visible('#idag-t')); p.click('#idag-t'); p.keyboard.type('Labrapport fredag'); p.keyboard.press('Enter'); w(p,400); p.keyboard.type('Øving hver tirsdag'); p.keyboard.press('Enter'); w(p,400); p.keyboard.type('Kjøpe batterier'); p.keyboard.press('Enter'); w(p,400)
    ok('frist leses av teksten',inn_()==[{'t':'Labrapport','d':neste(4)},{'t':'Øving','d':neste(1),'g':'1'},{'t':'Kjøpe batterier'}],inn_())
    H=lambda v:p.evaluate("v=>{const x=[];return null}",v)
    p.locator('#idag-l .sj',has_text='Øving').locator('input').click(); w(p,500); ok('fast oppgave får ny frist',[x['d'] for x in inn_() if x['t']=='Øving']==[(dt.date.fromisoformat(neste(1))+dt.timedelta(7)).isoformat()],inn_()); p.click('#angre'); w(p,500); ok('og kan angres',[x['d'] for x in inn_() if x['t']=='Øving']==[neste(1)])
    p.locator('#idag-l .sj',has_text='batterier').locator('input').click(); w(p,500); ok('kryss fjerner',len(inn_())==2)
    # Prosjekt
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="1"]'); w(p); fil(p,f"#prosjekt;Bro\n#start;{iso(0)}\n#frist;{iso(9)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n1;Laster;Kari;4;;Viktig tekst;Egenlast|Snø\n2;Skrive;Kari;4;1;;\n"); opp(p,None); w(p,500); p.click('#hjem'); hjem(p); w(p,600)
    ok('oppgaven viser neste gjøremål','Egenlast' in p.inner_text('#idag-l') and 'Laster, Bro' in p.inner_text('#idag-l'),p.inner_text('#idag-l'))
    p.locator('#idag-l .sj',has_text='Egenlast').locator('input').click(); w(p,800); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('kryss herfra lagres uten å miste beskrivelsen',d['desc']=='Viktig tekst' and d['sjekk'][0]['ok'] and not d['done'] and 'Snø' in p.inner_text('#idag-l'),d)
    p.locator('#idag-l .sj',has_text='Snø').locator('input').click(); w(p,800); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('siste kryss gjør ferdig',d['done'] and d['gjort']==iso(0) and 'Snø' not in p.inner_text('#idag-l'),(d,p.inner_text('#idag-l'))); p.click('#angre'); w(p,900); d=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('angre åpner igjen',not d['done'] and not d['sjekk'][1]['ok'],d)
    # Kalender
    ev=lambda *s:'BEGIN:VEVENT\r\n'+'\r\n'.join(s)+'\r\nEND:VEVENT\r\n'; D=lambda n:(N+dt.timedelta(n)).strftime('%Y%m%d')
    KALS['https://canvas.no/feed.ics']='BEGIN:VCALENDAR\r\nX-WR-CALNAME:Canvas\r\n'+''.join(ev(f'UID:event-assignment-{i}',f'DTSTART;VALUE=DATE:{D(20+i)}',f'SUMMARY:Innlevering {i} [TMA4100]') for i in range(3))+''.join(ev(f'UID:f{i}',f'DTSTART;TZID=Europe/Oslo:{D(i)}T080000',f'DTEND;TZID=Europe/Oslo:{D(i)}T{19 if i<9 else 12}0000','SUMMARY:Hemmelig møte') for i in range(1,12))+'END:VCALENDAR'
    p.evaluate("location.hash='#profil'"); p.wait_for_selector('#kl-t'); p.fill('#kl-t','https://canvas.no/feil'); p.click('#kl-f .b'); w(p,900); ok('feil lenke gir beskjed','virker ikke' in p.inner_text('#kl-e'),p.inner_text('#kl-e')); p.fill('#kl-t','https://canvas.no/feed.ics'); p.click('#kl-f .b'); w(p,1200); ok('koblet til','11 avtaler og 3 frister' in p.inner_text('#kl-e') and 'Canvas' in p.inner_text('#kl-l'),p.inner_text('#kl-e')); ta(p,'profil',True)
    ok('titler på avtaler lagres ikke','Hemmelig' not in str(q('select opptatt,frister from gp.kalendere'))); st,j=rpc('gp_hjem',{'token':json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']}); ok('lenken sendes aldri ut igjen','canvas.no' not in json.dumps(j))
    p.click('#hjem'); hjem(p); w(p,700); ok('frister som forslag',p.locator('.sj.fr').count()==3); print(p.inner_text('#idag-h').replace('\n',' / ')); ok('varsler når tiden ikke strekker til','Du mangler rundt' in p.inner_text('#idag-h')); ta(p,'hjem1')
    p.locator('.sj.fr button.pl-k').first.click(); w(p,500); ok('ett trykk legger til',any(x.get('u')=='event-assignment-0' and 'TMA4100' in x['t'] for x in inn_()) and p.locator('.sj.fr').count()==2,inn_())
    p.locator('.sj.fr button[data-fs]').first.click(); w(p,500); ok('skjul',p.locator('.sj.fr').count()==1)
    lc.execute('reset role'); lc.execute("update gp.kalendere set frister=jsonb_set(frister,'{0,d}',to_jsonb(%s::text))",(iso(25),)); lc.execute('set role service_role'); akt(p); w(p,700); ok('flyttet frist følger med',any(x.get('u')=='event-assignment-0' and x['d']==iso(25) for x in inn_()) and 'er flyttet til' in p.inner_text('#note'))
    def krl(args,inn):
        fn=args[5].split('/rpc/')[1]; assert 'apikey: ' in args[7] and not any('token' in a or 'passord' in a for a in args)
        if NEDE[0]: return ' 000'
        st,j=rpc(fn,json.loads(inn)); return ('' if j in (None,'') else json.dumps(j,ensure_ascii=False))+f' {st}'
    NEDE=[False]; HTML=open('/home/claude/gp/pc/index.html').read(); FI={k:open('/home/claude/gp/pc/'+k).read() for k in('modell.js','pc.js')}; NE={'/pc':open('pc/index.html').read(),'/pc.js':FI['pc.js'],'/pc-modell.js':FI['modell.js']}
    MOCK="""window.claude={use:async()=>({childProcess:{spawn(cmd,args){const L={};let inn='';window._cmd=cmd;return{stdout:{on:(e,f)=>{L.ut=f}},stderr:{on(){}},on:(e,f)=>{L[e]=f},stdin:{write:async d=>{inn+=d},end:async()=>{const r=await krl(args,inn);L.ut(r.slice(0,50));L.ut(r.slice(50));L.close(0)}}}}},os:{platform:async()=>'win32'},app:{dock:{setIcon:async()=>({})}},window:{setOptions:async()=>({})},permissions:{state:async()=>'granted'},install:{state:async()=>'installed'}})}"""
    def pc(mock=True,vp=(1120,760),**k):
        cx=b.new_context(viewport={'width':vp[0],'height':vp[1]},timezone_id='Europe/Oslo',**k); y=cx.new_page(); y.on('pageerror',lambda e:errs.append(str(e))); y.expose_function('krl',krl)
        if mock: y.add_init_script(MOCK)
        y.route('**/*',lambda r:r.fulfill(body=HTML,content_type='text/html; charset=utf-8') if r.request.url=='https://pc.test/' else r.fulfill(body=FI[r.request.url.split('/')[-1]],content_type='text/javascript; charset=utf-8') if r.request.url.startswith('https://pc.test/') and r.request.url.endswith('.js') else r.abort()); y.goto('https://pc.test/'); w(y,600); return y
    y=pc(False); ok('eksempel uten app','eksempel' in y.inner_text('#av') and y.locator('.bl').count()>=5 and y.is_hidden('#inn')); ta(y,'eks',True)
    y=pc(); ok('ber om innlogging',y.is_visible('#inn') and y.is_hidden('#app')); ta(y,'inn'); y.fill('#e','kari@example.com'); y.fill('#p','feil passord'); y.click('#inn .b'); w(y,500); ok('feil passord','Feil e-post' in y.inner_text('#inn-f'),y.inner_text('#inn-f')); y.fill('#p','langtpassord'); y.click('#inn .b'); w(y,900); ok('innlogget',y.is_visible('#app') and 'Oppdatert' in y.inner_text('#st'),(y.inner_text('#inn-f'),y.inner_text('#st'))); ta(y,'pc1',True)
    ok('gjøremål fra nettsiden','Snø' in y.inner_text('#gj') and 'Labrapport' in y.inner_text('#gj'),y.inner_text('#gj')); ok('tidslinjen øverst, ingen oppgaveboks',y.locator('.bl').count()==2 and y.locator('.ra h2').all_inner_texts()==['Tidslinje','Gjøremål'] and y.locator('#tl').bounding_box()['y']<y.locator('#gj').bounding_box()['y'],y.locator('.ra h2').all_inner_texts())
    y.click('#ny-t'); y.keyboard.type('Ringe Åse 12. jan «nå»'); y.keyboard.press('Enter'); w(y,600); ok('nytt gjøremål lagres, også æøå',any(x['t']=='Ringe Åse «nå»' and x['d'].endswith('-01-12') for x in inn_()),inn_())
    y.locator('.bl',has_text='Laster').click(); w(y,300); ok('blokk viser oppgavens gjøremål',y.inner_text('#gj-o')=='Laster' and y.is_hidden('#ny') and y.locator('#gj .sj').count()==2 and 'Hele oppgaven' not in y.inner_text('#gj'),y.inner_text('#gj')); y.locator('#gj .sj',has_text='Snø').locator('input').click(); w(y,700); dd=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('siste kryss gjør ferdig',dd['done'] and dd['desc']=='Viktig tekst',dd); ta(y,'pc2',True); y.click('#to-k'); w(y,700); dd=q("select data from gp.tasks where data->>'title'='Laster'")[0][0]; ok('angre',not dd['done'] and not dd['sjekk'][1]['ok'],dd); y.click('#alle'); w(y,200); ok('vis alle',y.inner_text('#gj-o')=='Gjøremål' and y.is_visible('#ny'))
    y.locator('#gj .sj',has_text='Øving').locator('input').click(); w(y,600); ok('ukentlig får ny frist',[x['d'] for x in inn_() if x['t']=='Øving'][0]>neste(1),inn_())
    NEDE[0]=True; y.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); w(y,500); ok('uten nett','kontakt' in y.inner_text('#st'),y.inner_text('#st')); NEDE[0]=False
    y.reload(); w(y,900); ok('husker innloggingen',y.is_visible('#app') and 'Oppdatert' in y.inner_text('#st')); y.set_viewport_size({'width':390,'height':800}); w(y,500); ok('smalt vindu',y.evaluate("document.documentElement.scrollWidth")<=390); ta(y,'pc3',True); y.set_viewport_size({'width':940,'height':720}); y.emulate_media(color_scheme='dark'); w(y,300); ta(y,'pc4',True); y.click('#ut'); w(y,500); ok('logg ut',y.is_visible('#inn') and not y.evaluate("localStorage.getItem('gp-token')"))
    # En annen bruker får bare sitt eget
    o=ny(); reg(o,'ola@example.com','Ola'); y.fill('#e','ola@example.com'); y.fill('#p','langtpassord'); y.click('#inn .b'); w(y,900); ok('Ola ser ikke Karis plan',y.is_visible('#app') and 'Ingenting' in y.inner_text('#gj') and 'Bro' not in y.inner_text('#app'),y.inner_text('#app'))
    # Utgaven på nettsiden, uten Claude
    cx=b.new_context(viewport={'width':940,'height':720},timezone_id='Europe/Oslo'); v=cx.new_page(); v.on('pageerror',lambda e:errs.append(str(e)))
    def nett(r):
        a=r.request.url.replace('https://gruppeplan.vercel.app','')
        if a in NE: r.fulfill(body=NE[a],content_type=('text/html' if a=='/pc' else 'text/javascript')+'; charset=utf-8')
        elif '/rpc/' in a: st,j=rpc(a.split('/rpc/')[1],json.loads(r.request.post_data)); r.fulfill(status=204 if j in(None,'') else st,body='' if j in(None,'') else json.dumps(j),headers={'Access-Control-Allow-Origin':'*'},content_type='application/json')
        else: r.abort()
    v.route('**/*',nett); v.goto('https://gruppeplan.vercel.app/pc'); w(v,500); ok('nett: innlogging først, uten Claude-tekst',v.is_visible('#inn') and 'Claude' not in v.inner_text('body'),v.inner_text('body')); v.fill('#e','kari@example.com'); v.fill('#p','langtpassord'); v.click('#inn .b'); w(v,900); ok('nett: samme plan','Labrapport' in v.inner_text('#gj') and v.locator('.bl').count()==2); v.locator('#gj .sj',has_text='Snø').locator('input').click(); w(v,600); ok('nett: kryss lagres',q("select data from gp.tasks where data->>'title'='Laster'")[0][0]['done']); ta(v,'nett')
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
