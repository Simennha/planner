# --- innlogging uten hjelpetekster
R('<p class="small" style="margin-top:4px">Det gruppa kaller deg. Navnet kobler deg til riktig rad i et prosjekt.</p>','')
s=re.sub(r'<p class="small" id="r-ph"[^>]*>.*?</p>','',s,count=1); s=re.sub(r'<p class="small" id="r-i"[^>]*>.*?</p>','',s,count=1)
R("$('r-nb').hidden = $('r-ph').hidden = $('r-i').hidden = x;","$('r-nb').hidden = x;")
R(" $('r-ph').textContent = 'Minst 8 tegn.';","")
assert "r-ph" not in s and "'r-i'" not in s and '"r-i"' not in s
