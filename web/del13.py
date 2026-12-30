# --- ledige personer vises i [firkantparenteser]; brukernavn kan ikke ha dem
R("const KRONE =","const vn = (w) => (w.tatt ? w.name : '[' + w.name.replace(/[[\\]]/g, '') + ']');\nconst KRONE =")
R('value="${esc(w.name)}"','value="${esc(w.NAVN)}"')
n=s.count('esc(w.name)'); assert n>=6,n; s=s.replace('esc(w.name)','esc(vn(w))').replace('w.NAVN','w.name')
R("Object.fromEntries(people.map((w) => [w.id, w.name]))","Object.fromEntries(people.map((w) => [w.id, vn(w)]))")
R("const n = [...w.name];","const n = [...vn(w)];")
R('aria-pressed="${x.id === gjValg}">${esc(x.name)}<','aria-pressed="${x.id === gjValg}">${esc(vn(x))}<')
R("const FEIL = {","const FEIL = { ugyldig_navn: 'Navnet kan ikke ha firkantparenteser.',")
