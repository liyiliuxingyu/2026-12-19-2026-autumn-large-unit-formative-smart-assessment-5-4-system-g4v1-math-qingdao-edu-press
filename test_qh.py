import subprocess, re, os
base=open('preamble_final.tex',encoding='utf-8').read()

def build(qh, th, tag):
    lines=[]
    for line in base.splitlines():
        if line.startswith(r'\newcommand{\q}[2]') or line.startswith(r'\newcommand{\tq}[2]') or line.startswith(r'\newcommand{\scorebox}') or line.startswith(r'\newcommand{\tfbox}'):
            continue
        lines.append(line)
    s='\n'.join(lines)
    s=s.replace('[xshift=20.6mm,', '[xshift=19.3mm,')
    custom = r'''\newsavebox{\qmeasurebox}
\newlength{\qminheight}
\newlength{\tqminheight}
\setlength{\qminheight}{%smm}
\setlength{\tqminheight}{%smm}
\newcommand{\scorebox}{\llap{\raisebox{0.8ex}[0pt][0pt]{\tikz{\draw[line width=0.35pt] (0,0) rectangle (11.8mm,-9mm); \draw[dotted,line width=0.35pt] (5.9mm,0) -- (5.9mm,-9mm);}\hspace{4.2mm}}}}
\newcommand{\tfbox}{\llap{\raisebox{0.8ex}[0pt][0pt]{\tikz{\draw[line width=0.35pt] (0,0) rectangle (11.8mm,-5.6mm); \draw[line width=0.3pt] (5.9mm,0) -- (5.9mm,-5.6mm); \node[font=\fontsize{5.6}{5.6}\selectfont] at (2.95mm,-2.8mm) {对}; \node[font=\fontsize{5.6}{5.6}\selectfont] at (8.85mm,-2.8mm) {错};}\hspace{4.2mm}}}}
\newcommand{\q}[2]{\par\addvspace{1.0mm}\sbox{\qmeasurebox}{\parbox[t]{\linewidth}{\setlength{\parindent}{0pt}\noindent\hangindent=1.65em\hangafter=1\scorebox\textbf{#1}\ #2\par}}\noindent\usebox{\qmeasurebox}\par\dimen0=\dimexpr\qminheight-\ht\qmeasurebox-\dp\qmeasurebox\relax\ifdim\dimen0>0pt\vspace{\dimen0}\fi}
\newcommand{\tq}[2]{\par\addvspace{1.0mm}\sbox{\qmeasurebox}{\parbox[t]{\linewidth}{\setlength{\parindent}{0pt}\noindent\hangindent=1.65em\hangafter=1\tfbox\textbf{#1}\ #2\par}}\noindent\usebox{\qmeasurebox}\par\dimen0=\dimexpr\tqminheight-\ht\qmeasurebox-\dp\qmeasurebox\relax\ifdim\dimen0>0pt\vspace{\dimen0}\fi}''' % (qh, th)
    s=s.replace(r'\newcommand{\subq}', custom+'\n'+r'\newcommand{\subq}')
    open('preamble_exp.tex','w',encoding='utf-8').write(s)
    open('exp_test.tex','w',encoding='utf-8').write('\\input{preamble_exp}\n\\begin{document}\n\\input{tests/test16}\n\\end{document}\n')
    r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory=out','exp_test.tex'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    log=open('out/exp_test.log',encoding='utf-8',errors='ignore').read()
    m=re.search(r'Output written on .*?\((\d+) pages',log)
    return m.group(1) if m else 'ERR'

for qh in [8.5,9.0,9.3,9.6,9.9,10.2,10.5]:
    print(qh, build(qh, 4.5, 't'))
