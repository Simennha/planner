# --- dobbelttrykk på egen oppgave som er i gang: ferdig
R("el.onclick = () => { if (!skip) { sel = id; render(); } };","el.onclick = () => { if (skip) return; const n = performance.now(), dobbel = trykk.id === id && n - trykk.n < 450; trykk = dobbel ? {} : { id, n }; sel = id; if (dobbel && M.T[id]?.who === me && !M.T[id].done && M.first[me] === id) commit([setTask(id, { done: true })]); else render(); };")
R("let qfK = '',","let trykk = {}, qfK = '',")
R("' Dra fra prikken på","' Dobbelttrykk på oppgaven du er i gang med for å markere den som ferdig. Dra fra prikken på")
