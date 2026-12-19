#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out deliverable
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out questions_stripped_main.tex > out/questions_stripped_main.log 2>&1
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out questions_answers_main.tex > out/questions_answers_main.log 2>&1
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out questions_answers_main.tex > out/questions_answers_main.log 2>&1
xelatex -interaction=nonstopmode -halt-on-error -output-directory=out questions_answers_main.tex > out/questions_answers_main.log 2>&1
cp out/questions_answers_main.pdf deliverable/四年级上册数学_题目与参考答案及解析.pdf
cp out/questions_answers_main.pdf /sdcard/Download/DSH-Go/四年级上册数学_题目与参考答案及解析.pdf
echo DONE
