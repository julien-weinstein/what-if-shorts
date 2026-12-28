"""Realistic sound recordings made by ElevenLabs' sound-effects model, cached in out/sfx (costs plan credits; only new sounds are paid for).
   python3 cine/sfxgen.py NAME SECONDS "description"      -> out/sfx/NAME.mp3"""
import sys, json, os, urllib.request, urllib.error
def gen(name, s, text, infl=.45):
    p = f'out/sfx/{name}.mp3'
    if os.path.exists(p): return p
    q = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', data=json.dumps(dict(text=text, duration_seconds=float(s), prompt_influence=infl)).encode(), headers={'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    try: r = urllib.request.urlopen(q, timeout=200)
    except urllib.error.HTTPError as e: raise SystemExit(f'{name}: {e.code} {e.read()[:400]}')
    open(p, 'wb').write(r.read()); print(name, os.path.getsize(p), 'credits', r.headers.get('character-cost')); return p
if __name__ == '__main__': gen(sys.argv[1], sys.argv[2], sys.argv[3])
