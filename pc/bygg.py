# Henter regnestykket fra nettsiden, så PC-appen alltid viser den samme planen
import re
A=open('../web/app.js').read().split('\n'); I=A
def l(p,S=A): return next(x for x in S if x.startswith(p))
def mellom(a,b,S=A): i=next(n for n,x in enumerate(S) if x.startswith(a)); j=next(n for n,x in enumerate(S) if n>i and x==b); return '\n'.join(S[i:j+1])
u='const u = {\n'+'\n'.join(l(p).rstrip()+',' for p in('iso(t) {','index(start, d) {','week(d) {'))+'\n};'
d=[l('const kort =') if any(x.startswith('const kort =') for x in A) else "const fristD = (t) => (t.due ? u.iso(t.due) : null), kort = (x) => x.getDate() + '. ' + MON[x.getMonth()];"]
ut=["// Hentet fra Gruppeplan på nettet med bygg.py. Endres der, ikke her",l('const KIND ='),l('const UD ='),l('const MON ='),u,l('const esc ='),l('const rid ='),l('const dg ='),l('const isoS ='),l('const col ='),l('const dagnr ='),*d,l('const fristEtter ='),l('const sent ='),l('const gjort ='),l('const date ='),l('const fmt ='),l('const vn ='),
 "let D = {}, over = null, utenFra = null; const MC = () => 'people', TC = () => 'tasks';",mellom('const regn = ','};'),mellom('const model = ','};'),l('const tilst ='),l('const lenkN ='),l('const lenk ='),l('const pluss =',[re.sub(r'^const DAGT = 4, ','const ',x) for x in I]) if 0 else "const iDag = () => isoS(new Date()), pluss = (d, n) => { const x = u.iso(d); return isoS(new Date(x.getFullYear(), x.getMonth(), x.getDate() + n)); };",
 'const two = (n) => String(n).padStart(2, "0");',l('const MOTE =',I),l('const DAGN =',I),mellom('const hurtig =','};',I)]
open('modell.js','w').write('\n'.join(ut)+'\n')
