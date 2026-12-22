#!/bin/bash
# preview: pv.sh <newdir> <scale> frame...
d=film/$1;mkdir -p $d;s=$2;shift 2
for f in "$@";do film/bl.sh film/shots.py $f $((f+1)) 1 $s $d;done 2>&1 | grep -vE "setup|^OUT [0-9]+ [0-9.]+$"
film/venv/bin/python film/sheet.py film/test/s.png 500 $d/*.png
