# Setter sammen nettsiden: kilde/index.html og kilde/*.js i rekkefølge blir index.html og app.js
import glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('kilde/index.html').read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:120]); s = s.replace(a, b)
exec(compile(open('sider.py').read(), os.path.abspath('sider.py'), 'exec'), {**globals(), '__file__': os.path.abspath('sider.py'), 'R': R})
open('index.html', 'w').write(s)
open('app.js', 'w').write(''.join(open(f).read() for f in sorted(glob.glob('kilde/*.js'))))
