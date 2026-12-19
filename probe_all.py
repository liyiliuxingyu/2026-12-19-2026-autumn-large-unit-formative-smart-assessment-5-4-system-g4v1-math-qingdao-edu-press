import re
s=open('main.tex',encoding='utf-8').read()
def repl(m):
    n=int(m.group(1))
    return f"\\makeatletter\\typeout{{PROBE{n} size=\\f@size; baselineskip=\\the\\baselineskip}}\\makeatother\n"+m.group(0)
s2=re.sub(r'\\input\{tests/test(\d\d)\}', repl, s)
open('probe_all.tex','w',encoding='utf-8').write(s2)
