# Fokus med venner: vennekode, klynger på samme side, invitasjon til prosjekt og møte. Kjøres med samme CSP som på nett
import os,json as J
H=os.path.dirname(os.path.abspath(__file__)); K=open(H+'/rigg.py').read()
CSP=J.load(open(H+'/../vercel.json'))['headers'][0]['headers'][0]['value']
a="r.fulfill(body=open(f[0]).read(),content_type=f[1]+'; charset=utf-8')"; assert a in K
K=K.replace(a,"r.fulfill(body=open(f[0]).read(),headers={'content-type':f[1]+'; charset=utf-8','content-security-policy':CSP})").replace("url+'app.js':('app.js','text/javascript')","url+'app.js':('app.js','text/javascript'),url+'en':('en/index.html','text/html'),url+'en/app.js':('en/app.js','text/javascript')").replace("    else: r.abort()","    elif '/skrift/' in u: r.fulfill(body=open('skrift/'+u.split('/')[-1],'rb').read(),content_type='font/woff2')\n    else: r.abort()",1)
KROPP='''
    BI=os.environ.get('BILDER'); ta=lambda p,n:BI and p.screenshot(path=f'{BI}/{n}.png')
    gaa=lambda p,h:(p.evaluate("h=>location.hash=h",h),w(p,900)); tok=lambda p:json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']
    def sql(s,*a): lc.execute('reset role'); lc.execute(s,a); lc.execute('set role service_role')
    def okter(navn,antall,dager,fro): sql("insert into gp.studie(usr,slag,id,data) select u.id,'tre','x'||i,jsonb_build_object('min',case when i%%5=0 then 25*(1+i%%4) else (array[25,50,90,25,15,120])[1+(i*%s)%%6] end,'at',((extract(epoch from now())-%s*86400.0*(1-i/%s::numeric))*1000)::bigint)||case when i%%5=0 then '{\\"pomo\\":25}' else '{}' end::jsonb from gp.users u, generate_series(1,%s) i where u.name=%s",fro,dager,antall,antall,navn)
    # Midten av klyngen til en venn, funnet med klikk slik en bruker gjør
    def klikk_venn(p,i): p.locator('.kl-venner button').nth(i).focus(); p.keyboard.press('Enter'); w(p,1700)
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); o=ny(**MOB); reg(o,'ola@example.com','Ola'); hjem(o); s=ny(); reg(s,'siri@example.com','Siri Marie'); hjem(s)
    okter('Kari',60,70,1); okter('Ola',90,80,2); okter('Siri Marie',20,15,3); [(x.reload(),hjem(x)) for x in(p,o,s)]
    gaa(p,'#profil'); kode=p.inner_text('#vn-kode'); ok('vennekode på profilen',bool(re.fullmatch('[A-Z2-9]{4}-[A-Z2-9]{4}',kode)),kode); p.click('#vn-m [data-vk]'); w(p,200); ok('koden kopieres',p.evaluate('navigator.clipboard.readText()')==kode)
    p.fill('#vn-k',kode); p.press('#vn-k','Enter'); w(p,500); ok('egen kode avvises','egen kode' in p.inner_text('#vn-e'),p.inner_text('#vn-e')); p.fill('#vn-k','abc'); p.press('#vn-k','Enter'); w(p,200); ok('for kort kode','åtte tegn' in p.inner_text('#vn-e')); p.fill('#vn-k','AAAA-AAAA'); p.press('#vn-k','Enter'); w(p,500); ok('ukjent kode','Ingen har denne' in p.inner_text('#vn-e'),p.inner_text('#vn-e'))
    for x in(o,s): gaa(x,'#profil'); x.fill('#vn-k',kode.lower()); x.press('#vn-k','Enter'); w(x,800); ok('vennen er lagt til','Kari' in x.inner_text('#vn-l') and 'Du og Kari er venner' in x.inner_text('#vn-s'),x.inner_text('#vn-l'))
    ta(o,'mobil-profil'); gaa(p,'#fokus'); w(p,2200); ok('begge klyngene er på siden',p.locator('.kl-venner button').all_inner_texts()==['Se klyngen til Ola','Se klyngen til Siri Marie'] or sorted(p.locator('.kl-venner button').all_inner_texts())==['Se klyngen til Ola','Se klyngen til Siri Marie'],p.locator('.kl-venner button').all_inner_texts()); ok('klyngen er siden',p.evaluate("(()=>{const r=document.querySelector('#fk-kl canvas').getBoundingClientRect();return r.width>innerWidth-240&&Math.abs(r.bottom-innerHeight)<2&&document.documentElement.scrollHeight<=innerHeight+1})()"),p.evaluate("JSON.stringify([document.querySelector('#fk-kl canvas').getBoundingClientRect(),document.documentElement.scrollHeight])")); ta(p,'pc-lys')
    gul=lambda p:p.evaluate("(()=>{const c=document.querySelector('#fk-kl canvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i+3]&&d[i]>180&&d[i+1]>130&&d[i+2]<d[i]-60&&d[i+1]>d[i+2]+50)n++;return n})()")
    p.emulate_media(color_scheme='dark'); w(p,500); ta(p,'pc-mork'); p.emulate_media(color_scheme='light'); w(p,300)
    # Åpne en venn, og trykk i klyngen
    i=[x.split()[-1] for x in p.locator('.kl-venner button').all_inner_texts()].index('Ola'); klikk_venn(p,i); ok('navnet til vennen øverst',p.inner_text('#fk-navn')=='Ola' and p.inner_text('#fk-o').startswith('90 økter') and not p.is_visible('#fk-tid'),p.inner_text('.fk-u')); ta(p,'pc-venn'); p.focus('#fk-kl canvas'); p.keyboard.press('ArrowRight'); w(p,300); ok('en prikk hos vennen kan leses',' min, ' in p.inner_text('#fk-s'),p.inner_text('#fk-s'))
    p.click('[data-fk="pro"]'); ok('uten prosjekter','ikke med i noen gruppeprosjekter' in p.inner_text('#fk-l')); p.click('[data-fk="tilbake"]'); p.click('[data-fk="alle"]'); w(p,1500); ok('tilbake til alle',p.is_visible('#fk-tid') and p.is_visible('[data-fk="start"]'))
    b_=p.locator('#fk-kl canvas').bounding_box(); treff=False
    for fx in(.08,.16,.24,.32,.68,.76,.84,.92):
        for fy in(.3,.45,.6):
            p.mouse.click(b_['x']+b_['width']*fx,b_['y']+b_['height']*fy); w(p,120)
            if p.is_visible('#fk-navn'): treff=True; break
        if treff: break
    ok('trykk på en klynge åpner den',treff); w(p,1500); p.click('[data-fk="alle"]'); w(p,1500)
    # Prosjekt
    D=lambda n:p.evaluate("n=>{const d=new Date();d.setDate(d.getDate()+n);return d.toLocaleDateString('sv')}",n)
    gaa(p,'#nytt'); p.click('#type [data-s="0"]'); fil(p,f'#prosjekt;Fagverksbro\\n#start;{D(0)}\\n#frist;{D(20)}\\nid;oppgave;person;dager;avhengig_av\\n1;Laster;Kari;3;\\n2;Geometri;Ola;4;'); opp(p); P_=p.url.split('#')[1]; gaa(p,'#fokus'); w(p,1500); klikk_venn(p,[x.split()[-1] for x in p.locator('.kl-venner button').all_inner_texts()].index('Ola')); p.click('[data-fk="pro"]'); ta(p,'pc-inviter'); p.click(f'[data-pro="{P_}"]'); w(p,600); ok('invitasjon sendt','Ola er invitert til Fagverksbro' in p.inner_text('#fk-s'),p.inner_text('#fk-s'))
    gaa(o,''); o.reload(); w(o,1500); ok('tall på menyen',o.inner_text('#meny-v')=='1' or o.evaluate("document.getElementById('meny-v').textContent")=='1'); gaa(o,'#varsler'); ok('invitasjonen står i varsler','Kari inviterer deg til Fagverksbro' in o.inner_text('#inv-v'),o.inner_text('#vars')); ok('mobil: bredden',bred(o)); ta(o,'mobil-varsel'); o.click('#inv-v [data-ja]'); w(o,1500); ok('Ola er med i prosjektet',o.url.endswith(P_) and 'Fagverksbro' in o.inner_text('#title'),o.url); ok('tallet er borte',o.evaluate("document.getElementById('meny-v').textContent")=='')
    p.click(f'[data-fk="pro"]'); p.click(f'[data-pro="{P_}"]'); w(p,500); ok('alt med','alt med' in p.inner_text('#fk-s'),p.inner_text('#fk-s')); p.click('[data-fk="tilbake"]')
    # Møte
    p.click('[data-fk="mote"]'); w(p,900); ok('vennen er valgt i skjemaet',p.url.endswith('#avtal') and p.locator('#af-vl [aria-pressed="true"]').all_inner_texts()==['Ola'] and p.inner_text('#af-ok')=='Send forespørsel',p.inner_text('#avtny')); p.click('#af-vl [data-av]:text("Siri Marie")'); p.fill('#af-t','Labrapport'); ta(p,'pc-avtal'); p.click('#af-ok'); w(p,2000); ok('avtalen er laget','#m=' in p.url and 'Forespørselen er sendt' in p.inner_text('#toast-t'),p.url); M_=p.url.split('#')[1]
    s.reload(); w(s,1200); gaa(s,'#profil'); ok('møteinvitasjon på profilen','Kari vil avtale møte om Labrapport' in s.inner_text('#inv-p'),s.inner_text('#inv-p')); ta(s,'pc-profil'); s.click('#inv-p [data-ja]'); w(s,1500); ok('åpner tidene',s.url.endswith(M_) and 'Labrapport' in s.inner_text('#title'),s.url)
    o.evaluate("location.hash='#varsler'"); w(o,500); o.reload(); w(o,1200); o.click('#inv-v [data-nei]'); w(o,600); ok('avslått',o.inner_text('#inv-v')=='' and 'avslått' in o.inner_text('#toast-t'),o.inner_text('#inv-v'))
    gaa(p,'#avtal'); ok('ingen valgt neste gang',p.inner_text('#af-ok')=='Lag lenke' and p.locator('#af-vl [aria-pressed="true"]').count()==0)
    # Økt: skyggen toner ut, kameraet flyr inn, og den nye prikken havner i klyngen
    gaa(p,'#fokus'); w(p,2500); g0=gul(p); p.click('[data-fk="start"]'); w(p,4000); g1=gul(p); ok('skyggen toner ut',g0>1500 and g1<g0/10,(g0,g1)); ta(p,'pc-okt'); ok('ingen vennevalg under økten',p.locator('.kl-venner button').count()==0)
    p.evaluate("(()=>{const o=JSON.parse(localStorage['gp-c-okt']);o.t-=14*6e4;localStorage['gp-c-okt']=JSON.stringify(o);dispatchEvent(new StorageEvent('storage',{key:'gp-c-okt'}))})()"); w(p,1500); p.click('[data-fk="avslutt"]'); p.click('[data-fk="slutt"]'); w(p,5000); ok('ny prikk, og skyggen er tilbake',p.inner_text('#fk-o').startswith('61 økter') and gul(p)>g0*.7,(p.inner_text('#fk-o'),g0,gul(p))); ta(p,'pc-etter')
    # Mobil, engelsk og fjerning
    gaa(o,'#fokus'); w(o,2500); ok('mobil: bredden fokus',bred(o)); ta(o,'mobil-lys'); o.click('[data-m="pomo"]'); o.click('[data-fk="start"]'); w(o,3500); ta(o,'mobil-pomo'); o.click('[data-fk="avslutt"]'); o.click('[data-fk="slutt"]'); w(o,500)
    e=ny(url+'en'); e.click('#inn-t [data-i="1"]'); e.fill('#r-u','kari@example.com'); e.fill('#r-p','langtpassord'); e.click('#r-ok'); hjem(e); gaa(e,'#fokus'); w(e,2500); t=e.inner_text('#fokus')+e.get_attribute('#fk-kl canvas','aria-label'); ok('engelsk','sessions' in t and 'Your cluster' in t and not re.search('økt|klynge|[æøå]',t),t); gaa(e,'#profil'); t=e.inner_text('#deg'); ok('engelsk profil','Friend code' in t and 'Venn' not in t,t[:400]); e.context.close()
    gaa(p,'#profil'); p.locator('#vn-l .vn',has_text='Siri').locator('[data-vx]').click(); ok('spør først','Fjerne Siri Marie?' in p.inner_text('#vn-l')); p.click('#vn-l [data-vf]'); w(p,800); ok('fjernet','Siri' not in p.inner_text('#vn-l') and 'er fjernet' in p.inner_text('#vn-s'),p.inner_text('#vn-l')); gaa(s,'#fokus'); w(s,1800); ok('borte hos den andre også',s.locator('.kl-venner button').count()==0)
    p.click('#vn-ny'); w(p,500); ok('ny kode',p.inner_text('#vn-kode')!=kode and 'Ny kode er laget' in p.inner_text('#vn-s')); p.click('#u-ut'); w(p,800); ok('ingenting ligger igjen etter utlogging',p.evaluate("!localStorage['gp-c-venner']"))
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
'''
i=K.find('\n    p=ny()'); exec(compile((K if i<0 else K[:i+1])+KROPP,'klynge','exec'))
