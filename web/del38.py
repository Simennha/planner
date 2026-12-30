# --- v14: gi tilbake det man har tatt; bare gruppelederen kan ta fra deg det du har fått
R("const setTask = (id, ch) => ['tasks/' + id, ch ? { ...task(id), ...ch,","const hjemme = (t, w) => (w === me ? t.home || t.who : w);\nconst setTask = (id, ch) => ['tasks/' + id, ch ? { ...task(id), ...ch, ...(task(id) ? {} : { av: me }), ...(ch.who && task(id) && ch.who !== task(id).who ? { home: hjemme(task(id), ch.who) } : {}),")
R("${used.length ? `<p style=\"margin-top:10px\">Trengs til ${names(used)}.</p>` : ''}<div class=\"row\">${B('del', 'Slett oppgaven')}</div>`;","${used.length ? `<p style=\"margin-top:10px\">Trengs til ${names(used)}.</p>` : ''}${owner || solo || t.av === me ? `<div class=\"row\">${B('del', 'Slett oppgaven')}</div>` : ''}`;")
R("i === list.length - 1)}</div>${ansv}\n","i === list.length - 1)}${t.home && t.home !== me && m.name[t.home] ? B('back', 'Gi tilbake til ' + esc(m.name[t.home])) : ''}</div>${ansv}\n")
R("else if (a === 'take') commit(","else if (a === 'back') commit([setTask(sel, { who: task(sel).home, pos: lastPos(task(sel).home) })]); else if (a === 'take') commit(")
R("bare_egne: 'Du kan bare endre dine egne oppgaver.',","bare_egne: 'Du kan bare endre dine egne oppgaver.', ikke_slette: 'Bare gruppelederen kan slette oppgaver du har fått.',")
R("Bare gruppelederen kan flytte oppgaver mellom andre.","Bare gruppelederen kan gi oppgaver til andre.")
R("title: t, days: n, who: me, home: me,","title: t, days: n, who: me, home: me, av: me,")
R('<input id="fr-t" maxlength="40" autocomplete="off"><div class="row"><button class="b">Legg til fravær</button><span class="err" id="fr-e" role="alert"></span></div>','<div class="lenke"><input id="fr-t" maxlength="40" autocomplete="off" style="min-width:0"><button class="b" style="flex:none">Legg til fravær</button></div><p class="err" id="fr-e" role="alert" style="margin-top:6px"></p>')
i=s.rindex('</style>'); s=s[:i]+"@media(max-width:699px){#tools #ny-k{flex:1 0 auto}}\n"+s[i:]
