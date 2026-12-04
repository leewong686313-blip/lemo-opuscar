#!/bin/sh
# Filigrane anti-vol : le pseudo du compte, semi-transparent, qui se balade lentement.
# Usage : sh SocialAI/tools/filigrane.sh <entree.mp4> <@pseudo> [sortie.mp4]
# Ne touche jamais l'original : la sortie par défaut est <entree>_wm.mp4.
set -e
IN="$1"; HANDLE="$2"; OUT="${3:-${IN%.mp4}_wm.mp4}"
[ -f "$IN" ] && [ -n "$HANDLE" ] || { echo "usage: $0 entree.mp4 @pseudo [sortie.mp4]"; exit 1; }
[ "$IN" = "$OUT" ] && { echo "refus : la sortie écraserait l'original"; exit 1; }
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
# Trajectoire lente (Lissajous, périodes ~23 s et ~31 s) qui parcourt tout le cadre
# en restant dans les marges ; opacité 30 %, petite ombre pour rester lisible sur fond clair.
ffmpeg -nostdin -v error -y -i "$IN" -vf "drawtext=fontfile=$FONT:text='$HANDLE':fontsize=46:fontcolor=white@0.30:shadowcolor=black@0.18:shadowx=2:shadowy=2:x='(w-tw)/2+(w-tw-80)/2*sin(2*PI*t/23)':y='(h-th)/2+(h-th-260)/2*sin(2*PI*t/31+1.3)'" \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT.part.mp4" && mv "$OUT.part.mp4" "$OUT"
echo "$OUT"
