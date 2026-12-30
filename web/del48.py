# --- v22: alle egne blokker kan dobbelttrykkes ferdige og blir liggende der de er. Møteringen på startsiden ligger i prosjektets rad
R("order[w.id] = Object.values(T).filter((t) => t.who === w.id).sort((a, b) => !!b.done - !!a.done || a.pos - b.pos","order[w.id] = Object.values(T).filter((t) => t.who === w.id).sort((a, b) => a.pos - b.pos")
R("forste = false; }\n    ut[id]","forste = false; } else if (!forste) { q = et(w, id, x); ne = q.e; }\n    ut[id]")
R("const tilst = (m, id) =>","// De ferdige forrest i raden ligger fast. En oppgave som er gjort ferdig før tiden, står i køen med de andre\nconst ferdN = (m, w) => { const l = m.base[w] || [], i = l.findIndex((k) => !m.T[k].done); return i < 0 ? l.length : i; };\nconst tilst = (m, id) =>")
R("l.forEach((id, n) => { if (M.T[id].done || G.pad","l.forEach((id, n) => { if (n < ferdN(M, til) || G.pad")
R("o.forEach((k, n) => { if (M.T[k].done || (Q[k].s","o.forEach((k, n) => { if (n < ferdN(M, til) || (Q[k].s")
R("l.forEach((k, n) => { if (m.T[k].done || (m.L[k].s","l.forEach((k, n) => { if (n < ferdN(m, w) || (m.L[k].s")
R("nd = list.filter((x) => m.T[x].done).length;","nd = ferdN(m, t.who);")
# Rett opp: bare de forreste ferdige holdes utenfor, og ny rekkefølge legges etter dem
R("Object.keys(T).map((k) => [k, fristEtter(m, T[k])])","Object.keys(T).map((k) => [k, T[k].done ? Infinity : fristEtter(m, T[k])])")
R("ferd[w.id] = l.filter((k) => T[k].done);","ferd[w.id] = l.slice(0, ferdN(m, w.id));")
R("start[w.id] = l.filter((k) => !T[k].done);","start[w.id] = l.slice(ferd[w.id].length);")
R("o[w].map((k, i) => [k, i + 1])","o[w].map((k, i) => [k, Math.max(0, ...ferd[w].map((q) => T[q].pos)) + i + 1])")
R("const q = l.length && m.L[l[l.length - 1]]; return l.length ? (m.T[l[l.length - 1]].done","const s = l.findLast((k) => !m.T[k].done) || l[l.length - 1], q = l.length && m.L[s]; return l.length ? (m.T[s].done")
R("min = t.who === me && (t.done || M.first[me] === id), dobbel","min = t.who === me, dobbel")
R("min = M.first[t.who] === id && (t.who === me || leder(M) || t.med?.includes(me))","min = t.who === me || leder(M) || t.med?.includes(me)")
R("${m.first[me] === sel ? B('done', 'Marker som ferdig', 0, 1) : ''}","${B('done', 'Marker som ferdig', 0, m.first[me] === sel)}")
R("'Dobbelttrykk på det du holder på med når hele oppgaven er ferdig. Dobbelttrykk igjen for å angre.'","'Dobbelttrykk på en av dine oppgaver når den er ferdig. Dobbelttrykk igjen for å angre.'")
# Startsiden: samme dobbelttrykk
R("if (b) hjApne(b.dataset.k, b.dataset.t); };","if (!b) return; const { k, t } = b.dataset, id = k + '/' + t, n = performance.now(), dobbel = trykk.id === id && n - trykk.n < 450; clearTimeout(arkT); trykk = dobbel ? {} : { id, n }; if (dobbel) kryssHj(k, t, null, !home.find((x) => x.code === k)?.oppgaver?.[t]?.done); else arkT = setTimeout(() => hjApne(k, t), 330); };")
# Møtene
R("felles.mt = mine.flatMap((a) => (a.x.moter || []).map((q) => ({ ...q, t: q.title + ' (' + a.x.title + ')', kode: a.x.code, i: nr(u.iso(q.at.slice(0, 10))) }))).filter((q) => q.i >= 0).sort((p, q) => (p.at < q.at ? -1 : 1));","""for (const a of mine) a.mt = (a.x.moter || []).map((q) => ({ ...q, t: q.title + ' (' + a.x.title + ')', kode: a.x.code, i: nr(u.iso(q.at.slice(0, 10))) })).filter((q) => q.i >= 0).sort((p, q) => (p.at < q.at ? -1 : 1)); felles.mt = mine.flatMap((a) => a.mt); const ring = (a, st) => a.mt.filter((q, i, l) => q.i < slutt && l.findIndex((z) => z.i === q.i) === i).map((q) => mtKnapp({ mt: a.mt }, q, date(felles, q.i).getDate(), st(q))).join('');""")
R("    y += g.pitch; }\n  y += 52;","    s += ring(r.a, (q) => `left:${g.pad + (q.i + 0.5) * g.D - 13}px;top:${y + g.top + g.H - 27}px`); y += g.pitch; }\n  y += 52;")
R("""<div id="alt-m">${felles.mt.filter((q, i, l) => q.i < slutt && l.findIndex((z) => z.i === q.i) === i).map((q) => mtKnapp(felles, q, date(felles, q.i).getDate(), `left:${g.pad + q.i * g.D + 2}px`)).join('')}</div>""","")
R("rader.map((r) => ({ id: r.a.x.code, navn: r.navn, b:","rader.map((r) => ({ id: r.a.x.code, navn: r.navn, mt: r.a.mt, b:")
R("const y = solo && nk !== 'hjem' ? null :","const y = solo || nk === 'hjem' ? null :")
R("rader.filter((r) => r.b.some((b) => b.s < a0 + n && b.e > a0))","rader.filter((r) => r.b.some((b) => b.s < a0 + n && b.e > a0) || r.mt?.some((q) => q.i >= a0 && q.i < a0 + n))")
R(""" : '') : '')}</button>`; }).join('') + '</div>';""",""" : '') : '')}</button>`; }).join('') + (r.mt || []).filter((q, i, l) => q.i >= a0 && q.i < a0 + n && l.findIndex((z) => z.i === q.i) === i).map((q) => mtKnapp({ mt: r.mt }, q, date(m, q.i).getDate(), `left:calc(${(q.i - a0 + 0.5) * P}% - 13px)`)).join('') + '</div>';""")
i=s.rindex('</style>'); s=s[:i]+'\n#alt-c .dm,#alt-u .dm{z-index:3;width:26px;height:26px;margin:0;font-size:13px;line-height:22px}#alt-u .ul .dm{position:absolute;top:18px}\n'+s[i:]
