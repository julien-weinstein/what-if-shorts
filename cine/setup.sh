#!/bin/bash
# One-time setup in a fresh container: compiler, Python packages, NASA-derived maps, renderer build.
set -e; cd "$(dirname "$0")"; mkdir -p tex build
command -v ispc >/dev/null || { apt-get update -qq || true; apt-get install -y ispc; }
python3 -c "import cv2, scipy, PIL" 2>/dev/null || pip install opencv-python-headless scipy pillow
if [ ! -f tex/stars.raw ]; then T=$(mktemp -d); (cd "$T" && npm pack three-globe@2.45.7 globe.gl@2.46.2 >/dev/null 2>&1 && mkdir tg gg && tar xzf three-globe-*.tgz -C tg && tar xzf globe.gl-*.tgz -C gg); python3 mktex.py "$T"; rm -rf "$T"; fi
if [ ! -f tex/planets.raw ]; then T=$(mktemp -d); chmod 755 "$T"; (cd "$T" && apt-get download stellarium-data && dpkg-deb --fsys-tarfile stellarium-data*.deb | tar x --wildcards './usr/share/stellarium/textures/*'); python3 mkplanets.py "$T/usr/share/stellarium/textures"; rm -rf "$T"; fi
bash build.sh
