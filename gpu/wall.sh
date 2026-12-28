# the whole wind film, 12 pieces in three lanes (three cards); run again to fill gaps
cd "$(dirname "$0")/.."; N=$(python3 gpu/wfilm.py | head -1 | cut -d' ' -f1); K=12
lane(){ for j in "$@"; do a=$((N*j/K)); b=$((N*(j+1)/K)); m=$(python3 -c "import os;print(sum(not os.path.exists(f'out/wd/f/{n:05d}.jpg') for n in range($a,$b)))"); [ $m = 0 ] || I0=$((100+j)) bash gpu/wframes.sh f 100 36 $a-$b; done; }
lane 0 3 6 9 & lane 1 4 7 10 & lane 2 5 8 11 & wait; echo have $(ls out/wd/f/*.jpg | wc -l) of $N
