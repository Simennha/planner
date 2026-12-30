# --- v23: møtesirkler i nedre venstre hjørne, lagt i lag, prosjektnavn som lenker på startsiden, Ctrl + Z på startsiden
# Tomt svar fra databasen (204) er ikke brudd på nettet
R("j = await r.json(); } catch { throw { kode: 'nett' }; }\n  if (!r.ok || j?.feil)","j = await r.text(); j = j ? JSON.parse(j) : null; } catch { throw { kode: 'nett' }; }\n  if (!r.ok || j?.feil)")
R("ls.set('ko', JSON.stringify([...lagret.ko().filter((y) => y.i !== x.i), x]))","{ const l = lagret.ko(), i = l.findIndex((y) => y.i === x.i); if (i < 0) l.push(x); else l[i] = x; ls.set('ko', JSON.stringify(l)); }".replace('{ const l','(() => { const l',1)[:-1]+"})()")
R("const j = await rpc0(fn, a); if (k) {","const j = await rpc0(fn, a); if (uteAv && !lagret.ko().length) { uteAv = false; if ($('note').textContent === UTE) note(''); } if (k) {")
# Sirklene
R("return `<button type=\"button\" class=\"dm\" ${x.kode","const l = Math.min(3, m.mt.filter((y) => y.i === x.i).length); return `<button type=\"button\" class=\"dm${l > 1 ? ' l' + l : ''}\" ${x.kode")
R("`left:${g.pad + (q.i + 0.5) * g.D - 13}px;top:${y + g.top + g.H - 27}px`","`left:${g.pad + q.i * g.D - 5}px;top:${y + g.top + g.H - 8}px`")
R("`left:calc(${(q.i - a0 + 0.5) * P}% - 13px)`","`left:${(q.i - a0) * P}%`")
R("#alt-c .dm,#alt-u .dm{z-index:3;width:26px;height:26px;margin:0;font-size:13px;line-height:22px}#alt-u .ul .dm{position:absolute;top:18px}",""".dm.l2{box-shadow:5px 0 0 -2px var(--flate),5px 0 0 0 var(--acc)}.dm.l3{box-shadow:5px 0 0 -2px var(--flate),5px 0 0 0 var(--acc),10px 0 0 -2px var(--flate),10px 0 0 0 var(--acc)}
#alt-c .dm,#alt-u .dm{z-index:3;width:22px;height:22px;margin:0;font-size:11px;line-height:18px}#alt-u .ul .dm{position:absolute;top:31px}#alt-c .dm::after,#alt-u .dm::after{content:'';position:absolute;inset:-7px}
.pn{display:inline;padding:0;border:0;background:none;color:inherit;font:inherit;text-align:left;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px;cursor:pointer;pointer-events:auto}.pn:hover{text-decoration-thickness:2px}.rst{margin:0 0 6px}""")
# Prosjektnavnet åpner prosjektet. Det som ikke ligger på tidslinjen, står i en linje under
R("x.oppgaver && x.done < x.tasks).map(","x.oppgaver && (x.done < x.tasks || !x.tasks)).map(")
R("t: '', navn: esc(a.x.title) }","t: '', navn: `<button type=\"button\" class=\"pn\" data-pk=\"${esc(a.x.code)}\">${esc(a.x.title)}</button>` }")
R("+ (m.end ? ', frist ' + fmt(m, m.end - 1) : ''), y + 10","+ (m.end ? ', frist ' + fmt(m, m.end - 1) : '') + (r.a.x.nytt ? ', ' + r.a.x.nytt + (r.a.x.nytt === 1 ? ' ny endring' : ' nye endringer') : ''), y + 10")
R("= (e) => { if (altDrog) return; const q = e.target.closest('[data-hm]');","= (e) => { if (altDrog) return; const pk = e.target.closest('[data-pk]')?.dataset.pk; if (pk) { open(pk); return; } const q = e.target.closest('[data-hm]');")
R("uten.map((a) => 'Åpne ' + a.x.title + ' og velg hvem du er, så kommer oppgavene dine med her.').join(' ') ","''")
R("<h2>Prosjektene dine</h2>","")
i=s.index("const am = Object.fromEntries(alle()"); j=s.index(" html('sl-l', slettede.length",i)
s=s[:i]+"""{ const pl = (t, l) => (l.length ? `<p class="rst">${t} ${l.map((x) => `<button type="button" class="pn" data-k="${esc(x.code)}">${esc(x.title)}</button>`).join(', ')}</p>` : ''), med = (x) => x.me && x.personer?.[x.me]; html('pl', home.length ? pl('Velg hvem du er i', home.filter((x) => !med(x))) + ($('alt').hidden ? pl('Prosjekter:', home.filter((x) => med(x) && !(x.tasks && x.done >= x.tasks))) : '') + pl('Ferdige prosjekter:', home.filter((x) => med(x) && x.tasks && x.done >= x.tasks)) : '<p>Du er ikke med i noen prosjekter ennå.</p><div class="row"><a class="b" href="#eksempel">Se et eksempel</a></div>'); }"""+s[j:]
# Ctrl + Z på startsiden husker de siste endringene, også etter at meldingen er borte
R("const angre = (t, f) => { toast(t); angreF = f; };","const hjH = []; const angre = (t, f) => { toast(t); angreF = f; if (side === 'hjem') { hjH.push(f); hjH.splice(0, hjH.length - 30); } };")
R("if (angreF) { const f = angreF; toast(''); f(); return; }","if (angreF) { const f = angreF, i = hjH.indexOf(f); if (i >= 0) hjH.splice(i, 1); toast(''); f(); return; }")
R("const utlogget = async () => { note('');","const utlogget = async () => { note(''); hjH.length = 0;")
R("addEventListener('keydown', (e) => { if (!pan() || e.defaultPrevented) return;","addEventListener('keydown', (e) => { if (side !== 'hjem' || under || pan() || e.defaultPrevented || !hjH.length || !(e.ctrlKey || e.metaKey) || e.shiftKey || e.key.toLowerCase() !== 'z' || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) && e.target.type !== 'checkbox') return; e.preventDefault(); const f = hjH.pop(); toast('Angret.'); f(); });\naddEventListener('keydown', (e) => { if (!pan() || e.defaultPrevented) return;")
