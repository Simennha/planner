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
    os.makedirs('/tmp/so',exist_ok=True); ta=lambda p,n,f=False:(w(p,700),p.screenshot(path='/tmp/so/'+n+'.png',full_page=f))
    iso=lambda n:(dt.date.today()+dt.timedelta(n)).isoformat()
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    lk.cursor()
    def plan_(): lc.execute('reset role'); lc.execute("select gjoremal from gp.plans where title='Alene'"); x=lc.fetchone()[0]; lc.execute('set role service_role'); return x
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="1"]'); w(p)
    fil(p,f"#prosjekt;Alene\n#start;{iso(0)}\n#frist;{iso(30)}\n#helger;ja\nid;oppgave;person;dager;avhengig_av;beskrivelse;gjøremål\n1;Lese;Kari;3;;;Kapittel 1|Kapittel 2\n2;Skrive;Kari;4;1;;Utkast|Figurer\n3;Levere;Kari;1;2;;\n"); opp(p,None); w(p,700)
    ok('soloprosjekt har fanen',[x.strip() for x in p.locator('#fane button').all_inner_texts()]==['Oppgaver','Gjøremål','Fravær','Innstillinger'],p.locator('#fane button').all_inner_texts())
    fan(p,'gjm'); w(p,400); ok('oppgavenes gjøremål vises',p.locator('#gjm-o .gjo b').all_inner_texts()==['Lese','Skrive'],p.locator('#gjm-o .gjo b').all_inner_texts())
    p.click('#gjm-t'); p.keyboard.type('Handle papir'); p.keyboard.press('Enter'); w(p,500); p.keyboard.type('Ringe veileder'); p.keyboard.press('Enter'); w(p,700); ok('to på rad med Enter',p.locator('#gjm-l .sj').count()==2 and p.evaluate("document.activeElement.id")=='gjm-t')
    p.evaluate("navigator.clipboard.writeText('- Tre\\n- Fire')"); p.keyboard.press('Control+v'); w(p,900); ok('lim inn liste, lagret i databasen',[x['t'] for x in plan_()]==['Handle papir','Ringe veileder','Tre','Fire'],plan_())
    p.locator('#gjm-l input').first.click(); w(p,700); ok('kryss lagres',plan_()[0]['ok'] is True and p.inner_text('#gjm-n')=='1 av 4'); ta(p,'1')
    p.click('#gjm-x'); w(p,700); ok('fjern avkryssede',len(plan_())==3); p.keyboard.press('Control+z'); w(p,700); ok('kan angres',len(plan_())==4,plan_())
    p.locator('#gjm-o input').nth(0).click(); w(p,600); p.locator('#gjm-o input').nth(1).click(); w(p,800); ok('siste kryss gjør oppgaven ferdig',p.locator('#gjm-o details').count()==1 and p.locator('#gjm-o > .gjb b').all_inner_texts()==['Skrive'],p.inner_text('#gjm-o'))
    fan(p,'inn'); p.fill('#p-title','Alene'); p.fill('#mp-t','Utkast'); p.locator('#mp-d input').first.fill((dt.date.today()+dt.timedelta(5)).strftime('%d-%m-%y')); p.click('#mp-k'); w(p,800); ok('milepæl sletter ikke gjøremålene',len(plan_())==4)
    p.reload(); p.wait_for_selector('#fane:not([hidden]) button'); w(p,600); fan(p,'gjm'); w(p,400); ok('står etter ny lasting',p.locator('#gjm-l .sj').count()==4); p.locator('#gjm-o > .gjb .gjo').first.click(); w(p,700); ok('tittelen åpner oppgaven',p.input_value('#e-title')=='Skrive' and p.is_visible('#ark') and p.is_hidden('#gjm'))
    m=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Europe/Oslo',storage_state=p.context.storage_state()); m.route('**/*',serve); q=m.new_page(); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(p.url); q.wait_for_selector('#fane:not([hidden]) button'); w(q,600); q.locator('[data-f=gjm]').tap(); w(q,600); q.locator('#gjm-l label').nth(1).tap(); w(q,800); ok('mobil',plan_()[1]['ok'] is True and bred(q)); ta(q,'m1'); x=ny(**{'viewport':{'width':320,'height':640}}) if 0 else None; q.set_viewport_size({'width':320,'height':640}); w(q,400); ok('320 px',bred(q)); ta(q,'m2')
    p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); w(p); p.click('#type [data-s="0"]'); fil(p,f"#prosjekt;Gruppe\n#start;{iso(0)}\n#frist;{iso(30)}\nid;oppgave;person;dager\n1;A;Kari;3\n2;B;Ola;3\n"); opp(p,'gruppe12'); w(p,600); ok('gruppeprosjekt har ikke fanen',p.locator('[data-f=gjm]').count()==0)
    print(f'{n[0]} sjekker. FEIL:',errs)
node.kill()
