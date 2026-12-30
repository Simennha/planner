# --- v21: ferdige oppgaver er grå. Grønt betyr bare framdrift i det som er i gang
R("--done:#dcdee3;","--done:#dcdee3;--fer:#c6cad2;--fer-t:#3a3f49;",s.count("--done:#dcdee3;"))
R("--done:#3b404b","--fer:#4b515d;--fer-t:#d5d9e1;--done:#3b404b",s.count("--done:#3b404b"))
i=s.rindex('</style>'); s=s[:i]+'\n.k-done{background:var(--fer);color:var(--fer-t)}\n'+s[i:]
