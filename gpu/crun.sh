# all rides of the roller coaster, four at a time on this machine:  bash gpu/crun.sh "KMH SECONDS SLOW X0" ...      -> out/cs/rKMH
cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1; mkdir -p out/cs; printf '%s\n' "$@" | xargs -P ${NP:-4} -L 1 sh -c 'rm -rf out/cs/r$0; python3 gpu/coaster_sim.py $0 out/cs/r$0 $1 $2 $3 $4 > out/cs/r$0.log 2>&1'
