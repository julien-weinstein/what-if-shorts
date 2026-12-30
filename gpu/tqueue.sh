cd /home/user/what-if-shorts; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
for s in t200 t828 t3k t10k; do { [ -f out/jj/$s/s/0500.npz ] || python3 gpu/topple.py $s > out/jj/$s.log 2>&1; } && python3 gpu/jland.py $s > out/jj/${s}L.log 2>&1; echo "$s $?" >> out/jj/tq.txt; done
