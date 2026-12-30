# --- v18: Delete sletter valgt blokk, men ikke når noe venter på den
R("const lastPos = (w) =>","""// Det andre venter på, kan ikke slettes. Egne avhengigheter må fjernes først
const slettOppg = (id) => {
  const t = M.T[id]; if (!t || lesL || !me) return; const l = M.deps.filter((q) => q[0] === id).map((q) => M.T[q[1]]), andre = l.filter((x) => x.who !== me), nv = (q) => q.map((x) => `«${x.title}»${x.who === me ? '' : ' (' + M.name[x.who] + ')'}`).join(', ');
  if (!owner && !solo && t.av !== me) { note(t.who === me ? 'Bare gruppelederen kan slette oppgaver du har fått.' : 'Du kan bare slette oppgaver du har laget selv.'); scrollTo({ top: 0 }); return; }
  if (l.length) { note(andre.length ? `«${t.title}» kan ikke slettes, fordi andre venter på den: ${nv(andre)}.` : `«${t.title}» kan ikke slettes ennå. Åpne oppgaven som venter på den, og fjern avhengigheten først: ${nv(l)}.`); scrollTo({ top: 0 }); return; }
  note(''); sel = null; commit([setTask(id, null)]);
};
addEventListener('keydown', (e) => { if ((e.key !== 'Delete' && e.key !== 'Backspace') || e.defaultPrevented || e.repeat || e.ctrlKey || e.metaKey || e.altKey || !sel || merk || nyB || drag?.on || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || e.target.closest?.('#ark') || !$('meny').hidden) return; if (side === 'plan' ? fane !== 'opp' || fdag || (ark && ark !== 'opp') : !(pan() && ark === 'opp')) return; e.preventDefault(); clearTimeout(arkT); slettOppg(sel); });
const lastPos = (w) =>""")
R("else if (a === 'del') { const id = sel; sel = null; commit([setTask(id, null)]); } };","else if (a === 'del') slettOppg(sel); };")
# avhengighetene kan fjernes i panelet på PC også, siden startsiden ikke har piler å dra i
R("""${uk() ? `<div class="fe fk"><label for="e-krav">Venter på</label>""","""${Object.keys(m.T).length > 1 ? `<div class="fe fk"><label for="e-krav">Venter på</label>""")
# startsiden: prosjektet blir liggende når panelet lukkes, så sletting lagres og kan angres
R("  if (hjP && D.plan && ((ark === 'opp' && !D['tasks/' + sel]) || (ark === 'mote' && !D['meetings/' + msel]) || !ark)) { if (ark || !venterMote) lukkPan(); }\n","  if (hjP && D.plan && ark === 'opp' && !D['tasks/' + sel]) ark = null;\n")
s=s.replace("let hjP = false, venterMote = false;","let hjP = false;").replace("venterMote = !!mote; try","try").replace("venterMote = false; if (mote","if (mote")
R("'Dobbelttrykk på det du holder på med når hele","...(uk() ? [] : ['Trykk på en blokk og så Delete for å slette den. Det går ikke hvis noe venter på den.']), 'Dobbelttrykk på det du holder på med når hele")
