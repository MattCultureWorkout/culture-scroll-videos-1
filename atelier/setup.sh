#!/bin/bash
# Installe l'atelier vidéo Culture Workout (environ 3 à 5 minutes).
# Le code reste dans le dépôt (lien /home/claude/atelier) ; chaque film a son dossier /home/claude/films/<slug>.
set -e
ATELIER="$(cd "$(dirname "$0")" && pwd)"
ln -sfn "$ATELIER" /home/claude/atelier
mkdir -p /home/claude/films /home/claude/dl /home/claude/npmw
for d in "$ATELIER"/films/*/; do
  slug=$(basename "$d"); mkdir -p /home/claude/films/$slug/src /home/claude/films/$slug/vo
  cp -n "$d"* /home/claude/films/$slug/ 2>/dev/null || true
done

# Paquets système : synthé orchestral (soundfont General MIDI)
apt-get install -y -q fluidsynth fluid-soundfont-gm >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q fluidsynth fluid-soundfont-gm >/dev/null 2>&1)

# Python : voix Azure (SDK Speech), ancienne voix Piper (essais), MIDI, géométrie des cartes
pip install --break-system-packages -q azure-cognitiveservices-speech piper-tts onnx mido shapely 2>&1 | grep -v -i warn || true

# Ancienne voix « Tom » (EXCLUE au registre : sert seulement aux essais de minutage)
if [ ! -f /home/claude/dl/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx ]; then
  curl -sL -o /home/claude/dl/tom.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-fr_FR-tom-medium.tar.bz2
  tar xjf /home/claude/dl/tom.tar.bz2 -C /home/claude/dl
fi

# Polices et fonds de carte (npm)
cd /home/claude/npmw
[ -f package.json ] || npm init -y >/dev/null
# versions figées : les empreintes des polices et des fonds de carte sont enregistrées dans la bibliothèque
npm install --silent world-atlas@2.0.2 topojson-client@3.1.0 @fontsource/cinzel@5.3.0 @fontsource/cormorant-garamond@5.3.0
cp "$ATELIER/conv.js" . && node conv.js

python3 "$ATELIER/biblio.py" verifier || echo "ATTENTION : registre à revoir (voir ci-dessus)"
echo "Atelier prêt : code dans /home/claude/atelier, films dans /home/claude/films/<slug>"
