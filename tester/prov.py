from playwright.sync_api import sync_playwright
import os,re,glob
errs=[]
exe=glob.glob('/opt/pw-browsers/chromium-1243/*/chrome')
def info(p): return p.evaluate('''()=>[...document.querySelectorAll('.who')].map(w=>w.textContent+': '+[...document.querySelectorAll('.bl')].filter(b=>Math.abs(parseFloat(b.style.top)-parseFloat(w.style.top)-28)<3).sort((a,b)=>parseFloat(a.style.left)-parseFloat(b.style.left)).map(b=>b.querySelector('b').textContent).join(', ')).join('\\n')''')
def serve(r):
    u=r.request.url.split('#')[0].split('?')[0]
    f={'https://gruppeplan.test/':('index.html','text/html'),'https://gruppeplan.test/app.js':('app.js','text/javascript')}.get(u)
    if f: r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')
    elif 'supabase.co' in u or 'fonts.g' in u: r.continue_()
    else: r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=exe[0] if exe else '/usr/bin/google-chrome',proxy={'server':os.environ['HTTPS_PROXY']})
    def ny(**k):
        c=b.new_context(**k); c.route('**/*',serve); p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); return p
    p=ny(viewport={'width':1280,'height':1000}); p.goto('https://gruppeplan.test/'); p.wait_for_timeout(500); p.screenshot(path='1.png')
    p.click('#r-ok'); print('tomt:',p.inner_text('#r-e')); p.fill('#r-u','ola nordmann'); p.click('#r-ok'); p.wait_for_timeout(900); print(p.inner_text('#r-e')); p.fill('#r-u','prove.kari'); p.fill('#r-n','Testkari'); p.click('#r-ok'); p.wait_for_selector('#mine:not([hidden])',timeout=15000); p.wait_for_timeout(900)
    print(p.inner_text('#title'),'|',p.inner_text('#pl')); p.screenshot(path='2.png',full_page=True)
    p.click('#i-x'); print('navnefelt:',p.input_value('#n-0')); p.fill('#n-1','Testola'); p.click('#i-ok'); print('uten passord:',p.inner_text('#i-e')); p.fill('#i-p','bjelke27'); p.click('#i-ok'); p.wait_for_selector('.bl',timeout=15000); p.wait_for_timeout(500)
    kode=p.inner_text('#kode b'); print('KODE',kode,p.url); print(p.inner_text('#who')); print(info(p))
    q=ny(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2); q.goto('https://gruppeplan.test/#'+kode); q.wait_for_timeout(400); q.screenshot(path='7.png'); q.fill('#r-u','PROVE.KARI'); q.fill('#r-n','testola'); q.tap('#r-ok'); q.wait_for_timeout(1200); print('opptatt:',q.inner_text('#r-e')); q.fill('#r-u','prove_ola1'); q.tap('#r-ok'); q.wait_for_function("document.getElementById('k-e').textContent",timeout=15000); print('lenke:',q.input_value('#k-inn'),q.inner_text('#k-e')); q.fill('#k-p','feilfeil'); q.tap('#k-ok'); q.wait_for_timeout(1500); print('feil passord:',q.inner_text('#k-e')); q.screenshot(path='6.png'); q.fill('#k-p','bjelke27'); q.tap('#k-ok'); q.wait_for_selector('.bl',timeout=15000); q.wait_for_timeout(500)
    print('Ola via lenke:',q.inner_text('#who'),'| slett-knapp:',q.locator('#p-del').count(),'| passordfelt:',q.locator('#p-pw').count()); q.screenshot(path='3.png')
    q.locator('.bl:has-text("Metodekapittel")').tap(); q.wait_for_timeout(100); q.tap('#a-take'); q.wait_for_timeout(1500); print('note:',q.inner_text('#note') if q.is_visible('#note') else '-')
    p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); p.wait_for_timeout(1500); print('Kari ser:\n'+info(p))
    p.fill('#ny-navn','Bestille materiale'); p.click('#ny-ok'); p.wait_for_timeout(1200); p.click('#a-done') if p.locator('#a-done').count() else None
    p.reload(); p.wait_for_selector('.bl',timeout=15000); p.wait_for_timeout(500); print('Etter ny lasting:\n'+info(p).split('\n')[0]); p.screenshot(path='4.png')
    p.click('#hjem'); p.wait_for_selector('#pl [data-k]'); print('Hjem:',p.inner_text('#pl').replace('\n',' / ')); p.screenshot(path='5.png',full_page=True)
    p.fill('#k-inn','ab1'); p.click('#k-ok'); print(p.inner_text('#k-e')); p.fill('#k-inn','zzzzz'); p.click('#k-ok'); p.wait_for_timeout(1200); print(p.inner_text('#k-e')); p.fill('#k-p','bjelke27'); p.click('#k-ok'); p.wait_for_timeout(1200); print(p.inner_text('#k-e'))
    p.go_back(); p.wait_for_selector('.bl',timeout=15000); p.fill('#p-pw','nyttpass'); p.click('#p-pwb'); p.wait_for_timeout(1200); print('bytte:',p.inner_text('#note'))
    r=ny(viewport={'width':1000,'height':900}); r.goto('https://gruppeplan.test/'); r.fill('#r-u','Testny'); r.click('#r-ok'); r.wait_for_selector('#mine:not([hidden])',timeout=15000); r.fill('#k-inn',kode.lower()); r.fill('#k-p','bjelke27'); r.click('#k-ok'); r.wait_for_timeout(1500); print('gammelt passord:',r.inner_text('#k-e')); r.fill('#k-p','nyttpass'); r.click('#k-ok'); r.wait_for_selector('.bl',timeout=15000); r.wait_for_timeout(400); print('ny person:',r.inner_text('#who').replace('\n',' ')); r.click('[data-w="+"]'); r.wait_for_timeout(1500); print(r.inner_text('#who').replace('\n',' '),'|',info(r).split('\n')[-1])
    o=ny(viewport={'width':1000,'height':900}); o.goto('https://gruppeplan.test/'); o.fill('#r-u','prove_ola2'); o.fill('#r-n','Testola'); o.click('#r-ok'); o.wait_for_selector('#mine:not([hidden])',timeout=15000); o.fill('#k-inn',kode); o.fill('#k-p','nyttpass'); o.click('#k-ok'); o.wait_for_selector('.bl',timeout=15000); o.wait_for_timeout(300); print('OLA NR 2:',o.inner_text('#who').replace('\n',' ')); o.click('#hjem'); o.wait_for_timeout(900); print('brukernavn:',o.inner_text('#u-u')); o.fill('#u-n',''); o.click('#u-ok'); o.wait_for_timeout(900); print('tomt navn blir:',o.input_value('#u-n'))
    p.wait_for_timeout(400); p.click('#p-del'); p.click('#p-yes'); p.wait_for_selector('#mine:not([hidden])',timeout=15000); print('slettet, Kari:',p.inner_text('#title')); 
    q.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); q.wait_for_timeout(2500); print('Ola:',q.inner_text('#title'),'|',q.inner_text('#note'))
    for x in (p,q,r,o):
        if x.is_visible('#hjem'): x.click('#hjem'); x.wait_for_timeout(1000)
        x.click('#u-x'); x.click('#u-x'); x.wait_for_selector('#inn:not([hidden])',timeout=15000)
    print('brukere slettet')
    b.close()
print('FEIL',errs)
