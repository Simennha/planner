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
    rad=lambda p:p.evaluate("Object.fromEntries([...document.querySelectorAll('#rows .who')].map(w=>[w.querySelector('b').textContent,[...document.querySelectorAll('#bls .bl')].filter(b=>Math.abs(parseFloat(b.style.top)-parseFloat(w.style.top)-28)<3).sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left)).map(b=>b.querySelector('b').textContent)]))")
    bred=lambda p:p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    def fil(p,t,n='plan.csv'): p.set_input_files('#i-f',{'name':n,'mimeType':'text/csv','buffer':t.encode()}); w(p,250)
    def opp(p,pw='gruppe12',navn=None):
        p.click('#np-k'); 
        if navn: p.fill('#np-t',navn)
        if pw and not p.is_visible('#np-p'): p.click('#type [data-s="0"]')
        if pw: p.fill('#np-p',pw)
        p.click('#np-ok'); p.wait_for_selector('#fane:not([hidden]) button'); w(p)
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p); p.fill('#bek-k',brev()[-1]['subject'][:6]); p.click('#bek-f .p'); w(p)
    ok('startsiden er ryddig',not any(p.is_visible(i) for i in('#new','#deg','#bli','#bek'))); p.screenshot(path='a1.png')

    p.click('#ny-p'); w(p); p.uncheck('#helg'); d0=p.evaluate("(()=>{const d=new Date();d.setDate(d.getDate()-7);return d.toISOString().slice(0,10)})()")
    fil(p,f'#prosjekt;Labrapport\n#start;{d0}\nid;oppgave;person;dager;avhengig_av\n1;Teori;Kari;4;\n2;Forsøk;Ola;5;\n3;Metode;Per;4;'); opp(p,'bjelke27'); k=p.evaluate('location.hash.slice(1)')
    q=ny(**MOB); reg(q,'ola@example.com','Ola'); hjem(q); q.click('#bli-v'); q.fill('#k-inn',k); q.fill('#k-p','bjelke27'); q.click('#k-ok'); q.wait_for_selector('#plan .bl:visible,#plan .ub:visible'); w(q)
    p.click('#mote-k'); p.click('#kf-a'); w(p,100); p.fill('#kf-t','Statusmøte'); p.fill('#kf-f input >> nth=0','29-12-26'); p.fill('#kf-s input >> nth=0','05-01-27'); p.click('#kf .p'); p.wait_for_selector('#fin:not([hidden])'); w(p,500)
    ok('dagene får ny farge, uten helg',p.locator('#days .fd').count()==6 and p.locator('#days .pul').count()==6,p.locator('#days .fd').count()); ok('én avstemning om gangen',not p.is_visible('#kf-a')); p.evaluate('scrollTo(0,0)'); w(p,200); p.screenshot(path='b1.png')
    C=lambda s,d,h:s.locator(f'.tim:visible .td[data-d="{d}"] .th[data-h="{h*4}"]'); K=lambda s,d,k:s.locator(f'.tim:visible .td[data-d="{d}"] .th[data-h="{k}"]')
    def mal(s,d1,h1,d2,h2):
        C(s,d1,h1).scroll_into_view_if_needed(); a=C(s,d1,h1).bounding_box(); z=K(s,d2,h2*4+3).bounding_box(); s.mouse.move(a['x']+10,a['y']+5); s.mouse.down(); s.mouse.move(z['x']+12,z['y']+6,steps=7); s.mouse.up(); w(s,1300)
    y0=p.locator('#days').bounding_box()['y']; ok('datobåndet står over blokkene',y0<p.locator('#bls .bl').first.bounding_box()['y'])
    p.locator('#days .fd').first.click(); w(p,500)
    a=K(p,'2026-12-29',9).bounding_box(); z=K(p,'2026-12-29',14).bounding_box(); p.mouse.move(a['x']+10,a['y']+5); p.mouse.down(); p.mouse.move(z['x']+12,z['y']+6,steps=5); w(p,80); ok('klokkeslett vises under drag',p.inner_text('.tv')=='10.15 til 11.45',p.locator('.tv').all_inner_texts()); p.screenshot(path='k1.png'); p.mouse.up(); w(p,1300); ok('merkelappen forsvinner',p.locator('.tv').count()==0)
    c.execute('reset role'); c.execute("select tider from gp.finn_svar"); td=c.fetchone()[0]; c.execute('set role anon'); ok('10.15 til 11.45 lagres',td=={'2026-12-29':'0'*9+'1'*6+'0'*33},td)
    # drag som slutter i grått lukker ikke; trykk i grått gjør det
    a=K(p,'2027-01-05',4).bounding_box(); g_=p.locator('#tim-p .tx').last.bounding_box(); p.mouse.move(a['x']+10,a['y']+5); p.mouse.down(); p.mouse.move(g_['x']+20,a['y']+5,steps=5); p.mouse.up(); w(p,500); ok('drag ut i grått blir stående',p.is_visible('#tim-p'))
    p.mouse.click(g_['x']+g_['width']/2,g_['y']+100); w(p,500); ok('trykk til høyre går til planen',p.is_visible('#bls .bl') and not p.is_visible('#tim-p')); w(p,900); c.execute('reset role'); c.execute("select tider->'2027-01-05' from gp.finn_svar"); ok('svaret er lagret likevel',c.fetchone()[0]=='0'*4+'1'+'0'*43); c.execute('set role anon')
    p.locator('#days .fd').first.click(); w(p,400); v=p.locator('#tim-p .tx').first; b_=v.bounding_box(); p.mouse.click(max(b_['x']+b_['width']/2,p.locator('#box').bounding_box()['x']+60),b_['y']+200); w(p,400); ok('trykk til venstre går til planen',p.is_visible('#bls .bl'))
    # møter ligger på Oppgaver
    ok('ingen møtefane',[x.strip() for x in p.locator('#fane button').all_inner_texts()]==['Oppgaver','Felles','Gruppa','Innstillinger']); p.click('#mote-k'); w(p); ok('panelet åpnes med planen synlig',p.is_visible('#mo') and p.is_visible('#bls .bl') and not p.is_visible('#kf-a')); p.click('#mn-v'); p.fill('#mn-t','Oppstart'); p.locator('#mn-a dato-felt input').first.press_sequentially('050127'); p.locator('#mn-a > input').press_sequentially('1015'); p.click('#m-n .p'); w(p,900); ok('datoen er markert',p.locator('#bort .dm').count()==1 and p.locator('#bort .dm').inner_text()=='5' and 'Oppstart' in p.locator('#bort .dm').get_attribute('title') and p.input_value('#me-t')=='Oppstart'); p.screenshot(path='k2.png')
    p.fill('#me-n','Vi ble enige.'); p.keyboard.press('Escape'); w(p,900); ok('Escape lukker og lagrer referatet',not p.is_visible('#mo')); ok('neste møte står i toppen',('Oppstart' in p.inner_text('#naa')) if p.is_visible('#naa') else True); p.screenshot(path='k3.png'); p.click('#bort .dm'); w(p); p.screenshot(path='/tmp/mote_feil.png'); a=p.locator('#me-n').bounding_box(); ok('trykk på datoen åpner referatet i sidepanelet',p.input_value('#me-n')=='Vi ble enige.' and a['x']>860 and a['y']<260 and not p.is_visible('#m-l'),a); p.screenshot(path='k7.png'); p.click('[data-alle]'); w(p); ok('alle møter',p.is_visible('#m-l')); p.click('#mn-v'); p.fill('#mn-t','Lab'); p.locator('#mn-a dato-felt input').first.press_sequentially('050127'); p.locator('#mn-a > input').press_sequentially('1400'); p.click('#m-n .p'); w(p,900); ok('to møter samme dag, én markering',p.locator('#bort .dm').count()==1 and 'Oppstart' in p.locator('#m-v [data-mt]').inner_text()); p.click('#m-v [data-mt]'); w(p); ok('bytter møte',p.input_value('#me-n')=='Vi ble enige.'); p.click('#me-mer summary'); ok('tid kan endres',p.is_visible('#me-a')); p.keyboard.press('Escape'); w(p)
    ok('Inviter står til venstre for Angre når det er ledig plass',p.is_visible('#inviter') and not p.is_visible('#kode') and p.locator('#inviter').bounding_box()['x']<(p.locator('#a-undo').bounding_box() or {'x':9999})['x'])
    fan(p,'inn'); w(p,200); p.screenshot(path='k8.png',full_page=True)
    with p.expect_download() as d: p.click('#s-rk')
    import docx; f=docx.Document(d.value.path()); z=[(x.style.name,x.text) for x in f.paragraphs]; d.value.save_as('ref.docx'); ok('referatene i ett Word-dokument',d.value.suggested_filename=='Referater Labrapport.docx' and [x[1] for x in z if x[0]=='Heading 1']==['Oppstart','Lab'] and ('Normal','Vi ble enige.') in z,(d.value.suggested_filename,z)); fan(p,'opp'); w(p,300)
    akt(q); w(q,900); ok('mobil: datoen er markert',q.locator('#uker .dm').count()==1 and bred(q)); q.screenshot(path='k4.png',full_page=True); q.locator('#uker .dm').click(); w(q,400); ok('mobil: møtet åpnes',q.input_value('#me-n')=='Vi ble enige.'); q.screenshot(path='k5.png'); q.keyboard.press('Escape'); q.click('#fin [data-t="svar"]'); w(q,500); q.evaluate("document.getElementById('box').scrollIntoView()"); q.screenshot(path='k6.png'); ok('mobil passer',bred(q))
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
