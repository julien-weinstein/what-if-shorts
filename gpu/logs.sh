# last log lines of every running GPU worker: bash gpu/logs.sh
cd "$(dirname "$0")/.."; for w in $(python3 -c "
import sys; sys.path.insert(0,'gpu'); import gpu
[print(w['id']) for w in gpu.call('GET',f'{gpu.API}/serverless/{gpu.eid()}/workers')['workers'] if w['status']=='RUNNING']"); do (curl -sS -m 9 -N "https://api.runpod.io/v2/serverless/$(cat out/gpu_id)/workers/$w/logs" > out/log_$w 2>/dev/null; echo "== $w"; tail -n 14 out/log_$w | cut -c1-260) & done; wait
