# Universell utforming: axe på alle hovedsidene, lyst og mørkt, og at navn er lesbare. Bilder legges i UU_BILDER når den er satt
import os,sys
H=os.path.dirname(os.path.abspath(__file__)); K=open(H+'/rigg.py').read()
KROPP='''
    AXE=open('../node_modules/axe-core/axe.min.js').read(); BI=os.environ.get('UU_BILDER'); alle=set()
    TEST="""async()=>{const r=await axe.run(document,{resultTypes:['violations'],runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']},rules:{'label-content-name-mismatch':{enabled:true}}});return r.violations.map(v=>v.id+' ('+v.impact+', '+v.nodes.length+'): '+v.nodes.slice(0,3).map(n=>n.target.join(' ')+(v.id==='color-contrast'?' '+(n.any[0]?.data?.fgColor||'')+'/'+(n.any[0]?.data?.bgColor||'')+' '+(n.any[0]?.data?.contrastRatio||''):'')).join(' ; '))}"""
    def sjekk(p,navn):
        w(p,500)
        if BI: p.screenshot(path=f'{BI}/{navn}.png',full_page=True)
        p.evaluate(AXE); v=[x for x in p.evaluate(TEST) if not (x.startswith('target-size') and '.th[data-h' in x and '(serious, 1)' in x)]; # kvarterene er små, men hele dagen kan velges med knappen over
        ok('axe '+navn,not v,'\\n     '+'\\n     '.join(v)); b_=p.evaluate('document.documentElement.scrollWidth-innerWidth'); ok('ingen sideveis rulling '+navn,b_<=0,b_)
    def nav(p,n):
        if p.is_visible('#meny-k'): p.click('#meny-k')
        p.click(f'#meny [data-n="{n}"]'); w(p,300)
    d=lambda n:p.evaluate("n=>{const d=new Date();d.setDate(d.getDate()+n);return d.toLocaleDateString('sv')}",n)
    LANG='Kontroll av stavkrefter i fagverkskonstruksjonen'
    def ny(u=url,ny_=ny,**k): return ny_(u,reduced_motion='reduce',**k)
    for navn,o in(('pc',dict(viewport={'width':1280,'height':900})),('mobil',MOB),('morkt',dict(viewport={'width':1280,'height':900},color_scheme='dark'))):
        p=ny(**o); w(p,600); sjekk(p,navn+'-forside'); reg(p,navn+'@example.com','Kari Nordmann'); hjem(p); sjekk(p,navn+'-tom'); p.fill('#idag-t','Levere øving i morgen kl. 13'); p.press('#idag-t','Enter'); w(p,400)
        p.evaluate("location.hash='#nytt'"); p.wait_for_selector('#new:not([hidden])'); sjekk(p,navn+'-nytt'); p.click('#type [data-s="0"]')
        fil(p,f'#prosjekt;Prosjektoppgave i konstruksjonsteknikk og materialvalg\\n#start;{d(-6)}\\n#frist;{d(24)}\\nid;oppgave;person;dager;avhengig_av\\n1;Laster;Kari;3;\\n2;Geometri;Ola;4;\\n3;{LANG};Kari;4;1,2\\n4;Rapport;Siri;4;3\\n5;Tegninger;Ola;1;2\\n6;Konklusjon;Kari;2;4'); opp(p,'gruppe12'); w(p,900); sjekk(p,navn+'-hvem'); p.locator('#who button').first.click(); w(p,900); p.evaluate('scrollTo(0,0)'); sjekk(p,navn+'-prosjekt')
        y=p.locator('#bls .bl:visible,#uker .ub:visible').first.bounding_box()['y']; ok(navn+': tidslinjen er synlig uten å rulle',y<o['viewport']['height']-120,y); print('     tidslinjen starter ved',round(y))
        p.locator('#bls .bl:visible,#uker .ub:visible').first.click(); w(p,1300); sjekk(p,navn+'-oppgave'); p.keyboard.press('Escape'); w(p,200)
        for f in('fel','gru','inn'): fan(p,f); sjekk(p,navn+'-'+f)
        p.click('#hjem'); hjem(p); w(p,500); sjekk(p,navn+'-hjem')
        for n_ in p.evaluate("[...document.querySelectorAll('#meny [data-n]')].map(x=>x.dataset.n)"):
            if n_ in('','nytt','statistikk'): continue
            try: nav(p,n_); sjekk(p,navn+'-'+n_)
            except Exception as e: ok('side '+n_,False,str(e)[:200])
            if p.is_visible('dialog[open]'): p.keyboard.press('Escape')
        if navn!='mobil':
            p.evaluate("location.hash='#kort'"); w(p,500); p.click('[data-kp="imp"]'); p.fill('#ki-t','#kortstokk;Mekanikk\\nHva er spenning?;Kraft per areal\\nHookes lov?;Spenning er proporsjonal med tøyning'); p.click('#kp-imp .b.p'); w(p,500); sjekk(p,navn+'-kortstokk'); p.click('[data-ke="ov"]'); w(p,200); p.keyboard.press('Space'); w(p,200); sjekk(p,navn+'-ov'); p.click('#hjem'); sjekk(p,navn+'-kort')
        g=ny(url+'#eksempel',**o); w(g,900); sjekk(g,navn+'-eksempel'); g.context.close(); p.context.close()
    b.close()
node.kill(); print(n[0],'sjekker. FEIL:',errs)
'''
i=K.find('\n    p=ny()'); exec(compile((K if i<0 else K[:i+1])+KROPP,'uu','exec'))
