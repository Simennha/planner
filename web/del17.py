# --- forsiden: bare egne oppgaver, uten overskrift og valg
a=s.index('<h2>Tidslinjen din</h2>'); b=s.index('<p id="alt-t"',a); s=s[:a]+s[b:]
R('<section id="alt" hidden>','<section id="alt" aria-label="Tidslinjen din" hidden>')
a=s.index("$('alt-v').onclick"); b=s.index("$('alt-c').onclick",a); s=s[:a]+s[b:]
R(" $('alt-v').hidden = A.every((a) => a.x.solo);","")
R("let hele = false, rullet = false;","let rullet = false;")
a=s.index("const rader = hele ? "); b=s.index(": mine.map(",a); s=s[:a]+"const rader = "+s[b+2:]
R("(!hele && m.end ?","(m.end ?")
a=s.index("(hele ? '' : uten.map("); b=s.index(".join(' '))",a); s=s[:a]+s[a+len("(hele ? '' : "):b]+".join(' ')"+s[b+len(".join(' '))"):]
a=s.index("    if (r.t) { s += `<div class=\"who pro\""); b=s.index("\n",a); s=s[:a]+s[b+1:]
