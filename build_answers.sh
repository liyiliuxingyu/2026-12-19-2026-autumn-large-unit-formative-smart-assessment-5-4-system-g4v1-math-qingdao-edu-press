#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out deliverable
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out answers_main.tex > out/answers_main.log 2>&1
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out answers_main.tex > out/answers_main.log 2>&1
cp out/answers_main.pdf deliverable/四年级上册数学_参考答案与解析.pdf
cp out/answers_main.pdf /sdcard/Download/DSH-Go/四年级上册数学_参考答案与解析.pdf
echo DONE
