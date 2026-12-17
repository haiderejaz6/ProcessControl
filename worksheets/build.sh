#!/bin/bash
# usage: build.sh ws10/PSE823_Worksheet_10_v3   (student paper + key, run from worksheets/)
d=$(dirname $1); b=$(basename $1); cd $d
for i in 1 2 3; do pdflatex -interaction=nonstopmode $b.tex >/dev/null 2>&1; pdflatex -interaction=nonstopmode -jobname=${b}_Key "\def\showkey{1}\input{$b}" >/dev/null 2>&1; done
