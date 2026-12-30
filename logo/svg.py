import sys; sys.argv=['x']; exec(open('/home/claude/gp/logo/lag.py').read().split("if __name__")[0])
import re
v=a('currentColor','B','G','','1'); v=re.sub(r' style="[^"]*"','',v).replace(' height="1"',' class="logo"').replace('fill="B"','class="lo1"').replace('fill="G"','class="lo2"')
open('/home/claude/gp/logo/logo.svg.txt','w').write(v)
