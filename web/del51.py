# --- v24: møtesirkelen i nedre høyre hjørne av dagen, litt utenfor blokken. Lagene går mot venstre, inn i dagen
R("`left:${g.pad + q.i * g.D - 5}px;top:","`left:${g.pad + (q.i + 1) * g.D - 17}px;top:")
R("`left:${(q.i - a0) * P}%`","`left:calc(${(q.i - a0 + 1) * P}% - 23px)`")
i=s.rindex('</style>'); s=s[:i]+'\n:is(#alt-c,#alt-u) .dm.l2{box-shadow:-5px 0 0 -2px var(--flate),-5px 0 0 0 var(--acc)}:is(#alt-c,#alt-u) .dm.l3{box-shadow:-5px 0 0 -2px var(--flate),-5px 0 0 0 var(--acc),-10px 0 0 -2px var(--flate),-10px 0 0 0 var(--acc)}\n'+s[i:]
