#!/bin/sh
# Applique le filigrane à une liste "chemin.mp4 @pseudo" (une par ligne) ; copies dans films/_livraison/<pseudo>/.
# Les originaux ne sont jamais modifiés ; une vidéo déjà filigranée est sautée.
while read -r IN H; do
  [ -z "$IN" ] && continue
  D="films/_livraison/${H#@}"; mkdir -p "$D"; OUT="$D/$(basename "${IN%.mp4}")_wm.mp4"
  [ -f "$OUT" ] && continue
  nice -n 19 sh SocialAI/tools/filigrane.sh "$IN" "$H" "$OUT" >/dev/null && echo "ok $OUT"
done
