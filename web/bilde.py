exec(open('rigg.py').read().replace("url+'app.js':('app.js','text/javascript')","url+'app.js':('app.js','text/javascript'),url+'en':('en/index.html','text/html'),url+'en/app.js':('en/app.js','text/javascript')").replace("    else: r.abort()","    elif u.endswith('.png'): r.fulfill(path=u.split('/')[-1])\n    else: r.abort()")+r'''
    p=ny(url+'#eksempel',viewport={'width':1240,'height':660}); p.wait_for_selector('#plan .bl'); w(p,900); p.add_style_tag(content='#hjem,#tools,.verk,#hj-b{display:none!important}'); w(p,200); p.screenshot(path='forside.png'); print(p.inner_text('#sum'))
    p=ny(url+'en#eksempel',viewport={'width':1240,'height':660}); p.wait_for_selector('#plan .bl'); w(p,900); p.add_style_tag(content='#hjem,#tools,.verk,#hj-b{display:none!important}'); w(p,200); p.screenshot(path='forside-en.png')
    for f,sti,m,v in(('d1',"",'light',(1280,900)),('d2',"",'dark',(1280,900)),('d3','#eksempel','dark',(1280,760)),('d4','','light',(390,844)),('d5','#eksempel','dark',(390,844))):
        q=ny(url+sti,viewport={'width':v[0],'height':v[1]},color_scheme=m); w(q,900); q.screenshot(path=f+'.png',full_page=True)
    print(errs)
node.kill()
''')
