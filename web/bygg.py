import re,json
s=open('/home/claude/gp/app/index.html').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:90],s.count(a)); s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(a[:80],s.count(a)); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# --- hode og HTML
s=re.sub(r'<meta name="claude:search".*?>\n','<meta name="description" content="Planlegg gruppeoppgaver sammen. Hver person har en tidslinje med oppgaver som klosser.">\n<meta name="robots" content="noindex">\n<meta name="theme-color" content="#f9d5dc">\n<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 32 32\'%3E%3Crect x=\'2\' y=\'4\' width=\'18\' height=\'10\' rx=\'3\' fill=\'%232f63e0\'/%3E%3Crect x=\'10\' y=\'18\' width=\'20\' height=\'10\' rx=\'3\' fill=\'%23d9302b\'/%3E%3C/svg%3E">\n',s)
cut('<header class="band">','<main id="plan"','''<header class="band"><div><button type="button" class="back" id="hjem" hidden>Alle prosjekter</button><h1 id="title">Gruppeplan</h1><p id="sum" aria-live="polite">Henter …</p></div><div><div id="kode" hidden></div><div id="who"></div></div></header>
<div id="note" class="band" role="status" hidden></div>
<style>
.back{display:inline-flex;align-items:center;min-height:44px;margin:-10px 0 0;padding:0;border:0;background:none;color:inherit;font-weight:600;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
#kode{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;margin-bottom:10px}#kode b,.id{font-size:24px;font-weight:700;letter-spacing:.12em}
#inn form{max-width:460px}.pl{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));gap:14px;margin-top:14px}
.pl button{min-height:104px;padding:14px 16px 20px;border:0;border-radius:var(--r);background:var(--blue);color:var(--blue-t);box-shadow:var(--bs);text-align:left;cursor:pointer}.pl b{display:block;font-size:20px;line-height:1.2;overflow-wrap:anywhere}.pl span{display:block;margin-top:4px;font-size:15px}.pl .fin{background:var(--done);color:var(--done-t)}
#k-inn{max-width:210px;font-size:26px;font-weight:700;letter-spacing:.2em;text-transform:uppercase}
</style>
<section id="inn" class="band" hidden><form id="reg"><h2>Lag en bruker</h2><p>Du trenger bare et navn. Det vises for dem du deler prosjekt med.</p><label for="r-n">Navn</label><input id="r-n" maxlength="30" autocomplete="given-name" autocapitalize="words"><div class="row"><button class="b p" id="r-ok">Fortsett</button><span class="err" id="r-e" role="alert"></span></div><p class="small" style="margin-top:14px">Brukeren har ikke passord og ligger i denne nettleseren. På en ny telefon eller PC lager du bruker med samme navn og skriver inn prosjekt-id-en på nytt.</p></form></section>
<section id="mine" class="band" hidden><h2>Prosjektene dine</h2><div id="pl"></div>
<form id="bli" style="margin-top:26px"><h2>Bli med i et prosjekt</h2><p>Skriv inn prosjekt-id-en på fem bokstaver. Du får den av noen i gruppa.</p><label for="k-inn">Prosjekt-id</label><input id="k-inn" maxlength="5" autocomplete="off" autocapitalize="characters" spellcheck="false"><div class="row"><button class="b p" id="k-ok">Bli med</button><span class="err" id="k-e" role="alert"></span></div></form></section>
''')
R('<p>Filen blir et nytt prosjekt. Planen dere har fra før, beholdes.</p>','<p>Filen blir et nytt prosjekt med egen prosjekt-id.</p>')
R('<section id="new" class="band" hidden>\n','<section id="new" class="band" hidden>\n<h2 style="font-size:clamp(24px,3vw,34px);margin-bottom:18px">Nytt prosjekt</h2>\n')
R('<label for="s-p">Vis prosjekt</label><select id="s-p"></select>','')
R('importer filen du får tilbake.</p>','importer filen du får tilbake som et nytt prosjekt.</p>')
# --- kunden til databasen
cut('// Lagring: ett dokument','// Modell\n','''// Lagring: databasen er sannheten, D er kopien siden viser
const URL_ = 'https://uvzfpmkpmbllqqbctvzh.supabase.co', KEY = 'sb_publishable_Km0tAFdIlRIyI-mO8ntrCg_RBc4jrGk';
let D = {}, pid = null, hist = [], me = null, sel = null, user = null, side = 'venter', owner = false, rev = 0, pending = 0, stale = false, chain = Promise.resolve(), home = [], choosing = false, meBusy = false;
const col = (c) => Object.keys(D).filter((k) => k.startsWith(c + '/')).map((k) => ({ id: k.slice(c.length + 1), ...D[k] }));
const P = () => (side === 'plan' ? D.plan : null), TC = () => 'tasks', MC = () => 'people';
const note = (t) => { $('note').hidden = !t; $('note').textContent = t || ''; };
const FEIL = { ingen_bruker: 'Brukeren din finnes ikke lenger. Lag en ny.', ingen_tilgang: 'Du har ikke tilgang til dette prosjektet lenger.', for_mange: 'For mange forsøk. Vent en time og prøv igjen.', finnes_ikke: 'Fant ikke noe prosjekt med den id-en.', for_stort: 'Prosjektet er for stort. Grensen er 500 oppgaver og 30 personer.', har_oppgaver: 'Personen har fått oppgaver og kan ikke fjernes.', person_finnes_ikke: 'Personen er fjernet av noen andre.', bare_eier: 'Bare den som laget prosjektet, kan slette det.', mangler_navn: 'Navnet kan ikke være tomt.', nett: 'Får ikke kontakt med lagringen. Sjekk nettet og prøv igjen.' };
const msg = (e) => FEIL[e.kode] || 'Noe gikk galt. Prøv igjen.';
const rpc = async (fn, a) => {
  let r, j; try { r = await fetch(URL_ + '/rest/v1/rpc/gp_' + fn, { method: 'POST', headers: { apikey: KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(user ? { token: user.token, ...a } : a) }); j = await r.json(); } catch { throw { kode: 'nett' }; }
  if (!r.ok || j?.feil) { const kode = j?.feil || j?.message; if (kode === 'ingen_bruker') { user = null; ls.set('bruker', ''); show('inn'); } throw { kode }; } return j;
};
const load = async () => {
  const id = pid; if (pending) { stale = true; return; }
  const j = await rpc('hent', { kode: id }); if (pid !== id || side !== 'plan') return; if (pending || (drag && drag.on)) { stale = true; return; }
  D = { plan: j.plan }; for (const c of ['people', 'tasks']) for (const k in j[c]) D[c + '/' + k] = j[c][k];
  rev = j.rev; owner = j.owner; if (!meBusy) me = j.me; stale = false; live(j.channel); render();
};
const refresh = () => load().catch((e) => { if (e.kode === 'ingen_tilgang') { goHome(); note('Prosjektet er slettet, eller du har ikke tilgang lenger.'); } else if (e.kode !== 'ingen_bruker') note(msg(e)); });
const save = (ops) => {
  const id = pid; pending++;
  chain = chain.then(() => rpc('lagre', { kode: id, endringer: ops.map(([p, d]) => (p === 'plan' ? { c: 'plan', data: d } : { c: p.split('/')[0], id: p.slice(p.indexOf('/') + 1), data: d })) })).then((j) => { rev = j.rev; note(''); return true; }, (e) => { hist = []; stale = true; note('Endringen ble ikke lagret. ' + msg(e)); return false; }).then((ok) => { pending--; if (!pending && stale && pid === id) refresh(); return ok; });
  return chain;
};
const apply = (ops) => { for (const [p, d] of ops) if (d) D[p] = d; else delete D[p]; };
const commit = (ops) => { hist.push(ops.map(([p]) => [p, D[p] || null])); apply(ops); render(); return save(ops); };
const undo = () => { const h = hist.pop(); if (h) { apply(h); render(); save(h); } };
const task = (id) => D['tasks/' + id];
const setTask = (id, ch) => ['tasks/' + id, ch ? { ...task(id), ...ch } : null];

// Direkte oppdatering: databasen sier bare fra at noe er endret, og siden henter planen på nytt
let ws = null, wsCh = '', beat = 0, again = 0;
const unlive = () => { clearInterval(beat); clearTimeout(again); wsCh = ''; if (ws) { ws.onclose = null; ws.close(); ws = null; } };
const live = (ch) => {
  if (wsCh === ch && ws) return; unlive(); wsCh = ch; const w = ws = new WebSocket(URL_.replace('https', 'wss') + '/realtime/v1/websocket?apikey=' + KEY + '&vsn=1.0.0'); const topic = 'realtime:gp-' + ch;
  w.onopen = () => { w.send(JSON.stringify({ topic, event: 'phx_join', payload: { config: { broadcast: { self: false, ack: false }, presence: { key: '' }, postgres_changes: [], private: false } }, ref: '1', join_ref: '1' })); beat = setInterval(() => w.send(JSON.stringify({ topic: 'phoenix', event: 'heartbeat', payload: {}, ref: 'h' })), 25000); };
  w.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.event === 'broadcast' && m.payload?.event === 'endret' && !(m.payload.payload?.rev <= rev)) refresh(); };
  w.onclose = () => { clearInterval(beat); if (ws === w) { ws = null; again = setTimeout(() => { if (wsCh === ch) { wsCh = ''; refresh(); } }, 4000); } };
};
setInterval(() => { if (side === 'plan' && !document.hidden && (!ws || ws.readyState !== 1)) refresh(); }, 20000);

''')
R("const p = P(), start = u.iso(p.start)","const p = D.plan, start = u.iso(p.start)")
# --- slett ryddes ikke hos andre: ukjente avhengigheter ignoreres
R("commit([[TC() + '/' + id, null], ...M.deps.filter((q) => q[0] === id).map((q) => setTask(q[1], { deps: M.T[q[1]].deps.filter((x) => x !== id) }))]);","commit([setTask(id, null)]);")
s=s.replace("Velg navnet ditt øverst","Velg hvem du er øverst")
# --- render
cut("const render = () => {","  M = model(); const m = M;","""const render = () => {
  const p = side === 'plan' && !!D.plan;
  $('plan').hidden = $('set').hidden = $('hjem').hidden = $('kode').hidden = $('who').hidden = !p; $('inn').hidden = side !== 'inn'; $('mine').hidden = $('new').hidden = side !== 'hjem';
  if (side === 'plan') $('hjem').hidden = false;
  if (!p) { document.title = 'Gruppeplan'; $('title').textContent = side === 'hjem' ? 'Hei, ' + user.name : 'Gruppeplan'; $('sum').textContent = side === 'hjem' ? 'Åpne et prosjekt, bli med i et, eller lag et nytt.' : side === 'inn' ? 'Planlegg gruppeoppgaver sammen, uten å laste ned noe.' : 'Henter …';
    if (side === 'hjem') { html('pl', home.length ? '<div class="pl">' + home.map((x) => `<button type="button" data-k="${esc(x.code)}"${x.tasks && x.done === x.tasks ? ' class="fin"' : ''}><b>${esc(x.title)}</b><span>${x.done} av ${x.tasks} oppgaver ferdig, ${x.people} ${x.people === 1 ? 'person' : 'personer'}</span><span>Id ${esc(x.code)}</span></button>`).join('') + '</div>' : '<p>Du er ikke med i noen prosjekter ennå.</p>'); } return; }
""")
R("if (me && !m.name[me]) me = null;","if (me && !m.name[me]) me = null; document.title = m.p.title + ' | Gruppeplan'; html('kode', `<span>Prosjekt-id</span><b>${esc(pid)}</b><button type=\"button\" class=\"b\" data-c=\"1\">Kopier lenke</button><span role=\"status\" id=\"k-s\"></span>`);")
R(" document.documentElement.dataset.stil","",0) if False else None
cut("  html('who',","  if (!drag || !drag.on) over = null;","""  html('who', me && !choosing ? `<span>Du er <strong>${esc(m.name[me])}</strong></span><button type="button" data-w="?">Bytt</button>` : '<span>Hvem er du?</span>' + m.people.map((w) => `<button type="button" data-w="${esc(w.id)}" aria-pressed="${w.id === me}">${esc(w.name)}</button>`).join('') + (me ? '' : `<button type="button" data-w="+">${esc(user.name)}, ny i gruppa</button>`));
""")
s=re.sub(r"  html\('s-p'.*?\n",'',s)
R("""'<button type="button" class="b" id="p-del" data-x="ask">Slett prosjektet</button>'}""","""'<button type="button" class="b" id="p-out" data-x="out">Forlat prosjektet</button>' + (owner ? '<button type="button" class="b" id="p-del" data-x="ask">Slett prosjektet</button>' : '')}""")
cut("$('who').onclick","$('s-f').onchange","""$('who').onclick = async (e) => {
  const w = e.target.closest('[data-w]')?.dataset.w; if (!w) return; if (w === '?') { choosing = true; render(); return; }
  let id = w; if (w === '+') { id = 'm' + rid(); if (!(await commit([['people/' + id, { name: user.name, pos: Math.max(0, ...M.people.map((x) => x.pos)) + 1 }]]))) return; }
  const old = me; me = id; meBusy = true; choosing = false; render(); try { await rpc('jeg_er', { kode: pid, person: id }); } catch (x) { me = old; note(msg(x)); render(); } meBusy = false;
};
$('kode').onclick = (e) => { if (e.target.dataset.c) copy(location.origin + location.pathname + '#' + pid, $('k-s')); };
""")
R("commit([['plans/' + pid, { ...p, [k]: d }]]);","commit([['plan', { ...p, [k]: d }]]);")
cut("$('s-f').onclick","$('s-g').onchange","""$('s-f').onclick = async (e) => { const x = e.target.dataset.x; if (!x) return; if (x === 'ask' || x === 'no') { asking = x === 'ask'; render(); return; } asking = false; try { await chain; await rpc(x === 'yes' ? 'slett_prosjekt' : 'forlat', { kode: pid }); goHome(); } catch (y) { note(msg(y)); render(); } };
""")
# --- nytt prosjekt
cut("const make = async","$('i-ok').onclick","""const make = async (title, start, end, people, tasks) => {
  try { const j = await rpc('nytt_prosjekt', { prosjekt: { title, start, end }, personer: people, oppgaver: tasks }); note(''); open(j.code); return true; } catch (e) { note('Prosjektet ble ikke laget. ' + msg(e)); scrollTo({ top: 0 }); return false; }
};
""")
R("$('names').innerHTML = imp ? Object.keys(imp.order)","$('names').innerHTML = imp ? '<p class=\"small\" style=\"grid-column:1/-1;margin-top:6px\">Skriv ditt eget navn som «' + esc(user?.name || '') + '», så kobles du til riktig rad.</p>' + Object.keys(imp.order)")
R(".join('') : ''; };\n$('i-t')",".join('') : ''; if (imp && !imp.order[user?.name]) $('n-0').value = user?.name || $('n-0').value; };\n$('i-t')")
# --- oppstart
i=s.index("// Oppstart og deling"); j=s.index("</script>",i)
s=s[:i]+"""// Sider
const show = (x) => { side = x; if (x !== 'plan') { unlive(); pid = null; D = {}; } render(); };
const clear = () => { hist = []; sel = null; over = null; drag = null; asking = false; choosing = false; cancelAnimationFrame(raf); raf = 0; cur = {}; to = {}; scrolled = null; me = null; rev = 0; stale = false; };
const goHome = async () => { clear(); if (location.hash) history.pushState(null, '', location.pathname); show(user ? 'hjem' : 'inn'); scrollTo({ top: 0 }); if (!user) return; try { const j = await rpc('hjem', {}); home = j.plans; user.name = j.name; ls.set('bruker', JSON.stringify(user)); if (side === 'hjem') { if (!$('b-n').value) $('b-n').value = j.name; render(); } } catch (e) { if (e.kode !== 'ingen_bruker') note(msg(e)); } };
const open = async (k) => { clear(); note(''); D = {}; pid = k; side = 'plan'; if (location.hash.slice(1) !== k) history.pushState(null, '', '#' + k); render(); scrollTo({ top: 0 }); try { await load(); } catch (e) { if (e.kode === 'ingen_bruker') return; if (e.kode === 'ingen_tilgang') { await join(k); } else { note(msg(e)); } } };
const join = async (k) => { try { const j = await rpc('bli_med', { kode: k }); D = {}; pid = j.code; side = 'plan'; if (location.hash.slice(1) !== j.code) history.pushState(null, '', '#' + j.code); $('k-inn').value = ''; $('k-e').textContent = ''; await load(); scrollTo({ top: 0 }); } catch (e) { if (e.kode === 'ingen_bruker') return; if (side !== 'hjem') await goHome(); $('k-inn').value = k; $('k-e').textContent = msg(e); } };
const route = () => { const k = location.hash.slice(1).toUpperCase(); if (!user) { show('inn'); return; } if (/^[A-Z]{5}$/.test(k)) { if (k !== pid) open(k); } else goHome(); };
$('reg').onsubmit = async (e) => { e.preventDefault(); const n = $('r-n').value.trim(); if (!n) { $('r-e').textContent = 'Skriv navnet ditt.'; return; } $('r-ok').disabled = true; $('r-e').textContent = ''; try { user = null; user = await rpc('ny_bruker', { navn: n }); ls.set('bruker', JSON.stringify(user)); $('r-e').textContent = ''; note(ls.get('bruker') ? '' : 'Nettleseren lagrer ikke brukeren. Du må lage den på nytt neste gang.'); route(); } catch (x) { $('r-e').textContent = msg(x); } $('r-ok').disabled = false; };
$('bli').onsubmit = (e) => { e.preventDefault(); const k = $('k-inn').value.trim().toUpperCase(); if (!/^[A-Z]{5}$/.test(k)) { $('k-e').textContent = 'Id-en er på fem bokstaver.'; return; } join(k); };
$('pl').onclick = (e) => { const k = e.target.closest('[data-k]')?.dataset.k; if (k) open(k); };
$('hjem').onclick = goHome;
$('u-ok').onclick = async () => { const n = $('u-n').value.trim(); if (!n) return; try { user.name = (await rpc('bytt_navn', { navn: n })).name; ls.set('bruker', JSON.stringify(user)); $('u-s').textContent = 'Lagret.'; render(); } catch (e) { $('u-s').textContent = msg(e); } };
$('u-x').onclick = async () => { if ($('u-x').dataset.sure !== '1') { $('u-x').dataset.sure = '1'; $('u-x').textContent = 'Trykk en gang til for å slette'; return; } try { await rpc('slett_bruker', {}); user = null; ls.set('bruker', ''); home = []; memo.pl = null; $('u-x').dataset.sure = ''; $('u-x').textContent = 'Slett brukeren'; await goHome(); } catch (e) { $('u-s').textContent = msg(e); } };
addEventListener('popstate', route); addEventListener('hashchange', route);
addEventListener('resize', () => { if (P() && !drag) { cancelAnimationFrame(raf); raf = 0; cur = {}; to = {}; render(); } });
document.addEventListener('visibilitychange', () => { if (!document.hidden && side === 'plan' && !drag) refresh(); });
try { user = JSON.parse(ls.get('bruker') || 'null'); } catch {}
render(); route();
}
"""+s[j:]
R('</section>\n<section id="set"','''</section>
<section id="deg" class="band" hidden><h2>Brukeren din</h2><div style="max-width:460px"><label for="u-n">Navn</label><input id="u-n" maxlength="30"><div class="row"><button type="button" class="b" id="u-ok">Lagre navnet</button><button type="button" class="b" id="u-x">Slett brukeren</button><span role="status" id="u-s"></span></div><p class="small" style="margin-top:10px">Når du sletter brukeren, slettes også prosjekter der du er alene.</p></div></section>
<section id="set"''')
R("$('mine').hidden = $('new').hidden = side !== 'hjem';","$('mine').hidden = $('new').hidden = $('deg').hidden = side !== 'hjem'; if (side === 'hjem' && document.activeElement !== $('u-n')) $('u-n').value = user.name;")
# etter dra: hent endringer som ventet
R("commit([setTask(g.id, { who: me, pos: between(l, i) })]); else render();","commit([setTask(g.id, { who: me, pos: between(l, i) })]); else { render(); if (stale) refresh(); }")
s=s.replace("D[TC() + '/' + l[k]]?.pos","D['tasks/' + l[k]]?.pos")
R("const u = new U();","const u = new U(); let imp = null;"); R("let imp = null;\nconst read","const read")
# --- passord
R("finnes_ikke: 'Fant ikke noe prosjekt med den id-en.'","trenger_passord: 'Skriv inn passordet for prosjektet også.', feil_id_passord: 'Feil prosjekt-id eller passord.', svakt_passord: 'Passordet må ha 6 til 60 tegn.'")
R('<p>Skriv inn prosjekt-id-en på fem bokstaver. Du får den av noen i gruppa.</p><label for="k-inn">Prosjekt-id</label>','<p>Du får prosjekt-id-en og passordet av noen i gruppa.</p><label for="k-inn">Prosjekt-id, fem bokstaver</label>')
R('spellcheck="false"><div class="row"><button class="b p" id="k-ok">','spellcheck="false"><label for="k-p">Passord</label><input id="k-p" type="password" maxlength="60" autocomplete="off" style="max-width:320px"><div class="row"><button class="b p" id="k-ok">')
R('skriver inn prosjekt-id-en på nytt.</p>','skriver inn prosjekt-id-en og prosjektpassordet på nytt.</p>')
R('<div id="names"></div>','<div id="names"></div><div id="i-pw" hidden><label for="i-p">Passord for prosjektet</label><input id="i-p" maxlength="60" autocomplete="off" autocapitalize="none" spellcheck="false"><p class="small" style="margin-top:4px">Minst 6 tegn. Gruppa trenger dette og prosjekt-id-en for å bli med.</p></div>')
R('<input id="b-n" autocomplete="off">','<input id="b-n" autocomplete="off">\n<label for="b-p">Passord for prosjektet</label><input id="b-p" maxlength="60" autocomplete="off" autocapitalize="none" spellcheck="false"><p class="small" style="margin-top:4px">Minst 6 tegn. Gruppa trenger dette og prosjekt-id-en for å bli med.</p>')
R("$('i-ok').hidden = !imp;","$('i-ok').hidden = $('i-pw').hidden = !imp;")
R("const make = async (title, start, end, people, tasks) => {","const make = async (title, start, end, people, tasks, passord) => {")
R("personer: people, oppgaver: tasks });","personer: people, oppgaver: tasks, passord });")
R("Hver person må ha et eget navn.</p>'; return; }","Hver person må ha et eget navn.</p>'; return; }\n  if ($('i-p').value.trim().length < 6) { $('i-e').innerHTML = '<p style=\"margin-top:8px\">Passordet må ha minst 6 tegn.</p>'; $('i-p').focus(); return; }")
R("deps: p.dep.filter((d) => d[1] === k).map((d) => tid[d[0]]) }))));","deps: p.dep.filter((d) => d[1] === k).map((d) => tid[d[0]]) }))), $('i-p').value);")
R("if (ok) { $('i-t').value = ''; read(''); }","if (ok) { $('i-t').value = $('i-p').value = ''; read(''); }")
R(": !nn.length ? 'Skriv minst ett navn.' : '';",": !nn.length ? 'Skriv minst ett navn.' : $('b-p').value.trim().length < 6 ? 'Passordet må ha minst 6 tegn.' : '';")
R("name: name.slice(0, 30), pos: i + 1 })), []))","name: name.slice(0, 30), pos: i + 1 })), [], $('b-p').value))")
R("const join = async (k) => {","const join = async (k, passord = '') => {")
R("rpc('bli_med', { kode: k });","rpc('bli_med', { kode: k, passord });")
R("$('k-inn').value = ''; $('k-e').textContent = '';","$('k-inn').value = $('k-p').value = ''; $('k-e').textContent = '';")
R("$('k-inn').value = k; $('k-e').textContent = msg(e); }","$('k-inn').value = k; $('k-e').textContent = msg(e); $('k-p').focus(); }")
R("return; } join(k); };","return; } join(k, $('k-p').value); };")
R("""'<button type="button" class="b" id="p-del" data-x="ask">Slett prosjektet</button>' : '')}</div>`);""","""'<button type="button" class="b" id="p-del" data-x="ask">Slett prosjektet</button>' : '')}</div>${owner ? '<label for="p-pw">Nytt passord</label><div class="two" style="grid-template-columns:minmax(0,1fr) auto"><input id="p-pw" maxlength="60" autocomplete="off" autocapitalize="none" spellcheck="false"><button type="button" class="b" id="p-pwb" data-x="pw">Bytt</button></div><p class="small" style="margin-top:4px">De som alt er med, beholder tilgangen. Passordet kan ikke vises igjen.</p>' : ''}`);""")
R("if (!x) return; if (x === 'ask'","if (!x) return; if (x === 'pw') { try { await rpc('sett_passord', { kode: pid, passord: $('p-pw').value }); $('p-pw').value = ''; note('Passordet er byttet.'); } catch (y) { note(msg(y)); } scrollTo({ top: 0 }); return; } if (x === 'ask'")
# --- brukernavn og navn
R('<p>Du trenger bare et navn. Det vises for dem du deler prosjekt med.</p><label for="r-n">Navn</label><input id="r-n" maxlength="30" autocomplete="given-name" autocapitalize="words">','<p>Du trenger ikke passord eller e-post.</p><label for="r-u">Brukernavn</label><input id="r-u" maxlength="30" autocomplete="username" autocapitalize="none" spellcheck="false"><p class="small" style="margin-top:4px">Må være ditt eget. Bokstaver, tall, punktum og strek.</p><label for="r-n">Navn (valgfritt)</label><input id="r-n" maxlength="30" autocomplete="given-name" autocapitalize="words"><p class="small" style="margin-top:4px">Det gruppa kaller deg. Navnet kobler deg til riktig rad i et prosjekt. Er feltet tomt, brukes brukernavnet.</p>')
R('Brukeren har ikke passord og ligger i denne nettleseren. På en ny telefon eller PC lager du bruker med samme navn og skriver inn prosjekt-id-en og prosjektpassordet på nytt.','Brukeren ligger i denne nettleseren. På en ny telefon eller PC lager du en ny bruker med et annet brukernavn, men samme navn. Så blir du med i prosjektet på nytt.')
R('<label for="u-n">Navn</label><input id="u-n" maxlength="30">','<p>Brukernavn: <strong id="u-u"></strong></p><label for="u-n">Navn</label><input id="u-n" maxlength="30"><p class="small" style="margin-top:4px">Kobler deg til riktig rad når du blir med i et prosjekt.</p>')
R("mangler_navn: 'Navnet kan ikke være tomt.'","mangler_navn: 'Navnet kan ikke være tomt.', opptatt: 'Brukernavnet er tatt. Prøv et annet.', ugyldig_brukernavn: 'Brukernavnet må ha 2 til 30 tegn, uten mellomrom. Bruk bokstaver, tall, punktum og strek.'")
R("const n = $('r-n').value.trim(); if (!n) { $('r-e').textContent = 'Skriv navnet ditt.'; return; }","const b = $('r-u').value.trim(); if (!b) { $('r-e').textContent = 'Velg et brukernavn.'; return; }")
R("rpc('ny_bruker', { navn: n })","rpc('ny_bruker', { brukernavn: b, navn: $('r-n').value.trim() })")
R("user.name = j.name; ls.set","user.name = j.name; user.username = j.username; $('u-u').textContent = j.username; ls.set")
R("const n = $('u-n').value.trim(); if (!n) return; try","const n = $('u-n').value.trim(); try")
R("$('u-s').textContent = 'Lagret.'; render();","$('u-s').textContent = 'Lagret.'; $('u-n').value = user.name; render();")
# --- solo, eiere, flere enheter
R('margin-bottom:18px">Nytt prosjekt</h2>','margin-bottom:10px">Nytt prosjekt</h2>\n<div id="type" role="group" aria-label="Hvem er prosjektet for?"><button type="button" data-s="0" aria-pressed="true">For en gruppe</button><button type="button" data-s="1" aria-pressed="false">Bare for meg</button></div><p id="type-t" style="margin-bottom:22px"></p>')
R('#three{display:grid','#type{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}#type button{min-height:48px;padding:0 18px;border:2px solid var(--ink);border-radius:var(--r);background:none;font-weight:700;cursor:pointer}#type button[aria-pressed=true]{background:var(--ink);color:var(--bg)}#three{display:grid')
R('<div id="three"><div>','<div id="three"><div id="q-nb">')
R('<label for="b-n">Navn, skilt med komma</label><input id="b-n" autocomplete="off">\n','<div id="b-g"><label for="b-n">Navn, skilt med komma</label><input id="b-n" autocomplete="off">\n')
R('for å bli med.</p>\n<div class="row"><button class="b p" id="b-ok">','for å bli med.</p></div>\n<div class="row"><button class="b p" id="b-ok">')
R('<div><h2>Gruppa</h2>','<div id="s-gb"><h2>Gruppa</h2>')
R('<div><h2>Legg om planen med Claude</h2>','<div id="s-mb"><h2>Medlemmer</h2><div id="s-m"></div></div>\n<div><h2>Legg om planen med Claude</h2>')
R('<p class="small" style="margin-top:12px">Dra dine egne','<p class="small" id="hint" style="margin-top:12px">Dra dine egne')
R("opptatt: 'Brukernavnet er tatt.","siste_eier: 'Prosjektet må ha minst én eier.', opptatt: 'Brukernavnet er tatt.")
R("choosing = false, meBusy = false;","choosing = false, meBusy = false, solo = false, members = [], ut = null, alene = false;")
R("owner = j.owner; if (!meBusy)","owner = j.owner; solo = j.solo; members = j.members || []; if (!meBusy)")
R("if (side === 'plan') $('hjem').hidden = false;","if (side === 'plan') $('hjem').hidden = false; if (p && solo) $('kode').hidden = $('who').hidden = true; $('s-gb').hidden = solo; $('s-mb').hidden = solo || !owner;")
R("<span>${x.done} av ${x.tasks} oppgaver ferdig, ${x.people} ${x.people === 1 ? 'person' : 'personer'}</span><span>Id ${esc(x.code)}</span>","<span>${x.done} av ${x.tasks} oppgaver ferdig${x.solo ? '' : `, ${x.people} ${x.people === 1 ? 'person' : 'personer'}`}</span><span>${x.solo ? 'Bare for deg' : 'Id ' + esc(x.code)}</span>")
R("${w.id === me ? ' (du)' : ''}</b> ${e}","${w.id === me && !solo ? ' (du)' : ''}</b> ${e}")
R("$('ny-ok').textContent = me ?","$('ny-ok').textContent = me && !solo ?")
R("  html('clash',","  html('hint', solo ? 'Dra blokkene for å endre rekkefølgen. På mobil trykker du på blokken først, og drar etterpå. Helger er utelatt.' : 'Dra dine egne blokker for å endre rekkefølgen. Dra en annens oppgave til din rad for å ta den over. På mobil trykker du på blokken først, og drar etterpå. Helger er utelatt.');\n  html('clash',")
R("${owner ? '<label for=\"p-pw\">Nytt passord</label>","${solo ? '<p style=\"margin-top:16px\">Bare du ser dette prosjektet. Velger du et passord, blir det et gruppeprosjekt andre kan bli med i.</p>' : ''}${owner ? '<label for=\"p-pw\">' + (solo ? 'Passord for gruppa' : 'Nytt passord') + '</label>")
R("""data-x="pw">Bytt</button></div><p class="small" style="margin-top:4px">De som alt er med, beholder tilgangen. Passordet kan ikke vises igjen.</p>'""","""data-x="pw">' + (solo ? 'Del' : 'Bytt') + '</button></div><p class="small" style="margin-top:4px">' + (solo ? 'Minst 6 tegn.' : 'De som alt er med, beholder tilgangen. Passordet kan ikke vises igjen.') + '</p>'""")
R("""'<button type="button" class="b" id="p-out" data-x="out">Forlat prosjektet</button>' +""","""(solo ? '' : '<button type="button" class="b" id="p-out" data-x="out">Forlat prosjektet</button>') +""")
R("""data-x="yes">Slett for alle</button>""","""data-x="yes">' + (solo ? 'Slett' : 'Slett for alle') + '</button>""")
R("$('p-pw').value = ''; note('Passordet er byttet.');","$('p-pw').value = ''; note(solo ? 'Prosjektet er delt. Send prosjekt-id-en øverst og passordet til gruppa.' : 'Passordet er byttet.'); $('p-pw').blur(); await load();")
R("  setHTML('s-g',","""  setHTML('s-m', members.map((x) => `<div style="padding:10px 0;border-top:1px solid var(--ink)"><strong>${esc(x.name)}</strong> ${'(' + esc(x.email) + ')'}${x.owner ? ', eier' : ''}${x.self ? ', deg' : ''}${x.self ? '' : `<div class="row" style="margin-top:6px">${ut === x.id ? `<button type="button" class="b p" id="mx-${x.id}" data-m="fjern" data-u="${x.id}">Ja, fjern</button><button type="button" class="b" id="mn-${x.id}" data-m="nei">Behold</button>` : `<button type="button" class="b" id="me-${x.id}" data-m="${x.owner ? 'ikke_eier' : 'eier'}" data-u="${x.id}">${x.owner ? 'Fjern som eier' : 'Gjør til eier'}</button><button type="button" class="b" id="mu-${x.id}" data-m="spor" data-u="${x.id}">Fjern</button>`}</div>`}</div>`).join('') + '<p class="small" style="margin-top:8px">Eiere kan bytte passord, fjerne medlemmer og slette prosjektet. Bytt passord når du fjerner noen, ellers kan de bli med igjen.</p>');
  setHTML('s-g',""")
R("$('s-g').onchange","""$('s-m').onclick = async (e) => { const { m, u: id } = e.target.dataset; if (!m) return; if (m === 'spor' || m === 'nei') { ut = m === 'spor' ? id : null; render(); return; } ut = null; try { await rpc('medlem', { kode: pid, bruker: id, handling: m }); await load(); } catch (y) { note(msg(y)); render(); } };
$('s-g').onchange""")
R("prosjekt: { title, start, end },","prosjekt: { title, start, end, solo: alene },")
R("$('q-t').value = u.ask(); $('q-s')","let t = u.ask(); if (alene) t = t.replace('en gruppeoppgave', 'en oppgave jeg gjør alene').replace('arbeidsfordeling', 'arbeidsplan').replace(/Antall personer: .*/, 'Antall personer: 1').replace(';Person 2;', ';Person 1;').replace(/- Bruk Person 1, .*/, '- Bruk Person 1 på alle oppgavene.').replace(' Legg opp til at alle kan jobbe samtidig, og ta bare', ' Ta bare').replace(', rapportskriving og felles gjennomlesning. En annen enn den som regnet, kontrollerer.', ', rapportskriving og gjennomlesning.'); $('q-t').value = t; $('q-s')")
R("' personer. Skriv inn navnene deres.' : '';","(alene ? ' person. Alle oppgavene blir dine.' : ' personer. Skriv inn navnene deres.') : ''; if (imp && alene) $('i-s').textContent = imp.title + ': ' + Object.keys(imp.T).length + ' oppgaver, og alle blir dine.';")
R("$('i-ok').hidden = $('i-pw').hidden = !imp;","$('i-ok').hidden = !imp; $('i-pw').hidden = !imp || alene; $('names').hidden = alene;")
R("$('i-ok').onclick = async () => {","""const setType = (x) => { alene = x; for (const b of $('type').children) b.setAttribute('aria-pressed', (b.dataset.s === '1') === x); $('type-t').textContent = x ? 'Bare du ser prosjektet. Det trenger ikke passord, og du kan dele det senere.' : 'Prosjektet får en id og et passord som gruppa bruker for å bli med.'; $('q-nb').hidden = $('b-g').hidden = x; ask(); read($('i-t').value); };
$('type').onclick = (e) => { const b = e.target.closest('[data-s]'); if (b) setType(b.dataset.s === '1'); };
const soloImport = async () => {
  const p = imp, tid = {}, at = []; for (const w in p.order) { let s = 0; for (const k of p.order[w]) { at.push([s, k]); s += p.dur[k]; } }
  at.sort((a, b) => a[0] - b[0]); at.forEach(([, k], i) => { tid[k] = 't' + i; });
  $('i-ok').disabled = true; const ok = await make(p.title, isoS(p.start), p.frist ? isoS(p.frist) : '', [{ id: 'm0', name: user.name, pos: 1 }], at.map(([, k], i) => ({ id: tid[k], title: p.T[k].slice(0, 60), days: p.dur[k], who: 'm0', home: 'm0', pos: i + 1, done: p.done.includes(k), desc: (p.desc[k] || '').slice(0, 2000), deps: p.dep.filter((d) => d[1] === k).map((d) => tid[d[0]]) })), ''); $('i-ok').disabled = false; if (ok) { $('i-t').value = ''; read(''); }
};
$('i-ok').onclick = async () => { if (alene) return soloImport();""")
R("nn = [...new Set($('b-n').value","nn = alene ? [user.name] : [...new Set($('b-n').value")
R(": $('b-p').value.trim().length < 6 ?",": !alene && $('b-p').value.trim().length < 6 ?")
R("choosing = false; cancelAnimationFrame(raf);","choosing = false; solo = false; members = []; ut = null; cancelAnimationFrame(raf);")
R("$('hjem').onclick = goHome;","""$('hjem').onclick = goHome;
setType(false);""")
# --- e-post, passord, møter
cut('<form id="reg">','</form>',"""<form id="reg"><div id="inn-t" class="velg" role="group" aria-label="Har du bruker?"><button type="button" data-i="0" aria-pressed="true">Ny bruker</button><button type="button" data-i="1" aria-pressed="false">Logg inn</button></div>
<h2 id="r-h">Lag en bruker</h2><label for="r-u">E-post</label><input id="r-u" type="email" maxlength="200" autocomplete="username" autocapitalize="none" spellcheck="false">
<div id="r-nb"><label for="r-n">Navn</label><input id="r-n" maxlength="30" autocomplete="given-name" autocapitalize="words"><p class="small" style="margin-top:4px">Det gruppa kaller deg. Navnet kobler deg til riktig rad i et prosjekt.</p></div>
<label for="r-p">Passord</label><input id="r-p" type="password" maxlength="72" autocomplete="new-password"><p class="small" id="r-ph" style="margin-top:4px">Minst 8 tegn. Et glemt passord kan ikke sendes på e-post, så lagre det i nettleseren.</p>
<div class="row"><button class="b p" id="r-ok">Lag bruker</button><span class="err" id="r-e" role="alert"></span></div><p class="small" id="r-i" style="margin-top:14px">E-posten vises for dem du deler prosjekt med, så dere kan invitere hverandre til møter.</p></form>""")
R('#type{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}#type button{','.velg{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}.velg button{')
R('#type button[aria-pressed=true]','.velg button[aria-pressed=true]')
R('<div id="type" role','<div id="type" class="velg" role')
R('<p>Brukernavn: <strong id="u-u"></strong></p>','<p>E-post: <strong id="u-u" style="overflow-wrap:anywhere"></strong></p>')
R('<button type="button" class="b" id="u-ok">Lagre navnet</button><button type="button" class="b" id="u-x">Slett brukeren</button><span role="status" id="u-s"></span></div>','<button type="button" class="b" id="u-ok">Lagre navnet</button></div><label for="u-p">Nytt passord</label><input id="u-p" type="password" maxlength="72" autocomplete="new-password"><p class="small" style="margin-top:4px">Minst 8 tegn. Du blir logget ut på andre enheter.</p><div class="row"><button type="button" class="b" id="u-pb">Bytt passord</button></div><p role="status" id="u-s" style="margin-top:8px"></p><div class="row"><button type="button" class="b" id="u-ut">Logg ut</button><button type="button" class="b" id="u-x">Slett brukeren</button></div>')
R("Brukeren din finnes ikke lenger. Lag en ny.","Du er logget ut. Logg inn på nytt.")
R("opptatt: 'Brukernavnet er tatt. Prøv et annet.', ugyldig_brukernavn: 'Brukernavnet må ha 2 til 30 tegn, uten mellomrom. Bruk bokstaver, tall, punktum og strek.'","opptatt: 'E-posten har allerede en bruker. Velg «Logg inn».', ugyldig_epost: 'Skriv en gyldig e-postadresse.', svakt_brukerpassord: 'Passordet må ha minst 8 tegn.', feil_innlogging: 'Feil e-post eller passord.', ugyldig_mote: 'Møtet må ha dato, klokkeslett og varighet fra 5 minutter.', for_langt: 'Teksten er for lang.', mote_slettet: 'Møtet er slettet av noen andre.'")
cut("$('reg').onsubmit","$('bli').onsubmit","""let inne = false;
const setInn = (x) => { inne = x; for (const b of $('inn-t').children) b.setAttribute('aria-pressed', (b.dataset.i === '1') === x); $('r-h').textContent = x ? 'Logg inn' : 'Lag en bruker'; $('r-ok').textContent = x ? 'Logg inn' : 'Lag bruker'; $('r-nb').hidden = $('r-ph').hidden = $('r-i').hidden = x; $('r-p').autocomplete = x ? 'current-password' : 'new-password'; $('r-e').textContent = ''; };
$('inn-t').onclick = (e) => { const b = e.target.closest('[data-i]'); if (b) setInn(b.dataset.i === '1'); };
$('reg').onsubmit = async (e) => { e.preventDefault(); const epost = $('r-u').value.trim(), navn = $('r-n').value.trim(), passord = $('r-p').value; const er = !epost ? 'Skriv e-posten din.' : !inne && !navn ? 'Skriv navnet ditt.' : !passord ? 'Skriv et passord.' : !inne && passord.length < 8 ? FEIL.svakt_brukerpassord : ''; $('r-e').textContent = er; if (er) return; $('r-ok').disabled = true;
  try { user = null; user = await rpc(inne ? 'logg_inn' : 'ny_bruker', inne ? { epost, passord } : { epost, navn, passord }); ls.set('bruker', JSON.stringify(user)); ls.set('kjent', '1'); $('r-p').value = ''; note(''); route(); } catch (x) { $('r-e').textContent = msg(x); } $('r-ok').disabled = false; };
""")
R("user.username = j.username; $('u-u').textContent = j.username;","user.email = j.email; $('u-u').textContent = j.email;")
R("$('u-x').onclick","""const utlogget = async () => { user = null; ls.set('bruker', ''); home = []; memo.pl = null; $('u-s').textContent = $('u-p').value = ''; for (const i of ['i-t', 'i-p', 'b-p', 'b-n', 'k-p', 'k-inn']) $(i).value = ''; read(''); setInn(true); await goHome(); };
$('u-ut').onclick = async () => { try { await rpc('logg_ut', {}); } catch (e) { $('u-s').textContent = msg(e); return; } await utlogget(); };
$('u-pb').onclick = async () => { try { await rpc('bytt_brukerpassord', { passord: $('u-p').value }); $('u-p').value = ''; $('u-s').textContent = 'Passordet er byttet.'; } catch (e) { $('u-s').textContent = msg(e); } };
$('u-x').onclick""")
R("await rpc('slett_bruker', {}); user = null; ls.set('bruker', ''); home = []; memo.pl = null; $('u-x').dataset.sure = ''; $('u-x').textContent = 'Slett brukeren'; await goHome();","await rpc('slett_bruker', {}); $('u-x').dataset.sure = ''; $('u-x').textContent = 'Slett brukeren'; await utlogget();")
R("setType(false);","setType(false); setInn(!!ls.get('kjent'));")
# møter
R('</main>\n<style>#new',"""</main>
<style>#mo a.b{display:inline-flex;align-items:center;text-decoration:none}#mo textarea{resize:vertical}.ml{display:grid;gap:8px;margin-bottom:26px}.ml button{padding:10px 14px 14px;border:0;border-radius:var(--r);background:var(--blue);color:var(--blue-t);box-shadow:var(--bs);text-align:left;cursor:pointer}.ml button.old{background:var(--done);color:var(--done-t)}.ml button[aria-pressed=true]{outline:3px solid var(--ink);outline-offset:2px}.ml b{display:block;font-size:18px;overflow-wrap:anywhere}.ml span{font-size:15px}</style>
<section id="mo" class="band" hidden><h2>Møter og referater</h2><div class="grid"><div><div id="m-l"></div>
<form id="m-n"><h2>Nytt møte</h2><label for="mn-t">Tema</label><input id="mn-t" maxlength="80" autocomplete="off"><div class="two"><div><label for="mn-a">Dato og klokkeslett</label><input id="mn-a" type="datetime-local"></div><div><label for="mn-m">Minutter</label><input id="mn-m" type="number" min="5" max="1440" value="60"></div></div><label for="mn-p">Sted eller møtelenke</label><input id="mn-p" maxlength="200" autocomplete="off"><div class="row"><button class="b p">Legg til møtet</button><span class="err" id="mn-e" role="alert"></span></div></form></div>
<div><div id="m-v"></div><div id="m-i"></div></div></div></section>
<style>#new""")
R("for (const c of ['people', 'tasks']) for","for (const c of ['people', 'tasks', 'meetings']) for")
R("$('plan').hidden = $('set').hidden","$('plan').hidden = $('mo').hidden = $('set').hidden")
R("then((j) => { rev = j.rev; note(''); return true; }","then((j) => { rev = j.rev; note(''); flett(j.flettet || {}); return true; }")
R("  setHTML('s-m',","  drawMeet();\n  setHTML('s-m',")
R("let asking = false;\n","""// Møter: feltene lagres hver for seg, så to kan redigere samme møte
let msel = null, inv = null, mdel = false, nt = 0;
const two = (n) => String(n).padStart(2, '0');
const mtid = (x) => { const d = new Date(x.at); return ['søn.', 'man.', 'tir.', 'ons.', 'tor.', 'fre.', 'lør.'][d.getDay()] + ' ' + d.getDate() + '. ' + MON[d.getMonth()] + (d.getFullYear() === new Date().getFullYear() ? '' : ' ' + d.getFullYear()) + ' kl. ' + two(d.getHours()) + '.' + two(d.getMinutes()); };
const mslutt = (x) => new Date(+new Date(x.at) + x.mins * 6e4);
const meet = () => (msel ? D['meetings/' + msel] : null);
const setMeet = (id, ch, extra) => { D['meetings/' + id] = { ...D['meetings/' + id], ...ch }; render(); return save([['meetings/' + id, { ...ch, ...extra }]]); };
const utc = (d) => d.toISOString().replace(/[-:]|\\.\\d+/g, '');
const beskriv = (x) => [x.agenda, 'Prosjekt: ' + D.plan.title].filter(Boolean).join('\\n\\n');
const drawMeet = () => {
  const l = col('meetings'), t = Date.now(), nye = l.filter((x) => +mslutt(x) >= t).sort((a, b) => (a.at < b.at ? -1 : 1)), gamle = l.filter((x) => +mslutt(x) < t).sort((a, b) => (a.at > b.at ? -1 : 1));
  const kn = (x, g) => `<button type="button" id="ml-${esc(x.id)}" data-v="${esc(x.id)}"${g ? ' class="old"' : ''} aria-pressed="${x.id === msel}"><b>${esc(x.title)}</b><span>${mtid(x)}${g ? (x.notes ? ', har referat' : ', mangler referat') : ''}</span></button>`;
  setHTML('m-l', l.length ? `<div class="ml">${nye.map((x) => kn(x)).join('')}${gamle.map((x) => kn(x, 1)).join('')}</div>` : '<p style="margin-bottom:22px">Ingen møter ennå.</p>');
  const x = meet(); if (!x) { msel = null; inv = null; html('m-v', l.length ? '<p>Trykk på et møte for å skrive referat eller invitere.</p>' : ''); html('m-i', ''); return; }
  setHTML('m-v', `<label for="me-t" style="margin-top:0">Tema</label><input id="me-t" data-f="title" maxlength="80" value="${esc(x.title)}"><div class="two"><div><label for="me-a">Dato og klokkeslett</label><input id="me-a" data-f="at" type="datetime-local" value="${esc(x.at)}"></div><div><label for="me-m">Minutter</label><input id="me-m" data-f="mins" type="number" min="5" max="1440" value="${x.mins}"></div></div><label for="me-p">Sted eller møtelenke</label><input id="me-p" data-f="place" maxlength="200" value="${esc(x.place)}"><label for="me-g">Saksliste</label><textarea id="me-g" data-f="agenda" rows="3" maxlength="5000">${esc(x.agenda)}</textarea>
${solo ? '' : `<p style="margin:12px 0 4px">Til stede</p><div class="deps">${M.people.map((w) => `<label><input type="checkbox" id="mp-${esc(w.id)}" data-pr="${esc(w.id)}"${x.present.includes(w.id) ? ' checked' : ''}><span>${esc(w.name)}</span></label>`).join('')}</div>`}
<label for="me-n">Referat</label><textarea id="me-n" data-mid="${esc(msel)}" rows="9" maxlength="50000">${esc(x.notes)}</textarea><p class="small" style="margin-top:4px">Lagres mens du skriver. Alle i prosjektet kan lese og endre.</p>
<div class="row"><button type="button" class="b p" id="me-i" data-q="inv">${solo ? 'Legg i kalenderen' : 'Inviter gruppa'}</button><button type="button" class="b" id="me-c" data-q="kop">Kopier referatet</button>${mdel ? '<button type="button" class="b p" id="me-y" data-q="ja">Ja, slett møtet</button><button type="button" class="b" id="me-x" data-q="nei">Behold</button>' : '<button type="button" class="b" id="me-d" data-q="slett">Slett møtet</button>'}</div><p role="status" id="me-s" class="small" style="margin-top:6px"></p>`);
  if (!inv) { html('m-i', ''); return; }
  const til = inv.filter((a) => !a.self), med = new Set(inv.map((a) => a.person)), uten = solo ? [] : M.people.filter((w) => !med.has(w.id)).map((w) => esc(w.name)), a = new Date(x.at), b = mslutt(x), ep = til.map((y) => y.email).join(',');
  const g = 'https://calendar.google.com/calendar/render?' + new URLSearchParams({ action: 'TEMPLATE', text: x.title, dates: utc(a) + '/' + utc(b), details: beskriv(x), location: x.place, ...(ep ? { add: ep } : {}) }), o = 'https://outlook.office.com/calendar/deeplink/compose?' + new URLSearchParams({ path: '/calendar/action/compose', rru: 'addevent', subject: x.title, startdt: a.toISOString(), enddt: b.toISOString(), body: beskriv(x), location: x.place, ...(ep ? { to: ep } : {}) }).toString().replace(/\\+/g, '%20');
  html('m-i', `<h2 style="margin-top:22px">${solo ? 'Legg i kalenderen' : 'Send invitasjonen'}</h2>${solo ? '' : `<p>${til.length ? 'Går til ' + til.map((y) => esc(y.name) + ' (' + esc(y.email) + ')').join(', ') + '.' : 'Ingen andre har blitt med i prosjektet ennå.'}${uten.length ? ' Ingen bruker er koblet til ' + uten.join(', ') + '.' : ''}</p><p style="margin-top:6px">Kalenderen din åpnes med møtet fylt ut. Sjekk at alle står som deltakere, og send derfra.</p>`}<div class="row"><a class="b" id="mi-g" target="_blank" rel="noopener noreferrer" href="${esc(g)}">Google Kalender</a><a class="b" id="mi-o" target="_blank" rel="noopener noreferrer" href="${esc(o)}">Outlook</a><button type="button" class="b" id="mi-f" data-q="ics">Kalenderfil til meg selv</button>${ep ? '<button type="button" class="b" id="mi-e" data-q="ep">Kopier e-postadressene</button>' : ''}</div><p role="status" id="mi-s" class="small" style="margin-top:6px"></p>${solo ? '' : '<p class="small" style="margin-top:6px">Flytter du møtet etterpå, må du endre det i kalenderen også.</p>'}`);
};
$('m-n').onsubmit = (e) => { e.preventDefault(); const title = $('mn-t').value.trim(), at = $('mn-a').value.slice(0, 16), mins = Math.round(Number($('mn-m').value)); const er = !title ? 'Skriv hva møtet handler om.' : !at ? 'Velg dato og klokkeslett.' : !(mins >= 5 && mins <= 1440) ? 'Møtet må vare fra 5 minutter til ett døgn.' : ''; $('mn-e').textContent = er; if (er) return;
  nlagre(); const id = 'r' + rid(); msel = id; inv = null; mdel = false; const place = $('mn-p').value.trim(); $('mn-t').value = $('mn-p').value = ''; setMeet(id, { title, at, mins, place, agenda: '', notes: '', present: [] }); };
$('m-l').onclick = (e) => { const v = e.target.closest('[data-v]')?.dataset.v; if (!v || v === msel) return; document.activeElement?.blur(); nlagre(); msel = v; inv = null; mdel = false; render(); };
// Referatet: sender også teksten jeg startet fra, så databasen kan flette hvis noen andre skrev samtidig
const nlagre = () => { clearTimeout(nt); const t = $('me-n'); if (!t || !D['meetings/' + t.dataset.mid] || side !== 'plan') return; const fra = t._b ?? t.defaultValue; if (t.value === fra) return; t._b = t.value; t._s = t.value; setMeet(t.dataset.mid, { notes: t.value }, { notes0: fra }); };
const flett = (f) => { for (const id in f) { if (D['meetings/' + id]) D['meetings/' + id] = { ...D['meetings/' + id], notes: f[id] }; const t = $('me-n'); if (t && id === t.dataset.mid && f[id].endsWith(t._s ?? '\\u0000')) { t.value = f[id].slice(0, f[id].length - t._s.length) + t.value; t._b = f[id]; } stale = true; } };
$('m-v').oninput = (e) => { if (e.target.id === 'me-n') { clearTimeout(nt); nt = setTimeout(nlagre, 1500); } };
$('m-v').onchange = (e) => { const t = e.target, x = meet(); if (!x) return; if (t.id === 'me-n') { nlagre(); return; }
  if (t.dataset.pr) { const s = new Set(x.present); t.checked ? s.add(t.dataset.pr) : s.delete(t.dataset.pr); setMeet(msel, { present: [...s] }); return; }
  const f = t.dataset.f; if (!f) return; let v = t.value.trim(); if (f === 'at') v = v.slice(0, 16); if (f === 'mins') v = Math.round(Number(v)); if ((f === 'title' || f === 'at') && !v || f === 'mins' && !(v >= 5 && v <= 1440)) { t.value = x[f]; return; } setMeet(msel, { [f]: v }); };
$('mo').addEventListener('click', async (e) => { const q = e.target.closest('[data-q]')?.dataset.q, x = meet(); if (!q || !x) return; nlagre(); const id = msel;
  if (q === 'slett' || q === 'nei') { mdel = q === 'slett'; render(); } else if (q === 'ja') { mdel = false; msel = null; inv = null; delete D['meetings/' + id]; render(); save([['meetings/' + id, null]]); }
  else if (q === 'inv') { try { const l = solo ? [] : await rpc('adresser', { kode: pid }); if (msel === id) { inv = l; render(); $('mi-g')?.scrollIntoView({ block: 'nearest' }); } } catch (y) { note(msg(y)); } }
  else if (q === 'ep') copy(inv.filter((a) => !a.self).map((a) => a.email).join(', '), $('mi-s'));
  else if (q === 'kop') { const y = meet(), n = y.present.map((p) => M.name[p]).filter(Boolean); copy([y.title, mtid(y) + (y.place ? ', ' + y.place : ''), n.length ? 'Til stede: ' + n.join(', ') : '', y.agenda ? '\\nSaksliste\\n' + y.agenda : '', '\\nReferat\\n' + (y.notes || '(tomt)')].filter(Boolean).join('\\n'), $('me-s')); }
  else if (q === 'ics') { const k = (s) => String(s).replace(/[\\\\;,]/g, '\\\\$&').replace(/\\r?\\n/g, '\\\\n'), en = new TextEncoder(), br = (s) => { let r = '', n = 0; for (const c of s) { const w = en.encode(c).length; if (n + w > 73) { r += '\\r\\n '; n = 1; } r += c; n += w; } return r; };
    const f = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Gruppeplan//NO', 'BEGIN:VEVENT', 'UID:' + id + '-' + pid + '@gruppeplan', 'DTSTAMP:' + utc(new Date()), 'DTSTART:' + utc(new Date(x.at)), 'DTEND:' + utc(mslutt(x)), 'SUMMARY:' + k(x.title), 'LOCATION:' + k(x.place), 'DESCRIPTION:' + k(beskriv(x)), 'END:VEVENT', 'END:VCALENDAR'].map(br).join('\\r\\n') + '\\r\\n';
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([f], { type: 'text/calendar' })); a.download = 'møte.ics'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 9000); } });
document.addEventListener('visibilitychange', () => { if (document.hidden) nlagre(); });
let asking = false;
""")
R("const clear = () => { hist","const clear = () => { nlagre(); msel = null; inv = null; mdel = false; hist")
# --- samlet tidslinje på forsiden, tegnet med de samme delene som i prosjektet
i0=s.index('#box{overflow-x'); i1=s.index('</style>',i0)
css=re.sub(r'#(box|cv|now|end|days)\b',r'.\1',s[i0:i1]); s=s[:i0]+css+s[i1:]
R('<div id="box"><div id="cv"><div id="end"></div>','<div id="box" class="box"><div id="cv" class="cv"><div id="end" class="end"></div>')
R('<div id="now"></div>','<div id="now" class="now"></div>'); R('<div id="days"></div>','<div id="days" class="days"></div>')
R('#leg{display:flex','.leg{display:flex'); R('#leg span{','.leg span{'); R('#leg i{','.leg i{')
R('<div id="leg" class="band"></div>','<div id="leg" class="band leg"></div>')
R('<section id="mine" class="band" hidden>',"""<section id="alt" hidden><div class="band" style="padding-bottom:0"><h2>Tidslinjen din</h2><div id="alt-v" class="velg" role="group" aria-label="Hva vil du se?"><button type="button" data-h="0" aria-pressed="true">Mine oppgaver</button><button type="button" data-h="1" aria-pressed="false">Hele gruppa</button></div><p id="alt-t" class="small"></p></div><div id="alt-l" class="band leg"></div><div id="alt-b" class="box"><div id="alt-c" class="cv"></div></div></section>
<section id="mine" class="band" hidden>""")
R('.velg button[aria-pressed=true]','#inn-t{margin-bottom:22px}.velg button[aria-pressed=true]')
R("const col = (c) => Object.keys(D).filter((k) => k.startsWith(c + '/')).map((k) => ({ id: k.slice(c.length + 1), ...D[k] }));","const col = (c, S = D) => Object.keys(S).filter((k) => k.startsWith(c + '/')).map((k) => ({ id: k.slice(c.length + 1), ...S[k] }));")
R("const model = () => {\n  const p = D.plan,","const model = (S = D) => {\n  const p = S.plan,")
R("people = col(MC()).sort","people = col(MC(), S).sort"); R("for (const t of col(TC())) T[t.id]","for (const t of col(TC(), S)) T[t.id]")
R("use = over || order,","use = (S === D && over) || order,")
R("const drawTime = (ms = 800) => {","""const mal = (last, bw) => { const small = innerWidth < 700, pad = small ? 16 : 40; return { D: small ? 31 : Math.max(32, Math.min(64, (bw - 2 * pad) / last)), H: small ? 46 : 62, pitch: small ? 88 : 124, pad, top: 38 }; };
const dagrad = (m, last, g) => Array.from({ length: last }, (_, i) => { const x = date(m, i), mon = x.getDay() === 1 || i === 0, t = i === m.now && m.workday; return `<div class="${mon ? 'm' : ''}${t ? ' t' : ''}" style="left:${g.pad + i * g.D}px;width:${g.D}px"><b>${t ? 'I dag' : mon ? 'Uke ' + u.week(x) : i === m.end - 1 ? 'Frist' : ''}</b><span>${x.getDate()}</span></div>`; }).join('');
const radnavn = (navn, info, topp, W, pad) => `<div class="who" style="top:${topp}px;width:${W}px"><span style="left:${pad}px;margin-left:${pad}px"><b>${esc(navn)}</b> ${esc(info)}</span></div>`;
const ferdigInfo = (m, w) => { const l = m.order[w]; return l.length ? 'ferdig ' + fmt(m, m.L[l[l.length - 1]].e - 1) : 'ingen oppgaver'; };
const drawTime = (ms = 800) => {""")
R("const m = M, small = innerWidth < 700, bw =","const m = M, bw =")
R("  const pad = small ? 16 : 40, d = small ? 31 : Math.max(32, Math.min(64, (bw - 2 * pad) / last));\n  G = { D: d, H: small ? 46 : 62, pitch: small ? 88 : 124, pad, top: 38 };","  G = mal(last, bw); const pad = G.pad, d = G.D;")
cut("  html('rows', ","  for (const id in els) if","  html('rows', m.people.map((w, k) => radnavn(w.name + (w.id === me && !solo ? ' (du)' : ''), ferdigInfo(m, w.id), k * G.pitch + 10, W, pad)).join(''));\n  html('days', dagrad(m, last, G));\n")
R("// Dra og slipp\n","""// Samlet tidslinje: hvert prosjekt regnes ut for seg og legges på en felles datolinje
let hele = false, rullet = false;
const alle = () => home.filter((x) => x.oppgaver && x.done < x.tasks).map((x) => { const S = { plan: { title: x.title, start: x.start, end: x.end || '' } }; for (const k in x.personer) S['people/' + k] = x.personer[k]; for (const k in x.oppgaver) S['tasks/' + k] = x.oppgaver[k]; return { x, m: model(S) }; });
const status = (r, y) => (r ? r + (r === 1 ? ' oppgave' : ' oppgaver') + ' skulle vært startet. ' : 'Alt som skulle vært startet, er i gang. ') + (y ? y + ' i gang er over tiden.' : 'Ingen er over tiden.');
const drawAlt = () => {
  const A = alle(); $('alt').hidden = !A.length; if (!A.length) return ''; const mine = A.filter((a) => a.x.me && a.m.name[a.x.me]), uten = A.filter((a) => !mine.includes(a));
  const n = new Date(), td = new Date(n.getFullYear(), n.getMonth(), n.getDate()), f0 = A.reduce((s, a) => (a.m.start < s ? a.m.start : s), A[0].m.start), bak = new Date(td.getFullYear(), td.getMonth(), td.getDate() - 84);
  let s0 = f0 < bak ? bak : f0; s0 = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate() - (s0.getDay() + 6) % 7);
  const felles = { start: s0, now: u.index(s0, td), workday: td.getDay() % 6 !== 0, end: null };
  for (const a of A) a.o = u.index(s0, a.m.start);
  const rader = hele ? A.flatMap((a) => a.m.people.map((w, i) => ({ a, w: w.id, t: i ? '' : a.x.title, navn: w.name + (w.id === a.x.me && !a.x.solo ? ' (du)' : '') }))) : mine.map((a) => ({ a, w: a.x.me, t: '', navn: a.x.title }));
  const last = Math.min(400, Math.max(10, felles.now + 1, ...rader.flatMap((r) => [r.a.o + (r.a.m.end || 0), ...r.a.m.order[r.w].map((k) => r.a.o + r.a.m.L[k].e)])) + 1), b = $('alt-b'), g = mal(last, b.clientWidth || innerWidth), W = g.pad * 2 + last * g.D;
  let y = 0, s = ''; for (const r of rader) { const m = r.a.m, o = r.a.o;
    if (r.t) { s += `<div class="who pro" style="top:${y}px;width:${W}px"><span style="left:${g.pad}px;margin-left:${g.pad}px"><b>${esc(r.t)}</b></span></div>`; y += 38; }
    s += radnavn(r.navn, ferdigInfo(m, r.w) + (!hele && m.end ? ', frist ' + fmt(m, m.end - 1) : ''), y + 10, W, g.pad);
    if (m.end && o + m.end > 0) s += `<div class="end" style="left:${g.pad + (o + m.end) * g.D}px;top:${y + 8}px;height:${g.pitch - 8}px"></div>`;
    for (const k of m.order[r.w]) { const l = m.L[k], t = m.T[k], fra = Math.max(0, o + l.s), til = Math.min(last, o + l.e); if (til <= fra) continue; s += `<button type="button" class="bl k-${m.kind[k]}" data-k="${esc(r.a.x.code)}" data-t="${esc(k)}" style="left:${g.pad + fra * g.D + 1}px;top:${y + g.top}px;width:${(til - fra) * g.D - 2}px;height:${g.H}px" aria-label="${esc(t.title + ', ' + r.a.x.title + ', ' + m.name[r.w] + ', ' + dg(t.days) + ', ' + KIND[m.kind[k]])}"><b>${esc(t.title)}</b><small>${dg(t.days)}</small></button>`; }
    y += g.pitch; }
  y += 22; html('alt-c', rader.length ? s + `<div class="now" style="left:${g.pad + felles.now * g.D - 1}px;height:${y}px"></div><div class="days" style="top:${y}px;width:${W}px">${dagrad(felles, last, g)}</div>` : ''); Object.assign($('alt-c').style, { width: W + 'px', height: (rader.length ? y + 56 : 0) + 'px' });
  $('alt-l').hidden = !rader.length; $('alt-v').hidden = A.every((a) => a.x.solo);
  $('alt-t').textContent = (hele ? '' : uten.map((a) => 'Åpne ' + a.x.title + ' og velg hvem du er, så kommer oppgavene dine med her.').join(' ')) || 'Trykk på en blokk for å åpne den i prosjektet.';
  if (!rullet && b.scrollWidth > b.clientWidth) { rullet = true; b.scrollLeft = g.pad + felles.now * g.D - b.clientWidth * 0.5; }
  if (!mine.length) return ''; const ant = (k) => mine.reduce((q, a) => q + a.m.order[a.x.me].filter((i) => a.m.kind[i] === k).length, 0); return status(ant('red'), ant('yellow'));
};
// Dra og slipp
""")
R(".two{display:grid",".who.pro{height:34px;border-top:2px solid var(--ink)}.who.pro span{top:6px}.who.pro b{font-size:20px}.two{display:grid")
R("$('leg').innerHTML = Object","$('leg').innerHTML = $('alt-l').innerHTML = Object")
R("(r ? r + (r === 1 ? ' oppgave' : ' oppgaver') + ' skulle vært startet. ' : 'Alt som skulle vært startet, er i gang. ') + (y ? y + ' i gang er over tiden.' : 'Ingen er over tiden.');\n  html('who'","status(r, y);\n  html('who'")
R("$('mine').hidden = $('new').hidden = $('deg').hidden = side !== 'hjem';","$('mine').hidden = $('new').hidden = $('deg').hidden = side !== 'hjem'; $('alt').hidden = true;")
R("    if (side === 'hjem') { html('pl',","    if (side === 'hjem') { $('sum').textContent = drawAlt() || $('sum').textContent; html('pl',")
R("$('pl').onclick","""$('alt-v').onclick = (e) => { const b = e.target.closest('[data-h]'); if (!b) return; hele = b.dataset.h === '1'; for (const x of $('alt-v').children) x.setAttribute('aria-pressed', x === b); render(); };
$('alt-c').onclick = (e) => { const b = e.target.closest('[data-t]'); if (!b) return; open(b.dataset.k); sel = b.dataset.t; };
$('pl').onclick""")
R("const goHome = async () => { clear();","const goHome = async () => { clear(); rullet = false;")
R("if (!user) return; try { const j = await rpc('hjem', {});","if (user) await hentHjem(); };\nconst hentHjem = async () => { try { const j = await rpc('hjem', {});")
R("addEventListener('resize', () => {","addEventListener('resize', () => { if (side === 'hjem') { render(); return; }")
R("if (!document.hidden && side === 'plan' && !drag) refresh(); });","if (!document.hidden && side === 'plan' && !drag) refresh(); if (!document.hidden && side === 'hjem') hentHjem(); });")
R('.who{position:absolute;','.who{z-index:4;pointer-events:none;position:absolute;')
R('.who span{position:sticky;display:inline-block}','.who span{position:sticky;display:inline-block;background:var(--bg);padding-right:8px}')
R('.days b{top:4px}','.days b{top:4px}.days .t b{left:0;right:0;text-align:center;font-size:11.5px}')
# --- koder på e-post
R('id="r-ok">Lag bruker</button>','id="r-ok">Lag bruker</button><button type="button" class="b" id="r-g" hidden>Glemt passordet?</button>')
R('hverandre til møter.</p></form>',"""hverandre til møter.</p></form>
<form id="glemt" hidden><h2>Velg nytt passord</h2><label for="g-u">E-post</label><input id="g-u" type="email" maxlength="200" autocomplete="username" autocapitalize="none" spellcheck="false">
<div id="g-2" hidden><p style="margin-top:12px">Har e-posten en bruker, kommer det en kode dit nå. Sjekk søppelposten også.</p><label for="g-k">Kode, seks sifre</label><input id="g-k" class="kode6" inputmode="numeric" maxlength="7" autocomplete="one-time-code"><label for="g-p">Nytt passord</label><input id="g-p" type="password" maxlength="72" autocomplete="new-password"><p class="small" style="margin-top:4px">Minst 8 tegn. Du blir logget ut på andre enheter.</p></div>
<div class="row"><button class="b p" id="g-ok">Send kode</button><button type="button" class="b" id="g-ny" hidden>Send ny kode</button><button type="button" class="b" id="g-x">Tilbake</button></div><p id="g-e" class="err" role="alert" style="margin-top:8px"></p></form>""")
R('.velg{display:flex','.kode6{max-width:210px;font-size:26px;font-weight:700;letter-spacing:.2em}.velg{display:flex')
R('<section id="alt" hidden>','<section id="bek" class="band" style="background:var(--band)" hidden><form id="bek-f"><h2>Bekreft e-posten din</h2><p id="bek-t"></p><label for="bek-k">Kode, seks sifre</label><input id="bek-k" class="kode6" inputmode="numeric" maxlength="7" autocomplete="one-time-code"><div class="row"><button class="b p">Bekreft</button><button type="button" class="b" id="bek-n">Send ny kode</button></div><p id="bek-e" role="status" style="margin-top:8px"></p></form></section>\n<section id="alt" hidden>')
R('<p>E-post: <strong id="u-u" style="overflow-wrap:anywhere"></strong></p>','<label for="u-u">E-post</label><input id="u-u" type="email" maxlength="200" autocomplete="email" autocapitalize="none" spellcheck="false"><div class="row"><button type="button" class="b" id="u-eb">Bytt e-post</button></div>')
R("const rpc = async (fn, a) => {","""let klar = false;
const post = async (a) => { let j; try { const r = await fetch(URL_ + '/functions/v1/epost', a ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(a) } : {}); j = await r.json(); } catch { throw { kode: 'nett' }; } if (j.feil) throw { kode: j.feil }; return j; };
const rpc = async (fn, a) => {""")
R("mote_slettet: 'Møtet er slettet av noen andre.'","mote_slettet: 'Møtet er slettet av noen andre.', feil_kode: 'Koden er feil eller utløpt. Etter fem forsøk må du be om en ny.', epost_feilet: 'E-posten ble ikke sendt. Prøv igjen senere.', epost_full: 'Appen kan ikke sende flere e-poster i dag. Prøv igjen i morgen.', epost_av: 'Appen kan ikke sende e-post ennå.', alt_bekreftet: 'E-posten er allerede bekreftet.'")
R("$('alt').hidden = true;","$('alt').hidden = true; $('bek').hidden = side !== 'hjem' || !klar || user?.bekreftet !== false;")
R("user.email = j.email; $('u-u').textContent = j.email;","user.email = j.email; user.bekreftet = j.bekreftet; if (document.activeElement !== $('u-u')) $('u-u').value = j.email; $('bek-t').textContent = 'Bruk koden vi sender til ' + j.email + '. Er adressen feil, kan du bytte den under «Brukeren din».';")
R("$('r-i').hidden = x;","$('r-i').hidden = x; $('r-g').hidden = !x || !klar;")
R("ls.set('kjent', '1'); $('r-p').value = ''; note(''); route();","ls.set('kjent', '1'); $('r-p').value = ''; note(''); if (!inne && klar) sendBek(); route();")
R("$('inn-t').onclick =","""const glemt = (x) => { $('glemt').hidden = !x; $('reg').hidden = x; $('g-2').hidden = $('g-ny').hidden = true; $('g-ok').textContent = 'Send kode'; $('g-k').value = $('g-p').value = $('g-e').textContent = ''; if (x) { $('g-u').value = $('r-u').value.trim(); $('g-u').focus(); } };
$('r-g').onclick = () => glemt(true); $('g-x').onclick = () => glemt(false);
const gKode = async () => { const epost = $('g-u').value.trim(); if (!epost) { $('g-e').textContent = 'Skriv e-posten din.'; return; } $('g-ok').disabled = $('g-ny').disabled = true; $('g-e').textContent = ''; try { await post({ slag: 'passord', epost }); $('g-2').hidden = $('g-ny').hidden = false; $('g-ok').textContent = 'Lagre passordet'; $('g-k').value = ''; $('g-k').focus(); } catch (e) { $('g-e').textContent = msg(e); } $('g-ok').disabled = $('g-ny').disabled = false; };
$('g-ny').onclick = gKode; $('g-u').oninput = () => { if (!$('g-2').hidden) { $('g-2').hidden = $('g-ny').hidden = true; $('g-ok').textContent = 'Send kode'; } };
$('glemt').onsubmit = async (e) => { e.preventDefault(); if ($('g-2').hidden) return gKode(); const kode = $('g-k').value.replace(/\\s/g, ''), passord = $('g-p').value, er = kode.length !== 6 ? 'Koden er på seks sifre.' : passord.length < 8 ? FEIL.svakt_brukerpassord : ''; $('g-e').textContent = er; if (er) return; $('g-ok').disabled = true;
  try { user = null; user = await rpc('nytt_passord', { epost: $('g-u').value.trim(), kode, passord }); ls.set('bruker', JSON.stringify(user)); ls.set('kjent', '1'); glemt(false); note(''); route(); } catch (x) { $('g-e').textContent = msg(x); } $('g-ok').disabled = false; };
const sendBek = async () => { $('bek-k').value = ''; $('bek-e').textContent = 'Sender kode …'; try { await post({ slag: 'bekreft', token: user.token }); $('bek-e').textContent = 'Koden er sendt. Sjekk søppelposten også.'; } catch (e) { $('bek-e').textContent = msg(e); } };
$('bek-n').onclick = sendBek;
$('bek-f').onsubmit = async (e) => { e.preventDefault(); const kode = $('bek-k').value.replace(/\\s/g, ''); if (kode.length !== 6) { $('bek-e').textContent = 'Koden er på seks sifre.'; return; } try { await rpc('bekreft', { kode }); user.bekreftet = true; ls.set('bruker', JSON.stringify(user)); $('bek-k').value = $('bek-e').textContent = ''; render(); } catch (x) { $('bek-e').textContent = msg(x); } };
$('u-eb').onclick = async () => { const gammel = user.email; try { const j = await rpc('bytt_epost', { epost: $('u-u').value.trim() }); $('u-s').textContent = j.email === gammel ? 'Dette er e-posten du har nå.' : 'E-posten er byttet.'; if (j.email !== gammel && klar) sendBek(); await hentHjem(); } catch (e) { $('u-s').textContent = msg(e); } };
post().then((j) => { klar = j.klar; if (!klar) return; $('r-ph').textContent = 'Minst 8 tegn.'; $('r-g').hidden = !inne; render(); }, () => {});
$('inn-t').onclick =""")
R("til.map((y) => esc(y.name) + ' (' + esc(y.email) + ')')","til.map((y) => esc(y.name) + ' (' + esc(y.email) + (klar && !y.bekreftet ? ', ikke bekreftet' : '') + ')')")
R("$('hjem').onclick = goHome;","$('hjem').onclick = () => { note(''); goHome(); };")
R("const utlogget = async () => { user = null;","const utlogget = async () => { note(''); user = null;")
# --- frist per oppgave, samme CSV-format for grupper og én person
R("parse(text) {","parse(text, solo) {")
R("fd: col('ferdig') };","fd: col('ferdig'), due: col('frist', 'innleveringsfrist') };")
R("['person', I.who], ['dager', I.d]].filter((x) => x[1] < 0)","['person', I.who], ['dager', I.d]].filter((x) => x[1] < 0 && !(solo && (x[0] === 'person' || x[0] === 'dager')))")
R("want = [], done = [];","want = [], done = [], due = {};")
R("days = Number(g('d').replace(',', '.'));","days = solo && !g('d') ? 4 : Number(g('d').replace(',', '.')), hvem = solo ? 'Meg' : g('who');")
R("if (!g('who')) errs.push(L + 'person mangler.');","if (!hvem) errs.push(L + 'person mangler.'); if (g('due')) { const f = this.iso(g('due')); if (f) due[id] = isoS(f); else errs.push(L + 'fristen må skrives som 2027-02-12.'); }")
R("home[id] = g('who');","home[id] = hvem;"); R("(order[g('who')] = order[g('who')] || []).push(id);","(order[hvem] = order[hvem] || []).push(id);")
R("home, desc, dep, done, start,","home, desc, due, dep, done, start,")
R("'id;oppgave;person;dager;avhengig_av;beskrivelse', '1;Laster;Person 1;4;;Finn egenlast og nyttelast', '2;Geometri;Person 2;3;;Tegn oppriss med mål', '3;Stavkrefter;Person 1;5;1|2;Regn ut kreftene i fagverket'","'id;oppgave;person;dager;avhengig_av;beskrivelse;frist', '1;Laster;Person 1;4;;Finn egenlast og nyttelast;', '2;Geometri;Person 2;3;;Tegn oppriss med mål;', '3;Stavkrefter;Person 1;5;1|2;Regn ut kreftene i fagverket;' + (q.b || '2027-02-12')")
R("eller tomt.', '- dager er","eller tomt.', '- frist er en egen innleveringsfrist for oppgaven, skrevet som 2027-02-12. La den stå tom hvis oppgaven ikke har en.', '- dager er")
R(".replace('en gruppeoppgave', 'en oppgave jeg gjør alene')",".replace('en gruppeoppgave', 'én person. Det kan være én oppgave, eller flere innleveringer med hver sin frist')")
R("u.parse(t) :","u.parse(t, alene) :")
R("  const p = imp, tid = {}, at = []; for (const w in p.order) { let s = 0; for (const k of p.order[w]) { at.push([s, k]); s += p.dur[k]; } }\n  at.sort((a, b) => a[0] - b[0]);","""  // Tidligste frist først, men aldri før det oppgaven er avhengig av. En forutsetning arver fristen til det som venter på den
  const p = imp, tid = {}, at = [], ut = new Set(), ids = Object.keys(p.T), fr = {}, finn = (k) => (fr[k] ??= [p.due[k] || '9999', ...p.dep.filter((d) => d[0] === k).map((d) => finn(d[1]))].sort()[0]);
  while (at.length < ids.length) { const k = ids.filter((x) => !ut.has(x) && p.dep.every((d) => d[1] !== x || ut.has(d[0]))).sort((a, b) => p.done.includes(b) - p.done.includes(a) || (finn(a) < finn(b) ? -1 : finn(a) > finn(b) ? 1 : ids.indexOf(a) - ids.indexOf(b)))[0]; ut.add(k); at.push([0, k]); }
 """)
R("desc: (p.desc[k] || '').slice(0, 2000),","desc: (p.desc[k] || '').slice(0, 2000), due: p.due[k] || '',",2)
R("const date = (m, d) =>","const fristD = (t) => (t.due ? u.iso(t.due) : null), kort = (x) => x.getDate() + '. ' + MON[x.getMonth()];\nconst fristEtter = (m, t) => { const f = fristD(t); return f ? u.index(m.start, f) + (f.getDay() % 6 ? 1 : 0) : Infinity; };\nconst sent = (m) => Object.keys(m.L).filter((k) => !m.T[k].done && m.L[k].e > fristEtter(m, m.T[k]));\nconst blinfo = (t) => dg(t.days) + (t.due ? ', frist ' + kort(fristD(t)) : '');\nconst date = (m, d) =>")
R("el.children[1].textContent = dg(t.days) +","el.children[1].textContent = blinfo(t) +")
R("<small>${dg(t.days)}</small></button>`; }","<small>${blinfo(t)}</small></button>`; }")
R('<label for="e-desc">Beskrivelse</label>','<label for="e-due">Frist (valgfritt)</label><input id="e-due" data-e="due" type="date" value="${esc(t.due || \'\')}" style="max-width:220px"><label for="e-desc">Beskrivelse</label>')
R("<h2>Rekkefølge som ikke går opp</h2>","<h2>Det som ikke går opp</h2>")
R("html('clash', m.bad.length ? m.bad.map(","const sn = sent(m); html('clash', m.bad.length || sn.length ? sn.map((k) => `<p style=\"margin-bottom:6px\">${esc(m.T[k].title)} (${esc(m.name[m.T[k].who])}) blir ferdig ${fmt(m, m.L[k].e - 1)}, etter fristen ${kort(fristD(m.T[k]))}</p>`).join('') + m.bad.map(")
R("'<p>Alt kommer i riktig rekkefølge.</p>'","'<p>Alt kommer i riktig rekkefølge og innen fristene.</p>'")
R("avhengig_av;beskrivelse;ferdig', ...m.people","avhengig_av;beskrivelse;ferdig;frist', ...m.people")
R("t.done ? 'ja' : ''].join(';')","t.done ? 'ja' : '', t.due || ''].join(';')")
R("$('i-x').onclick = () => {","$('i-x').onclick = () => { if (alene) { const n = new Date(), f = (k) => isoS(new Date(n.getFullYear(), n.getMonth(), n.getDate() + k)); $('i-t').value = `#prosjekt;Innleveringer denne måneden\\n#start;${f(0)}\\nid;oppgave;dager;frist;beskrivelse\\n1;Øving 3 i statikk;2;${f(9)};Fagverk og snittkrefter\\n2;Labrapport i kjemi;4;${f(16)};Skriv ut fra målingene\\n3;Øving 4 i matte;2;${f(5)};Partielle deriverte\\n4;Prosjektnotat;3;${f(24)};Utkast til veileder`; read($('i-t').value); return; }")
R("<label for=\"i-f\">CSV-fil</label>","<p class=\"small\" id=\"i-h\" style=\"margin-top:8px\" hidden>Samme format som for grupper. Personene ignoreres, og oppgavene sorteres etter frist. Mangler antall dager, brukes fire.</p><label for=\"i-f\">CSV-fil</label>")
R("$('q-nb').hidden = $('b-g').hidden = x;","$('q-nb').hidden = $('b-g').hidden = x; $('i-h').hidden = !x;")
# --- prompten kopieres uten å vises
R('Kopier bestillingen til en chat med Claude','Kopier prompten til en chat med Claude')
a=s.index('<label for="q-t">'); b=s.index('<h2>Importer filen',a); b=s.rindex('</div>\n<div>',a,b)
s=s[:a]+"""<div class="prompt"><div><strong>Prompt for import</strong><span role="status" id="q-s"></span></div><button class="b p" id="q-c" type="button" aria-label="Kopier prompten" title="Kopier prompten"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path class="i1" d="M9 9h11v11H9zM5 15H4V4h11v1"/><path class="i2" d="M5 13l5 5L20 7"/></svg></button></div><textarea id="q-t" aria-label="Prompt for import" readonly hidden style="margin-top:10px"></textarea>"""+s[b:]
R('<style>#new{background','<style>.prompt{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:16px;padding:10px 10px 10px 14px;border:2px solid var(--ink);border-radius:var(--r);background:var(--bg)}.prompt strong,.prompt span{display:block}.prompt span{font-size:14px}.prompt .b{display:grid;place-items:center;width:48px;min-height:48px;padding:0;flex:none}.prompt .i2,.prompt .ok .i1{display:none}.prompt .ok .i2{display:inline}#new{background')
R("$('q-t').value = t; $('q-s').textContent = '';","$('q-t').value = t; $('q-t').hidden = true; $('q-c').classList.remove('ok'); $('q-s').textContent = alene ? 'Tilpasset én person og datoene over' : 'Tilpasset antall personer og datoene over';")
R("$('q-c').onclick = () => copy($('q-t').value, $('q-s'), $('q-t'));","$('q-c').onclick = async () => { const t = $('q-t').value; try { await navigator.clipboard.writeText(t); $('q-c').classList.add('ok'); $('q-s').textContent = 'Kopiert. Lim den inn i en chat med Claude.'; setTimeout(() => $('q-c').classList.remove('ok'), 2500); } catch { $('q-t').hidden = false; $('q-t').select(); $('q-s').textContent = 'Nettleseren tillot ikke kopiering. Kopier teksten under.'; } };")
exec(open('/home/claude/gp/web/del7.py').read())
exec(open('/home/claude/gp/web/del8.py').read())
exec(open('/home/claude/gp/web/del9.py').read())
exec(open('/home/claude/gp/web/del10.py').read())
exec(open('/home/claude/gp/web/del11.py').read())
exec(open('/home/claude/gp/web/del12.py').read())
exec(open('/home/claude/gp/web/del13.py').read())
exec(open('/home/claude/gp/web/del14.py').read())
exec(open('/home/claude/gp/web/del15.py').read())
exec(open('/home/claude/gp/web/del16.py').read())
exec(open('/home/claude/gp/web/del17.py').read())
exec(open('/home/claude/gp/web/del18.py').read())
exec(open('/home/claude/gp/web/del19.py').read())
exec(open('/home/claude/gp/web/del20.py').read())
exec(open('/home/claude/gp/web/del21.py').read())
exec(open('/home/claude/gp/web/del22.py').read())
exec(open('/home/claude/gp/web/del23.py').read())
exec(open('/home/claude/gp/web/del24.py').read())
exec(open('/home/claude/gp/web/del25.py').read())
exec(open('/home/claude/gp/web/del26.py').read())
exec(open('/home/claude/gp/web/del27.py').read())
exec(open('/home/claude/gp/web/del28.py').read())
exec(open('/home/claude/gp/web/del29.py').read())
exec(open('/home/claude/gp/web/del30.py').read())
exec(open('/home/claude/gp/web/del31.py').read())
exec(open('/home/claude/gp/web/del32.py').read())
exec(open('/home/claude/gp/web/del33.py').read())
exec(open('/home/claude/gp/web/del34.py').read())
exec(open('/home/claude/gp/web/del35.py').read())
exec(open('/home/claude/gp/web/del36.py').read())
exec(open('/home/claude/gp/web/del37.py').read())
exec(open('/home/claude/gp/web/del38.py').read())
exec(open('/home/claude/gp/web/del39.py').read())
exec(open('/home/claude/gp/web/del40.py').read())
exec(open('/home/claude/gp/web/del41.py').read())
exec(open('/home/claude/gp/web/del42.py').read())
exec(open('/home/claude/gp/web/del43.py').read())
exec(open('/home/claude/gp/web/del44.py').read())
exec(open('/home/claude/gp/web/del45.py').read())
exec(open('/home/claude/gp/web/del46.py').read())
exec(open('/home/claude/gp/web/del47.py').read())
exec(open('/home/claude/gp/web/del48.py').read())
exec(open('/home/claude/gp/web/del49.py').read())
exec(open('/home/claude/gp/web/del50.py').read())
exec(open('/home/claude/gp/web/del51.py').read())
exec(open('/home/claude/gp/web/del52.py').read())
exec(open('/home/claude/gp/web/del53.py').read())
exec(open('/home/claude/gp/web/del54.py').read())
exec(open('/home/claude/gp/web/del55.py').read())
exec(open('/home/claude/gp/web/del56.py').read())
exec(open('/home/claude/gp/web/del57.py').read())
exec(open('/home/claude/gp/web/del58.py').read())
exec(open('/home/claude/gp/web/del59.py').read())
# --- del i filer
a=s.rindex('<script>'); b=s.rindex('</script>'); js=s[a+8:b].strip()+'\n'
s=s[:a]+'<script src="app.js"></script>'+s[b+9:]
open('/home/claude/gp/web/index.html','w').write(s); open('/home/claude/gp/web/app.js','w').write(js)
