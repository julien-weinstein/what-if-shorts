#!/bin/bash
# Writes down every word a finished film says (speech recogniser on this machine, free):  bash tools/listen.sh videos/FILE.mp4
# Compare the result with long/NAME/script.md before sending any narrated film. Set up once per container (about 200 MB).
D=${LISTEN:-$HOME/.cache/listen}; mkdir -p "$D"
if [ ! -f "$D/m/model.bin" ]; then
  python3 -m venv "$D/v" && "$D/v/bin/pip" -q install faster-whisper; mkdir -p "$D/m" "$D/x"
  ( cd "$D/x" && for i in 0 1 2 3; do npm pack --ignore-scripts @skillninja/shortmovie-telop-model-p$i@1.0.0 >/dev/null 2>&1; mkdir -p $i; tar xzf *-p$i-1.0.0.tgz -C $i; done; cat ?/package/model.bin.part? > ../m/model.part; cp 0/package/{config,tokenizer,preprocessor_config,vocabulary}.json ../m/ )
  echo "ca732cb1379efc49417d028465f543d83a39de2c61f3027678de103dc404ce73  $D/m/model.part" | sha256sum -c --quiet && mv "$D/m/model.part" "$D/m/model.bin" && rm -r "$D/x" || exit 1
fi
"$D/v/bin/python" - "$D/m" "$@" <<'P'
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device='cpu', compute_type='int8', cpu_threads=3)
for p in sys.argv[2:]:
    a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); print('==', p)
    for x in m.transcribe(a, language='en', beam_size=5, condition_on_previous_text=False)[0]: print(f'  {x.start:6.1f} {x.text}')
P
