# Flashcards: kortstokker, øving, CSV ut og inn, biblioteket, og bare øving på telefonen
import os
H=os.path.dirname(os.path.abspath(__file__)); K=open(H+'/rigg.py').read().replace("body=open(f[0]).read()","body=open(f[0]).read().replace('const leggStokk =','window.KT={lesKortCsv,etterSvar,trinn,iDag};const leggStokk =')")
KROPP=r'''
    BI=os.environ.get('UU_BILDER') or '/tmp'
    p=ny(); reg(p,'kari@example.com','Kari'); hjem(p); w(p,600); TK=json.loads(p.evaluate("localStorage.getItem('gp-bruker')"))['token']
    studie=lambda t=TK:rpc('gp_studie',{'token':t})[1]
    def nav(q,n):
        if q.is_visible('#meny-k'): q.click('#meny-k')
        q.click(f'#meny [data-n="{n}"]'); w(q,500)
    ok('fag og notater er borte',p.locator('#meny [data-n^="fag"],#idag-m').count()==0 and 'Fag og notater' not in p.inner_text('#meny')); nav(p,'kort'); ok('egen side',p.inner_text('#title')=='Flashcards' and 'ingen kortstokker' in p.inner_text('#ks-l')); ok('tomt bibliotek sier fra','ingen ferdige kortstokker' in p.inner_text('#bi-l').lower(),p.inner_text('#bi-l'))
    # egen kortstokk
    p.click('[data-kp="ny"]'); p.fill('#kn-t','Mekanikk 1'); p.fill('#kn-e','TKT4116'); p.press('#kn-e','Enter'); w(p,500); ok('ny kortstokk åpnes',p.inner_text('#title')=='Mekanikk 1' and p.evaluate('location.hash').startswith('#kort/b'))
    for s,v in(('Hva er $\\sigma$?','Spenning, $F/A$'),('Enhet for moment?','Nm'),('Hookes lov?','$\\sigma = E\\varepsilon$')): p.fill('#kt-s',s); p.fill('#kt-v',v); p.press('#kt-v','Control+Enter'); w(p,250)
    ok('tre kort',p.locator('#ks-t .kl').count()==3); w(p,900); j=studie(); ok('lagret hos serveren',len(j['bunke'])==1 and len(j['kort'])==3 and list(j['bunke'].values())[0]['tema']=='TKT4116',j)
    p.locator('#ks-t .kl').nth(1).click(); w(p,150); p.fill('#kr-v','Newtonmeter'); p.click('.kre .b.p'); w(p,300); ok('kort kan endres','Newtonmeter' in p.inner_text('#ks-t'))
    # eksport og import
    with p.expect_download() as d: p.click('[data-ke="ut"]')
    csv=open(d.value.path(),encoding='utf-8',newline='').read(); ok('CSV med navn og kort',d.value.suggested_filename=='Mekanikk 1.csv' and csv.startswith('\ufeff#kortstokk;Mekanikk 1\r\n#tema;TKT4116\r\nforside;bakside\r\n') and '"Enhet for moment?";"Newtonmeter"' in csv,csv)
    nav(p,'kort'); p.click('[data-kp="imp"]'); p.set_input_files('#ki-f',{'name':'x.csv','mimeType':'text/csv','buffer':csv.encode()}); w(p,600); ok('filen kommer like ut',p.inner_text('#title')=='Mekanikk 1' and p.locator('#ks-t .kl').count()==3); w(p,700)
    les=lambda t:p.evaluate("t=>KT.lesKortCsv(t)",t)
    a=les('Her er filen:\n```csv\n#kortstokk;Matte\nforside;bakside\n"Hva er ""e""?";"Grunntallet; ca. 2,718"\nDeriverte av x^2;2x; for alle x\n\nbare forside\n```\nHåper det hjelper'); ok('svar fra chat, anførselstegn og semikolon',a['t']=='Matte' and a['kort']==[{'s':'Hva er "e"?','v':'Grunntallet; ca. 2,718'},{'s':'Deriverte av x^2','v':'2x; for alle x'}] and a['hoppet']==1,a)
    a=les('#separator:tab\n#html:true\nHva er F?\tKraft<br>i <b>N</b>\tmerkelapp\n'); ok('tekstfil fra Anki',a['kort']==[{'s':'Hva er F?','v':'Kraft\ni N'}],a); a=les('a,b\n"c, d",e'); ok('komma som skille',[x['s'] for x in a['kort']]==['a','c, d'],a)
    nav(p,'kort'); p.click('[data-kp="imp"]'); p.fill('#ki-t','bare tull'); p.click('#kp-imp .b.p'); w(p,200); ok('ubrukelig tekst sier fra','Fant ingen kort' in p.inner_text('#ki-e'))
    p.context.grant_permissions(['clipboard-read','clipboard-write']); p.fill('#ks-pt','TMA4100'); p.click('#ks-ki button'); w(p,200); t=p.evaluate('navigator.clipboard.readText()').replace('\r',''); ok('bekreftelsen står under',p.inner_text('#ks-ps')=='Kopiert til utklippstavlen' and p.locator('#ks-ki textarea').count()==0); p.locator('#kort').screenshot(path=BI+'/prompt.png'); ok('prompten følger feltet','#kortstokk;TMA4100' in t and 'AskUserQuestion' in t and '30 kort' in t and 'forside;bakside' in t); m=p.evaluate("t=>KT.lesKortCsv(t.slice(t.indexOf('#kortstokk'),t.indexOf('Regler:')))",t); ok('malen i prompten kan importeres',len(m['kort'])==2 and '$f(x) \\to f(a)$' in m['kort'][1]['v'],m)
    p.screenshot(path=BI+'/kort-pc.png',full_page=True)
    # øving
    p.locator('#ks-l .kst').first.click(); w(p,300); p.screenshot(path=BI+'/kort-stokk.png',full_page=True); p.click('[data-ke="ov"]'); w(p,300); ok('forsiden først',p.is_visible('.ovs') and p.locator('.ovv').count()==0 and '3 igjen' in p.inner_text('#ks-o')); p.keyboard.press('Space'); w(p,250); ok('mellomrom viser svaret',p.is_visible('.ovv')); tx=p.inner_text('.ovb'); ok('avstanden står på knappene',all(x in tx for x in('Igjen','i dag','1 dag','4 dager')),tx); p.screenshot(path=BI+'/kort-ov.png')
    p.keyboard.press('1'); w(p,200); ok('igjen blir i bunken','3 igjen' in p.inner_text('#ks-o')); p.keyboard.press('Space'); w(p,150); p.keyboard.press('3'); w(p,200); ok('bra går ut','2 igjen' in p.inner_text('#ks-o')); p.click('#angre'); w(p,300); ok('svaret kan angres','3 igjen' in p.inner_text('#ks-o'))
    for _ in range(3): p.keyboard.press('Space'); w(p,150); p.keyboard.press('4'); w(p,200)
    ok('ferdig','Ferdig for nå' in p.inner_text('#ks-o')); w(p,900); i=[k for k in studie()['kort'].values() if k.get('i')]; ok('neste gang er lagret',len(i)==3 and all(k['i']==4 and k['d']>p.evaluate('KT.iDag()') for k in i),i)
    r=p.evaluate("()=>{let k={b:0},u=[];for(const g of [2,2,2,2,2])(k=KT.etterSvar(k,g),u.push(k.i));const gml=[0,1,2,3].map(g=>KT.trinn({b:3},g).i);return [u,gml]}"); ok('avstanden vokser, også for gamle kort',r[0]==sorted(r[0]) and r[0][:2]==[1,3] and r[1]==sorted(r[1]) and r[1][0]==0,r)
    # biblioteket: bare den som driver siden, kan legge inn
    f=rpc('gp_bib_legg',{'token':TK,'id':None,'navn':'X','tema':'','kort':[{'s':'a','v':'b'}]}); ok('andre kan ikke legge i biblioteket',f[1].get('message')=='ingen_tilgang',f); c.execute('reset role'); c.execute('update gp.users set admin=true'); c.execute('set role anon')
    p.reload(); w(p,900); nav(p,'kort'); p.locator('#ks-l .kst').first.click(); w(p,300); p.click('[data-ke="bib"]'); w(p,900); ok('lagt i biblioteket','Oppdater i biblioteket' in p.inner_text('#ks-h'),p.inner_text('#ks-h'))
    o=ny(); reg(o,'ola@example.com','Ola'); hjem(o); w(o,500); nav(o,'kort'); o.fill('#bi-q','tkt4116 mek'); w(o,800); ok('finner på emnekode',o.locator('#bi-l .nl').count()==1,o.inner_text('#bi-l')); o.click('#bi-l [data-bi]'); w(o,1200); ok('kortstokken legges til',o.locator('#ks-l .kst').count()==1 and '3 kort' in o.inner_text('#ks-l') and 'Åpne' in o.inner_text('#bi-l')); ok('vanlige brukere får ingen bibliotekknapp',(o.click('#ks-l .kst'),w(o,200),o.locator('[data-ke="bib"]').count())[2]==0)
    nav(o,'kort'); o.fill('#bi-q','kjemi'); w(o,800); ok('ingen treff','Ingen treff' in o.inner_text('#bi-l'))
    # slett og angre
    o.click('#ks-l .kst'); w(o,200); o.click('[data-ke="slett"]'); w(o,300); ok('slettet',o.locator('#ks-l .kst').count()==0); o.click('#angre'); w(o,900); ok('angret','3 kort' in o.inner_text('#ks-l')); OT=json.loads(o.evaluate("localStorage.getItem('gp-bruker')"))['token']; ok('alt tilbake hos serveren',len(studie(OT)['kort'])==3)
    # telefon: bare øving
    for navn,k in(('stående',MOB),('liggende',dict(viewport={'width':844,'height':390},screen={'width':844,'height':390},has_touch=True,is_mobile=True))):
        q=ny(**k); q.evaluate("u=>{localStorage.setItem('gp-bruker',u)}",o.evaluate("localStorage.getItem('gp-bruker')")); q.reload(); hjem(q); w(q,500); nav(q,'kort'); ok(navn+': ser kortstokkene',q.locator('#ks-l .kst:visible').count()==1); ok(navn+': kan ikke lage, importere eller hente',not any(q.is_visible(x) for x in('#ks-k','#kp-ny','#kp-imp','#ks-ki','#ks-b')))
        if navn=='stående': q.screenshot(path=BI+'/kort-mobil.png')
        q.click('#ks-l .kst'); w(q,300); ok(navn+': kan ikke endre, eksportere eller slette',not any(q.is_visible(x) for x in('#ks-n','#ks-t .kl','[data-ke="ut"]','[data-ke="red"]','[data-ke="slett"]')) and q.is_visible('[data-ke="ov"]')); q.click('[data-ke="ov"]'); w(q,250); q.click('.ovk'); w(q,200); ok(navn+': trykk på kortet viser svaret',q.is_visible('.ovv'))
        if navn=='stående': q.screenshot(path=BI+'/kort-mobil-ov.png')
        q.click('[data-kg="1"]'); w(q,900); ok(navn+': svaret lagres',any(x.get('i') for x in studie(OT)['kort'].values())); q.context.close()
    # gamle adresser og gamle kort
    rpc('gp_studie_lagre',{'token':OT,'endringer':json.dumps([{'c':'kort','id':'kgammel','data':{'s':'Gammelt','v':'Kort','f':'f1','n':'','b':2,'d':'2026-12-01'}}])}) if False else c.execute('select public.gp_studie_lagre(token=>%s,endringer=>%s)',(OT,json.dumps([{'c':'kort','id':'kgammel','data':{'s':'Gammelt','v':'Kort','f':'f1','n':'','b':2,'d':'2026-12-01'}}])))
    o.evaluate("location.hash='#fag/repetisjon'"); w(o,900); ok('gammel adresse går til kortene',o.evaluate('location.hash')=='#kort',o.evaluate('location.hash')); o.reload(); w(o,1200); ok('kort fra før ligger i «Andre kort»','Andre kort' in o.inner_text('#ks-l') and '1 å repetere' in o.inner_text('#ks-l'),o.inner_text('#ks-l')); o.click('[data-kov]'); w(o,300); ok('repeter på tvers','Gammelt' in o.inner_text('#ks-o')); o.click('#hjem'); w(o,200); ok('tilbake til kortstokkene først',o.evaluate('location.hash')=='#kort'); o.click('#hjem'); w(o,900); ok('startsiden sier fra','1 kort å repetere' in o.inner_text('#idag-h'),o.inner_text('#idag-h'))
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
'''
i=K.find('\n    p=ny()'); exec(compile((K if i<0 else K[:i+1])+KROPP,'kort','exec'))
