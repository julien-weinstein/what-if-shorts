# the whole tornado film in pieces of 80 frames on three cards: bash gpu/nall.sh [PCT SPP]   ; run again to fill gaps -> out/nd/f/*.jpg
cd "$(dirname "$0")/.."; N=$(python3 gpu/nfilm.py | head -1 | cut -d' ' -f1); K=$(( (N + 79) / 80 )); mkdir -p out/nd/f
lane(){ for ((j=$1; j<K; j+=3)); do a=$((80*j)); b=$((80*j+80 < N ? 80*j+80 : N)); m=$(python3 -c "import os;print(sum(not os.path.exists(f'out/nd/f/{n:05d}.jpg') for n in range($a,$b)))"); [ $m = 0 ] || I0=$((100+j)) VN=300 bash gpu/nframes.sh f ${1_:-66} ${2_:-12} $a-$b > /dev/null; done; }
lane 0 & lane 1 & lane 2 & wait; echo have $(ls out/nd/f/*.jpg | wc -l) of $N; [ $(ls out/nd/f/*.jpg | wc -l) = $N ] && touch out/nd/DONE
