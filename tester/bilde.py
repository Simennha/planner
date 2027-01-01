# Forsidebildene, lyse og mørke, på norsk og engelsk. Kjøres når tidslinjen har endret utseende: python3 bilde.py
exec(open('../tester/rigg.py').read().replace("url+'app.js':('app.js','text/javascript')","url+'app.js':('app.js','text/javascript'),url+'en':('en/index.html','text/html'),url+'en/app.js':('en/app.js','text/javascript')").replace("    else: r.abort()","""    elif '/skrift/' in u: r.fulfill(body=open('skrift/'+u.split('/')[-1],'rb').read(),content_type='font/woff2')
    elif 'fonts.googleapis' in u: r.fulfill(body=''.join(f"@font-face{{font-family:'{n}';font-weight:{v};src:url(https://fonts.gstatic.com/{k}-latin-{v}-normal.woff2)}}" for n,k,v in(('Barlow','barlow',400),('Barlow','barlow',500),('Barlow','barlow',600),('Barlow','barlow',700),('Barlow Semi Condensed','barlow-semi-condensed',600))),content_type='text/css')
    elif 'gstatic' in u: r.fulfill(body=open('/tmp/lf/b/'+u.split('/')[-1],'rb').read(),content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    elif u.endswith('.png'): r.fulfill(path=u.split('/')[-1])
    else: r.abort()""")+r"""
    for sp,x in(('',''),('en','-en')):
        for m,y in(('light',''),('dark','-mork')):
            p=ny(url+sp+'#eksempel',viewport={'width':1240,'height':660},color_scheme=m,device_scale_factor=2); p.wait_for_selector('#plan .bl'); p.evaluate('document.fonts.ready'); w(p,900); p.add_style_tag(content='#hjem,#tools,.verk,#hj-b{display:none!important}'); w(p,300); p.screenshot(path=f'forside{x}{y}.png')
    for f,sti,m,v in(('d1',"",'light',(1920,950)),('d2',"",'dark',(1920,950)),('d3','','dark',(1300,760)),('d4','','light',(390,844)),('d5','en','dark',(1440,800))):
        q=ny(url+sti,viewport={'width':v[0],'height':v[1]},color_scheme=m); w(q,1200); q.screenshot(path='/tmp/'+f+'.png',full_page=f=='d4'); print(f,q.evaluate('[document.documentElement.scrollHeight,innerHeight,document.documentElement.scrollWidth,innerWidth]'))
    q=b.new_page(); 
    for f,n in(('ikon-192',192),('ikon-512',512),('apple-touch-icon',180)):
        q.set_viewport_size({'width':n,'height':n}); q.set_content(f'<body style="margin:0;background:#f7fafc;display:grid;place-items:center;height:{n}px"><svg viewBox="0 0 96 96" width="{n*.68}" height="{n*.68}"><path fill="#3d63b3" d="M4 18h52v28H4z"/><path fill="#2a7f55" d="M40 50h52v28H40z"/></svg>'); q.screenshot(path=f+'.png')
    print(errs)
node.kill()
""")
