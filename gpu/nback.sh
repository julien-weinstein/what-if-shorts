# extra lanes for nall.sh, working back from the end of the film: bash gpu/nback.sh LANES
cd "$(dirname "$0")/.."; L=${1:-5}; N=$(python3 gpu/nfilm.py | head -1 | cut -d' ' -f1); K=$(( (N + 79) / 80 ))
lane(){ for ((j=K-1-$1; j>=0; j-=L)); do a=$((80*j)); b=$((80*j+80 < N ? 80*j+80 : N)); m=$(python3 -c "import os;print(sum(not os.path.exists(f'out/nd/f/{n:05d}.jpg') for n in range($a,$b)))"); [ $m = 0 ] || pgrep -f "/w/f$((100+j)) " > /dev/null || I0=$((100+j)) VN=300 bash gpu/nframes.sh f 66 12 $a-$b > /dev/null; done; }
for ((k=0; k<L; k++)); do lane $k & done; wait; echo back lanes done, have $(ls out/nd/f/*.jpg | wc -l) of $N
