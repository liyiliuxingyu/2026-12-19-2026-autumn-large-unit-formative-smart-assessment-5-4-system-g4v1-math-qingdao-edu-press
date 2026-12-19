#!/bin/bash
# 重新编译整本书（需要 TeX Live + xelatex + pdfunite）
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out deliverable
for f in cover front main guide; do
  xelatex -interaction=nonstopmode -halt-on-error -output-directory=out "$f.tex" > "out/$f.log" 2>&1
done
pdfunite out/cover.pdf out/front.pdf out/main.pdf out/guide.pdf out/stage_combined.pdf
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out spread.tex > out/spread.log 2>&1
cp out/spread.pdf deliverable/四年级上册数学_矢量重排_A4跨页.pdf
cp out/main.pdf deliverable/四年级上册数学_矢量重排_A5测试卷.pdf
which pdfseparate >/dev/null 2>&1 && pdfseparate -f 2 -l 2 out/cover.pdf out/cover_front.pdf && pdfseparate -f 1 -l 1 out/cover.pdf out/cover_back.pdf
if [ -f out/cover_front.pdf ] && [ -f out/cover_back.pdf ]; then
  pdfunite out/cover_front.pdf out/front.pdf out/main.pdf out/guide.pdf out/cover_back.pdf deliverable/四年级上册数学_矢量重排_A5整书.pdf || true
fi
echo DONE
