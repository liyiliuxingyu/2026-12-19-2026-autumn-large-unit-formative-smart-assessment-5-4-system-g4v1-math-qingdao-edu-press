s=open('preamble_final.tex',encoding='utf-8').read()
lines=s.splitlines()
out=[]
for line in lines:
    if line.startswith(r'\newcommand{\q}[2]') or line.startswith(r'\newcommand{\tq}[2]'):
        continue
    out.append(line)
s='\n'.join(out)
insert = r'''\newsavebox{\qmeasurebox}
\newlength{\qminheight}
\newlength{\tqminheight}
\setlength{\qminheight}{12mm}
\setlength{\tqminheight}{6mm}
\newcommand{\q}[2]{\par\addvspace{1.0mm}\sbox{\qmeasurebox}{\parbox[t]{\linewidth}{\setlength{\parindent}{0pt}\noindent\hangindent=1.65em\hangafter=1\scorebox\textbf{#1}\ #2\par}}\noindent\usebox{\qmeasurebox}\par\dimen0=\dimexpr\qminheight-\ht\qmeasurebox-\dp\qmeasurebox\relax\ifdim\dimen0>0pt\vspace{\dimen0}\fi}
\newcommand{\tq}[2]{\par\addvspace{1.0mm}\sbox{\qmeasurebox}{\parbox[t]{\linewidth}{\setlength{\parindent}{0pt}\noindent\hangindent=1.65em\hangafter=1\tfbox\textbf{#1}\ #2\par}}\noindent\usebox{\qmeasurebox}\par\dimen0=\dimexpr\tqminheight-\ht\qmeasurebox-\dp\qmeasurebox\relax\ifdim\dimen0>0pt\vspace{\dimen0}\fi}'''
s=s.replace(r'\newcommand{\subq}', insert+'\n'+r'\newcommand{\subq}')
open('preamble_exp.tex','w',encoding='utf-8').write(s)
print('written',len(s), 'q' in s)
