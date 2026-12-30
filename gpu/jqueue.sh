# final simulations, three lines of work at a time: plane, then town, air and dust
cd /home/user/what-if-shorts; one(){ python3 gpu/bigjet.py $1 $2 > out/jj/$1.log 2>&1 && python3 gpu/jland.py $1 $3 > out/jj/${1}L.log 2>&1; echo "$1 $?" >> out/jj/queue.txt; }
rm -f out/jj/queue.txt; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
(one k1 .42 3) & (one k3 .42 6) & (one k30 .4 45; one k100 .4 160; one k300 .4 650; one k1000 .4 1700; one k10 .4 13) & wait; echo ALL >> out/jj/queue.txt
