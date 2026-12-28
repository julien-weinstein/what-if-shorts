# start, middle and end of film shots: bash gpu/bshots.sh TAG "shot shot .." [PCT] [SPP] -> out/bl/s_TAG.jpg
cd "$(dirname "$0")/.."; t=$1; L=$(python3 - "$2" <<'P'
import sys; sys.path.insert(0,'gpu'); sys.argv=[sys.argv[0],sys.argv[1]]; import bfilm as B
o=[]; 
for i,s in enumerate(B.S):
    if s[0] in sys.argv[1].split(): a=round(B.T0[s[0]]*30); n=round(s[3]*30); o+=[a,a+n//4,a+n//2,a+n-1]
print(','.join(map(str,o)))
P
); P=gpu/smash.py,gpu/dust.py,gpu/bsim.py,gpu/bview.py,gpu/bfilm.py,gpu/sheet.py,blender/bkit.py,out/dem/everest.npz,out/dem/wide.npz
timeout 900 python3 gpu/gpu.py run "export GPU=1; rm -rf s_$t; python gpu/bfilm.py /w/v/bl /w/s_$t $L ${3:-35} ${4:-32} 2>&1 | grep 'Error\|line'; python gpu/sheet.py s_$t s_$t.jpg 4 640" --put $P --get s_$t.jpg --out out/bl --limit 900 > out/bl/s_$t.log 2>&1; grep -v "WARN\|^ *$" out/bl/s_$t.log | cut -c1-200
