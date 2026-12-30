import json,datetime
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
F={}
def font(w):
    if w not in F: F[w]=instantiateVariableFont(TTFont('/tmp/lf/package/files/libre-franklin-latin-wght-normal.woff2'),{'wght':w})
    return F[w]
def kern(f,a,b): return 0
def ord_(t,w,x0=0,sp=-14,skip=''):
    "tekst som kurver, grunnlinje i y=0, 1000 enheter per em"
    f=font(w); gs=f.getGlyphSet(); cm=f.getBestCmap(); s=1000/f['head'].unitsPerEm; x=x0; d=''; pos=[]
    for c in t:
        g=gs[cm[ord(c)]]; p=SVGPathPen(gs,ntos=lambda v:str(round(v))); g.draw(TransformPen(p,(s,0,0,-s,x,0))); b=BoundsPen(gs); g.draw(b)
        pos.append((x,x+g.width*s,x+b.bounds[0]*s,x+b.bounds[2]*s)); d+='' if c in skip else p.getCommands(); x+=g.width*s+sp
    return d,x-sp,pos
INK,ACC='#20242c','#28407a'
def b(ink='currentColor',acc=ACC,h=40,cls=''):
    "B: l-en er strek for i dag"
    d,_,pos=ord_('Gruppeplan',700,skip='l'); l=pos[7]; w=l[3]-l[2]; k=round(l[2]); w=round(w)
    x0=round(pos[0][2]); x1=round(pos[-1][3]); top,bot=-900,215
    return f'<svg {cls} style="display: block; align-self: flex-start" viewBox="{x0} {top} {x1-x0} {bot-top}" height="{h}" role="img" aria-label="Gruppeplan"><path fill="{ink}" d="{d}"/><path fill="{acc}" d="M{k} {top}h{w}v{bot-top}h-{w}z"/></svg>'
def merke(ink,bl,gr,acc,h): 
    return f'<svg viewBox="0 0 96 96" width="{h}" height="{h}" aria-hidden="true"><path fill="{bl}" d="M4 18h52v28H4z"/><path fill="{gr}" d="M40 50h52v28H40z"/></svg>'
def a(ink,bl,gr,acc,h):
    d,x,pos=ord_('Gruppeplan',700); x0=pos[0][2]
    return f'<svg style="display: block; align-self: flex-start" viewBox="0 -760 {round(1130+x)} 980" height="{h}" role="img" aria-label="Gruppeplan"><path fill="{bl}" d="M0-720h560v330H0z"/><path fill="{gr}" d="M340-330h560V0H340z"/><path fill="{ink}" transform="translate({round(1100-x0)} 0)" d="{d}"/></svg>'
def c(ink,bl,gr,blt,h):
    d,x,p=ord_('Gruppe',700); e,y,q=ord_('plan',700); m=230; W1=round(x+2*m); W2=round(y+2*m)
    return f'<svg style="display: block; align-self: flex-start" viewBox="0 0 {W1+W2+40} 1300" height="{h}" role="img" aria-label="Gruppeplan"><path fill="{bl}" d="M0 0h{W1}v1300H0z"/><path fill="{gr}" d="M{W1+40} 0h{W2}v1300h-{W2}z"/><path fill="{blt}" transform="translate({m} 905)" d="{d}"/><path fill="{blt}" transform="translate({W1+40+m} 905)" d="{e}"/></svg>'
L=dict(ink=INK,bl='#3d63b3',gr='#2a7f55',acc=ACC,bg='#f7f7f5'); D=dict(ink='#e8eaee',bl='#5f86da',gr='#3a9a6b',acc='#a9bdf0',bg='#171a20')
def side(t,w,h,kropp,bg='#fff'):
    return f'''<!doctype html>
<html lang="nb">
<head>
<meta charset="utf-8">
<title>{t}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;700&display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
<div style="width: {w}px; height: {h}px; box-sizing: border-box; background: {bg}; font-family: 'Libre Franklin', sans-serif; display: flex; flex-direction: column">
{kropp}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
def halv(T,stor,liten,merk):
    return f'<div style="flex: 1; background: {T["bg"]}; color: {T["ink"]}; display: flex; flex-direction: column; justify-content: center; gap: 44px; padding: 0 64px">{stor}<div style="display: flex; align-items: center; gap: 40px">{liten}{merk}</div></div>'
if __name__=='__main__':
    P='project/'
    def forslag(fn,t,f): open(P+fn,'w').write(side(t,720,640,''.join(halv(T,f(T,1),f(T,0),merke(T['ink'],T['bl'],T['gr'],T['acc'],40)) for T in(L,D))))
    forslag('Strek.dc.html','B: l-en er streken for i dag',lambda T,s:b(T['ink'],T['acc'],124 if s else 42))
    forslag('Main.dc.html','A: to blokker og navnet',lambda T,s:a(T['ink'],T['bl'],T['gr'],T['acc'],92 if s else 31))
    forslag('Rader.dc.html','C: navnet inne i blokkene',lambda T,s:c(T['ink'],'#3d63b3','#2a7f55','#ffffff',118 if s else 40))
    def bruk(T): return f'<div style="flex: 1; background: {T["bg"]}; color: {T["ink"]}; padding: 36px 40px; display: flex; flex-direction: column; gap: 12px">{a(T["ink"],T["bl"],T["gr"],T["acc"],42)}<p style="margin: 0; font-size: 17px; opacity: .85">Planlegg gruppeoppgaver sammen.</p></div>'
    open(P+'Bruk.dc.html','w').write(side('Forslag A på forsiden',1520,400,f'<div style="flex: 1; display: flex">{bruk(L)}{bruk(D)}</div><div style="background: #ffffff; padding: 32px 40px; display: flex; align-items: center; gap: 32px">'+''.join(f'<div style="width: {n}px; height: {n}px; background: {T["bg"]}; display: grid; place-items: center">{merke(T["ink"],T["bl"],T["gr"],T["acc"],round(n*.66))}</div>' for T in(L,D) for n in(128,64,32))+'</div>'))
    now=datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
    bo={'Main.dc.html':(0,0,720,640,'A: to blokker og navnet'),'Strek.dc.html':(800,0,720,640,'B: l-en er streken for i dag'),'Rader.dc.html':(1600,0,720,640,'C: navnet inne i blokkene'),'Bruk.dc.html':(0,760,1520,400,'Forslag A på forsiden, og app-ikonet')}
    json.dump({'v':3,'createdOnFiles':{'v':1,'at':now},'title':'Gruppeplan logo','launch':{'view':'canvas'},'pages':[],'boards':{k:dict(x=x,y=y,w=w,h=h,title=t) for k,(x,y,w,h,t) in bo.items()},'order':list(bo),'notes':{},'designSystems':[]},open(P+'canvas.json','w'),ensure_ascii=False,indent=1)
