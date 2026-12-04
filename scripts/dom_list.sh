#!/bin/sh
# Точный список слайдов (как в браузере): sh scripts/dom_list.sh ОТ ДО   (нужен запущенный сервер на 8765 и agent-browser)
# Запускать из корня проекта. Номера считает сам app.js, поэтому учитываются extra, moves, after, mosaic.
FROM=${1:-1}; TO=${2:-20}
agent-browser open "http://127.0.0.1:8765/?x=$(date +%s)#1" >/dev/null 2>&1
agent-browser reload >/dev/null 2>&1; sleep 2
agent-browser eval "[...document.querySelectorAll('.slide')].slice($FROM-1,$TO).map((s,i)=>($FROM+i)+': '+s.className+' '+((s.querySelector('img')||{}).src||'').replace(/.*photos\//,'')).join('\n')"
