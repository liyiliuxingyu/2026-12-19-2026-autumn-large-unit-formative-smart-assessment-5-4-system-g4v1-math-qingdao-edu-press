import subprocess,re,os
main=open('main.tex',encoding='utf-8').read()
# insert probe before test21 input
probe=r'''\makeatletter
\typeout{PROBE size=\f@size; baselineskip=\the\baselineskip; parindent=\the\parindent; parskip=\the\parskip; hangindent=\the\hangindent; hangafter=\the\hangafter; baselinestretch=\baselinestretch}
\makeatother
'''
main2=main.replace(r'\input{tests/test21}', probe+r'\input{tests/test21}',1)
open('probe_main.tex','w',encoding='utf-8').write(main2)
r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory=out','probe_main.tex'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
log=open('out/probe_main.log',encoding='utf-8',errors='ignore').read()
for line in log.splitlines():
    if 'PROBE' in line: print(line)
# standalone test21 with probe
standalone=r'''\input{preamble_final}
\begin{document}
\makeatletter
\typeout{STANDALONE size=\f@size; baselineskip=\the\baselineskip; parindent=\the\parindent; parskip=\the\parskip; hangindent=\the\hangindent; hangafter=\the\hangafter; baselinestretch=\baselinestretch}
\makeatother
\input{tests/test21}
\end{document}
'''
open('probe_sa.tex','w',encoding='utf-8').write(standalone)
subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory=out','probe_sa.tex'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
log=open('out/probe_sa.log',encoding='utf-8',errors='ignore').read()
for line in log.splitlines():
    if 'STANDALONE' in line: print(line)
