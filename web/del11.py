# --- bli med på én linje, solo uten møter, invitere fra solo, klokkeslett
i0=s.index('<form id="bli"'); i1=s.index('</form>',i0)
s=s[:i0]+'''<form id="bli" style="margin-top:20px" hidden><div class="blil"><div><label for="k-inn">Prosjekt-id</label><input id="k-inn" maxlength="5" autocomplete="off" autocapitalize="characters" spellcheck="false"></div><div><label for="k-p">Passord</label><input id="k-p" type="password" maxlength="200" autocomplete="off"></div><button class="b p" id="k-ok">Bli med</button></div><p class="err" id="k-e" role="alert" style="margin-top:6px"></p>'''+s[i1:]
R('#k-inn{max-width:210px;font-size:26px;font-weight:700;letter-spacing:.2em;text-transform:uppercase}','.blil{display:grid;grid-template-columns:112px minmax(0,1fr) auto;gap:8px;align-items:end;max-width:560px}.blil label{margin-top:0}.blil .b{padding:0 13px}#k-inn{font-weight:700;letter-spacing:.12em;text-transform:uppercase}tid-felt{display:grid;grid-template-columns:minmax(0,1fr) 78px;gap:8px}')
R('<section id="fin" class="band"','<section id="omg" class="band" style="background:var(--band)" hidden><form id="omg-f"><h2>Gjøre om til gruppeprosjekt?</h2><label for="omg-p">Passord for prosjektet</label><div class="lenke" style="max-width:460px"><input id="omg-p" maxlength="200" autocomplete="off" autocapitalize="none" spellcheck="false"><button class="b p">Gjør om</button><button type="button" class="b" id="omg-x">Avbryt</button></div><p class="err" id="omg-e" role="alert" style="margin-top:6px"></p></form></section>\n<section id="fin" class="band"')
R("['mote', 'Møter'], ...(solo || gjest ? [] : [['gru', 'Gruppa']])","...(solo ? [] : [['mote', 'Møter']]), ...(solo || gjest ? [] : [['gru', 'Gruppa']])")
R("$('kode').hidden = !kanInv;","$('kode').hidden = !p || gjest; $('omg').hidden = !omg || !solo;")
R("alleNytt = false, lenke = null,","alleNytt = false, omg = false, lenke = null,"); R("alleNytt = false; lenke = null; bliA","alleNytt = false; omg = false; lenke = null; bliA")
R("$('kode').onclick = (e) => { if (!e.target.dataset.c) return; fane = 'gru';","const visInv = () => { fane = 'gru';")
R("if (!lenke) hentLenke(false); };","if (!lenke) hentLenke(false); };\n$('kode').onclick = (e) => { if (!e.target.dataset.c) return; if (!solo) { visInv(); return; } omg = true; render(); $('omg-p').focus(); };\n$('omg-x').onclick = () => { omg = false; $('omg-e').textContent = $('omg-p').value = ''; render(); };\n$('omg-f').onsubmit = async (e) => { e.preventDefault(); const passord = $('omg-p').value; $('omg-e').textContent = passord ? '' : 'Skriv et passord.'; if (!passord) return; try { await rpc('sett_passord', { kode: pid, passord }); omg = false; $('omg-p').value = ''; $('omg-p').blur(); await load(); visInv(); } catch (x) { $('omg-e').textContent = msg(x); } };")
# solo: deling skjer via Inviter
a=s.index('<label for="p-pw">${solo'); b=s.index('<div class="row" style="margin-top:22px">',a)
s=s[:a]+"${solo ? '' : '<label for=\"p-pw\">Nytt passord</label><div class=\"lenke\"><input id=\"p-pw\" maxlength=\"200\" autocomplete=\"off\" autocapitalize=\"none\" spellcheck=\"false\"><button type=\"button\" class=\"b\" id=\"p-pwb\" data-x=\"pw\">Bytt</button></div><p class=\"small\" style=\"margin-top:4px\">De som alt er med, beholder tilgangen. Gjestelenken slutter å virke for nye.</p>'}"+s[b:]
R("lenke = null; const delt = solo; note(delt ? 'Prosjektet er delt. Trykk «Inviter» øverst for å få med de andre.' : 'Passordet er byttet.');","lenke = null; note('Passordet er byttet.');")
# dato og klokkeslett
s,n=re.subn(r'<input ((?:[^>`]|\$\{[^}]*\})*?)type="datetime-local"((?:[^>`]|\$\{[^}]*\})*?)>',r'<tid-felt \1\2></tid-felt>',s); assert n==2,n
R("const u = new U();","""// Dato og klokkeslett sammen. value er åååå-mm-ddTtt:mm, eller tom til begge er fylt ut
customElements.define('tid-felt', class extends HTMLElement {
  static formAssociated = true;
  connectedCallback() {
    if (this.d) return; this.innerHTML = '<dato-felt></dato-felt><input inputmode="numeric" maxlength="5" placeholder="tt:mm" autocomplete="off" aria-label="Klokkeslett, timer og minutter">'; [this.d, this.k] = this.children; this.value = this.getAttribute('value') || '';
    const si = () => { if (this.value) this.dispatchEvent(new Event('change', { bubbles: true })); };
    this.d.addEventListener('change', (e) => { e.stopPropagation(); si(); });
    this.k.oninput = (e) => { e.stopPropagation(); if (e.inputType === 'insertText' && /^\\d\\d$/.test(this.k.value)) this.k.value += ':'; else if (/:[.: ]/.test(this.k.value)) this.k.value = this.k.value.replace(/:[.: ]+/g, ':'); this.k.removeAttribute('aria-invalid'); };
    this.k.onchange = (e) => { e.stopPropagation(); const t = this.kl; if (t) this.k.value = t; else if (this.k.value) this.k.setAttribute('aria-invalid', 'true'); si(); };
    this.addEventListener('click', (e) => { if (e.target === this) this.d.focus(); });
  }
  get kl() { const k = /^(\\d{1,2})(?:\\D?(\\d\\d))?$/.exec(this.k ? this.k.value.trim() : ''); return k && +k[1] < 24 && +(k[2] || 0) < 60 ? String(k[1]).padStart(2, '0') + ':' + (k[2] || '00') : ''; }
  get value() { const d = this.d?.value, t = this.kl; return d && t ? d + 'T' + t : ''; }
  set value(v) { if (!this.d) return; const [d, t] = (v || '').split('T'); this.d.value = d; this.k.value = (t || '').slice(0, 5); }
  formResetCallback() { this.value = this.getAttribute('value') || ''; }
});
const u = new U();""")
R("input[aria-invalid","input[aria-invalid") if False else None
R("dato-felt{display:block;position:relative}","input[aria-invalid=true]{border-color:var(--err);color:var(--err)}dato-felt{display:block;position:relative}")
