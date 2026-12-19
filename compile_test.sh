#!/bin/bash
# Usage: bash compile_test.sh NN
set -u
cd /root/workspace/math4 || exit 1
n="$1"
mkdir -p out
cat > out/standalone_$n.tex <<EOF
\input{preamble_final}
\begin{document}
\input{tests/test$n}
\end{document}
EOF
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out -jobname=test$n out/standalone_$n.tex > out/test$n.log 2>&1
status=$?
if [ $status -ne 0 ]; then
  echo "COMPILE_FAILED $n";
  grep -n -E '^!|l\.[0-9]+' out/test$n.log | tail -20;
  exit $status
fi
pages=$(pdfinfo out/test$n.pdf 2>/dev/null | awk '/^Pages:/{print $2}')
echo "TEST $n PAGES=$pages"
grep -n -E 'Overfull \\hbox|Undefined control sequence' out/test$n.log | head -10
[ "$pages" = "4" ] || { echo "EXPECTED 4 PAGES"; exit 2; }