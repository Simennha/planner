# Setter sammen nettsiden: kilde/index.html og kilde/*.js i rekkefølge blir index.html og app.js
import glob, hashlib, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('kilde/index.html').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:120]); s = s.replace(a, b)
exec(compile(open('sider.py').read(), os.path.abspath('sider.py'), 'exec'), {**globals(), '__file__': os.path.abspath('sider.py'), 'R': R})
js = ''.join(open(f).read() for f in sorted(glob.glob('kilde/*.js')))
open('app.js', 'w').write(js)
# Merket i adressen gjør at en ny side aldri kjører med et gammelt skript fra hurtiglageret
R('src="app.js"', 'src="app.js?v=' + hashlib.sha256(js.encode()).hexdigest()[:10] + '"')
open('index.html', 'w').write(s)
