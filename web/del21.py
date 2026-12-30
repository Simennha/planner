# --- avhengigheter styres bare med piler: dra på nytt for å fjerne
a=s.index('<p style="margin:12px 0 4px">Avhengig av</p>${opt.length'); b=s.index("${used.length ? `<p style=\"margin-top:10px\">Trengs til",a)
s=s[:a]+"""<p style="margin-top:12px">${need.length ? 'Avhengig av ' + names(need) + '.' : 'Ikke avhengig av noe.'}</p>
"""+s[b:]
R("    const no = after(sel, m), opt = Object.values(m.T).filter((x) => !no.has(x.id)).sort((a, b) => m.L[a.id].s - m.L[b.id].s);\n","")
a=s.index(" if (x.dataset.d) { const d = new Set((M.T[sel].deps"); b=s.index("}\n",a)+1; s=s[:a]+s[b:]
R("if (e.type !== 'pointerup' || !til || (t.deps || []).includes(til)) {","if (e.type !== 'pointerup' || !til) {")
R("commit([setTask(id, { deps: [...(t.deps || []).filter((k) => M.T[k]), til] })]);","const har = (t.deps || []).filter((k) => M.T[k]); commit([setTask(id, { deps: har.includes(til) ? har.filter((k) => k !== til) : [...har, til] })]);")
R("til oppgaven den er avhengig av. På mobil","til oppgaven den er avhengig av, og på nytt for å fjerne pilen. På mobil")
# --- helger er med som standard
R('<input type="checkbox" id="helg">','<input type="checkbox" id="helg" checked>')
R("$('helg').checked = false;","$('helg').checked = true;")
# --- planen som kopieres, forklarer seg selv
R("  await copy(['#prosjekt;' + q(m.p.title),","""  const n0 = Object.values(m.T), ferdige = n0.filter((t) => t.done).length, iso0 = isoS(new Date());
  const intro = ['Dette er arbeidsplanen for ' + (solo ? 'et prosjekt jeg gjør alene' : 'en gruppeoppgave') + ', hentet fra planleggeren Gruppeplan. Jeg vil endre den. Endringene står nederst.', '', 'Dagens dato er ' + iso0 + '. ' + ferdige + ' av ' + n0.length + ' oppgaver er ferdige.', '', 'Slik leses planen:', '- Linjene med # er navn, startdato og frist for prosjektet' + (m.helg ? ', og at det jobbes i helgene.' : '. Det jobbes ikke i helgene.'), '- Hver rad er én oppgave. avhengig_av er id-ene til oppgavene som må være ferdige først, skilt med |.', '- Radene til en person gjøres i den rekkefølgen de står. Den neste starter rett etter den forrige, uten pauser.', '- dager er ' + (m.helg ? 'kalenderdager' : 'arbeidsdager') + '. ferdig er ja når oppgaven er gjort. frist er oppgavens egen innleveringsfrist, hvis den har en.', '', 'Slik skal du svare:', '- Svar med hele den nye planen som én CSV-fil i UTF-8, med samme kolonner, semikolon og #-linjer som under. Jeg laster filen opp igjen.', '- Behold det jeg ikke ber deg endre, og la ferdige oppgaver være som de er.', '- En oppgave skal ikke starte før det den er avhengig av, er ferdig, og alt skal være ferdig før fristen. Si fra utenfor filen hvis det ikke går.', '- Mangler du noe for å gjøre endringene, spør før du lager filen.', '', 'Planen:', ''].join('\\n');
  await copy(intro + '\\n' + ['#prosjekt;' + q(m.p.title),""")
R("t.due || ''].join(';'); }))].filter((x) => x !== null).join('\\n'), $('s-cs'))","t.due || ''].join(';'); }))].filter((x) => x !== null).join('\\n') + '\\n\\nEndringene jeg vil ha:\\n', $('s-cs'))")
R("Lim planen inn i en chat med Claude, og be om endringene du vil ha.","Lim planen inn i en chat med Claude, og skriv endringene du vil ha nederst.")
