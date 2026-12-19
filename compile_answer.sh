#!/bin/bash
set -u
cd /root/workspace/math4 || exit 1
n="$1"; nn=$(printf '%02d' $((10#$n)))
mkdir -p out
cat > out/ans_standalone_$nn.tex <<EOF
\input{answers_preamble}
\begin{document}
\input{answers/ans$nn}
\end{document}
EOF
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out -jobname=ans$nn out/ans_standalone_$nn.tex > out/ans$nn.log 2>&1
st=$?
if [ $st -ne 0 ]; then echo "COMPILE_FAILED ans$nn"; grep -n -E '^!|l\.[0-9]+' out/ans$nn.log | tail -20; exit $st; fi
pages=$(pdfinfo out/ans$nn.pdf 2>/dev/null | awk '/^Pages:/{print $2}')
echo "ANS $nn PAGES=$pages"
