# Rented GPU from this container. python3 gpu/gpu.py up | down | status | balance | run 'CMD' [--put a,b/] [--get glob,glob] [--out DIR] [--limit S]
# The key is added by the network proxy, never in here. Workers switch off by themselves after IDLE seconds (scale to zero), credit is prepaid.
import sys, os, json, base64, time, urllib.request, urllib.error, glob, random
API, JOB, NAME, IDLE = 'https://api.runpod.io/v2', 'https://api.runpod.ai/v2', 'whatif-gpu', 45; HERE = os.path.dirname(os.path.abspath(__file__)); ID = HERE + '/../out/gpu_id'
def call(m, u, d=None, tries=6):
    for k in range(tries):
        try:
            r = urllib.request.Request(u, method=m, data=None if d is None else json.dumps(d).encode(), headers={'Content-Type': 'application/json', 'User-Agent': 'curl/8', 'Authorization': 'Bearer proxy-injected'}); b = urllib.request.urlopen(r, timeout=90).read(); return json.loads(b) if b else {}
        except urllib.error.HTTPError as e:
            if e.code == 429 or (e.code >= 500 and m == 'GET'): time.sleep(2 ** k + random.random()); continue
            raise SystemExit(f'{m} {u} {e.code} {e.read()[:900]}')
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if m != 'GET': raise      # a repeated POST could start a second paid job
            time.sleep(2 ** k)
    raise SystemExit('gave up ' + u)
VOL = HERE + '/../out/gpu_vol'; DC = 'EU-RO-1'      # shared 50 GB disk next to the GPUs (about 12 cents a day), mounted at /runpod-volume, linked as /w/v
def vol():
    if not os.path.exists(VOL): r = call('POST', API + '/network-volumes', dict(name='whatif', dataCenter=DC, size=50)); open(VOL, 'w').write(r['id'])
    return open(VOL).read().strip()
def eid(): return open(ID).read().strip()
def up(workers=3, pools=('ADA_24',)):
    w = base64.b64encode(open(HERE + '/worker.py', 'rb').read()).decode()
    sh = 'set -e; apt-get update -qq; apt-get install -y -qq libxrender1 libxi6 libxkbcommon0 libsm6 libxext6 libgl1 libegl1 libgomp1 libxfixes3 libxxf86vm1 ffmpeg >/dev/null; V=/runpod-volume; mkdir -p $V /w; ln -sfn $V /w/v; export PYTHONUSERBASE=$V/py WARP_CACHE_PATH=$V/warp NUMBA_CACHE_DIR=$V/numba; [ -f $V/py/ok2 ] || (flock 9; [ -f $V/py/ok2 ] || pip install -q --user --root-user-action=ignore runpod bpy==5.3.1 warp-lang numba scipy opencv-python-headless OpenEXR pillow mujoco && touch $V/py/ok2) 9>$V/lock; echo $WORKER | base64 -d > /worker.py; exec python -u /worker.py'
    r = call('POST', API + '/serverless', dict(name=f'{NAME}-{int(time.time())}', image='python:3.13-slim-bookworm', args="bash -c '" + sh + "'", env=dict(WORKER=w, NVIDIA_DRIVER_CAPABILITIES='all', NVIDIA_VISIBLE_DEVICES='all'), disk=30, mounts=dict(network=[dict(volumeId=vol())]), type='QUEUE', gpu=dict(pools=list(pools), count=1), workers=dict(min=0, max=workers, idleTimeout=IDLE), scaling=dict(type='QUEUE_DELAY', queueDelay=4), flashboot='FLASHBOOT', timeout=3600000))
    os.makedirs(os.path.dirname(ID), exist_ok=True); open(ID, 'w').write(r['id']); print('endpoint', r['id'])
def pack(put):
    F = {}
    for p in put:
        for q in ([p] if os.path.isfile(p) else [x for x in glob.glob(p + '/**', recursive=True) if os.path.isfile(x)] if os.path.isdir(p) else glob.glob(p)): F[os.path.relpath(q)] = base64.b64encode(open(q, 'rb').read()).decode()
    n = sum(map(len, F.values())); assert n < 9.5e6, f'job is {n / 1e6:.1f} MB, the limit is 10'; return F
def start(cmd, put=(), get=(), limit=1500): return call('POST', f'{JOB}/{eid()}/run', dict(input=dict(cmd=cmd, files=pack(put), get=list(get), limit=limit), policy=dict(executionTimeout=(limit + 300) * 1000)))['id']
def collect(j, out='.', quiet=False):
    n, res, w = 0, None, 1.
    while 1:
        r = call('GET', f'{JOB}/{eid()}/stream/{j}')
        for s in r.get('stream') or []:
            o = s['output']; w = 1.
            if 'code' in o: res = o; quiet or print(o['log'][-3000:], f"\n[code {o['code']}, {o['secs']} s]")
            else: p = os.path.join(out, o['path']); os.makedirs(os.path.dirname(p) or '.', exist_ok=True); open(p, 'wb' if o['part'] == 0 else 'ab').write(base64.b64decode(o['data'])); n += 1
        if r.get('status') in ('COMPLETED', 'FAILED', 'CANCELLED', 'TIMED_OUT') and not r.get('stream'):
            if r['status'] != 'COMPLETED': print(r['status'], str(call('GET', f'{JOB}/{eid()}/status/{j}'))[:1500])
            return res
        time.sleep(w); w = min(8., w * 1.4)
if __name__ == '__main__':
    A = sys.argv; opt = lambda k, d='': A[A.index(k) + 1] if k in A else d; L = lambda s: [x for x in s.split(',') if x]
    if A[1] == 'up': up(int(opt('--workers', '3')))
    elif A[1] == 'down': print(call('DELETE', f'{API}/serverless/{eid()}')); os.remove(ID)
    elif A[1] == 'status': print(call('GET', f'{JOB}/{eid()}/health')); print(str(call('GET', f'{API}/serverless/{eid()}/workers'))[:900])
    elif A[1] == 'balance': print(call('GET', API + '/billing/balance'))
    elif A[1] == 'run': j = start(A[2], L(opt('--put')), L(opt('--get')), int(opt('--limit', '1500'))); print('job', j, flush=True); collect(j, opt('--out', '.'))
