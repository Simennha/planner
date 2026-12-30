# --- v25: én angreliste på startsiden, også for det som gjøres i panelet, og uansett hvor markøren står
R("hist.push(ops.map(([p]) => [p, D[p] || null])); apply(ops);","{ const h = ops.map(([p]) => [p, D[p] || null]); hist.push(h); if (pan() && !hva) huskHj(h, pid); } apply(ops);")
R("toast(''); const h = hist.pop(); if (h) { apply(h);","toast(''); const h = hist.pop(); { const i = hjH.findIndex((f) => f.h === h); if (h && i >= 0) hjH.splice(i, 1); } if (h) { apply(h);")
R("const hjH = []; const angre =","""const hjH = [], huskHj = (h, kode) => { const f = () => { if (pan() && pid === kode) { const i = hist.indexOf(h); if (i >= 0) hist.splice(i, 1); apply(h); render(); save(h); return; } iKo('lagre', { kode, endringer: tilRad(h) }).then(() => { if (side === 'hjem') hentHjem(); }, (e) => note('Endringen ble ikke lagret. ' + msg(e))); }; f.h = h; hjH.push(f); hjH.splice(0, hjH.length - 30); };
// Bare når noe er skrevet i feltet og ikke lagret, skal Ctrl + Z angre selve teksten
const f0 = new WeakMap(), iFelt = (t) => /INPUT|TEXTAREA/.test(t.tagName) && !/checkbox|radio/.test(t.type) && t.value !== (f0.get(t) ?? ''); for (const x of ['focusin', 'change']) addEventListener(x, (e) => { if ('value' in e.target) f0.set(e.target, e.target.value); }, true);
const angre =""")
R("endringer: ops.map(([p, d]) => (p === 'plan' ? { c: 'plan', data: d } : { c: p.split('/')[0], id: p.slice(p.indexOf('/') + 1), data: d })) })","endringer: tilRad(ops) })")
R("const save = (ops) => {","const tilRad = (ops) => ops.map(([p, d]) => (p === 'plan' ? { c: 'plan', data: d } : { c: p.split('/')[0], id: p.slice(p.indexOf('/') + 1), data: d }));\nconst save = (ops) => {")
i=s.index("addEventListener('keydown', (e) => { if (side !== 'hjem' || under || pan()"); j=s.index('\n',i)
s=s[:i]+"addEventListener('keydown', (e) => { if (side !== 'hjem' || under || e.defaultPrevented || !hjH.length || !(e.ctrlKey || e.metaKey) || e.shiftKey || e.key.toLowerCase() !== 'z' || iFelt(e.target)) return; e.preventDefault(); const f = hjH.pop(); toast('Angret.'); f(); });"+s[j:]
R(" else if (!felt && (e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z' && hist.length) { e.preventDefault(); undo(); } });"," });")
R("else if (felt) return; else if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z') { if (hist.length) { e.preventDefault(); undo(); } }","else if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === 'z') { if (hist.length && !iFelt(e.target) && !e.target.closest?.('.th')) { e.preventDefault(); undo(); } } else if (felt) return;")
# Å åpne en ferdig oppgave igjen kan også angres
R("kryssHj = async (kode, id, gj, paa) =>","kryssHj = async (kode, id, gj, paa, stille) =>")
R("if (paa) angre(fer ? `«${t.title}» er ferdig.` : 'Krysset av.', () => kryssHj(kode, id, gj, false));","if (!stille) angre(!paa ? `«${t.title}» er åpnet igjen.` : fer ? `«${t.title}» er ferdig.` : 'Krysset av.', () => kryssHj(kode, id, gj, !paa, true));")
