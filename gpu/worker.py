# Runs on the rented GPU (Runpod serverless). A job is {files: {path: base64}, cmd: shell line, get: [globs], limit: seconds}; the answer has the end of the log and the files asked for (yielded in parts under 6 MB).
import runpod, subprocess, base64, os, glob, time
def job(ev):
    q = ev['input']; os.makedirs('/w', exist_ok=True); os.chdir('/w'); t = time.time()
    for p, b in (q.get('files') or {}).items(): os.makedirs(os.path.dirname('/w/' + p) or '/w', exist_ok=True); open('/w/' + p, 'wb').write(base64.b64decode(b))
    try: r = subprocess.run(['bash', '-c', q['cmd']], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=q.get('limit', 1500)); code, log = r.returncode, r.stdout
    except subprocess.TimeoutExpired as e: code, log = 'timeout', e.stdout or b''
    yield {'code': code, 'secs': round(time.time() - t, 1), 'log': log[-6000:].decode('utf8', 'replace')}
    for g in q.get('get') or []:
        for p in sorted(glob.glob(g, recursive=True)):
            if not os.path.isfile(p): continue
            n = os.path.getsize(p); f = open(p, 'rb'); k = 0
            while True:
                d = f.read(4_000_000)
                if not d and k: break
                yield {'path': p, 'part': k, 'size': n, 'data': base64.b64encode(d).decode()}; k += 1
runpod.serverless.start({'handler': job, 'return_aggregate_stream': False})
