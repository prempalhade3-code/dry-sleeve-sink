#!/bin/bash
/Applications/Blender.app/Contents/MacOS/Blender -b --python "$1" -- "${@:2}" 2>&1 | grep --line-buffered -E "^(OUT|Traceback|[A-Za-z]*Error)|  File .*film/|rror:" | grep --line-buffered -v "INFO"
