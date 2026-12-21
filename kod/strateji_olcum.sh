#!/bin/bash
# Tablo 2 ve Tablo 6 için strateji karşılaştırması (yalnız GCC).
set -u
cd "$(dirname "$0")" || exit 1
export OMP_PLACES=cores OMP_PROC_BIND=close
export BENCH_CSV=${BENCH_CSV:-../sonuc/olcumler.csv}
GIRDILER=${GIRDILER:-"G1-ffi G2-karisik G3-uzun"}
P_FIZ=$(lscpu -p=CORE,SOCKET | grep -v '^#' | sort -u | wc -l)
P_MANT=$(nproc)
PLER=$( { p=1; while [ $p -lt $P_FIZ ]; do echo $p; p=$((p*2)); done; echo $P_FIZ; echo $P_MANT; } | sort -n -u )
EK=""
derle() { make -B -s bls_paralel CC=gcc YONTEM="$1" SECENEK="$2 $EK" || exit 1; }
kos() {
    local sch=$1; shift
    for g in $GIRDILER; do
        ref=${g}_gcc_seri.csv
        [ -f $ref ] || { make -s $g.lcb && make -B -s bls_seri CC=gcc && OMP_NUM_THREADS=1 ./bls_seri -i $g.lcb -o $ref; }
        for p in "$@"; do
            echo "--- $g p=$p"
            OMP_SCHEDULE=$sch OMP_NUM_THREADS=$p ./bls_paralel -i $g.lcb -o /tmp/strateji.csv --ref $ref --olc
        done
    done
}
ONCE=$(wc -l < "$BENCH_CSV")
derle dis_static  "";              kos static     $PLER
derle dis_dinamik "";              kos dynamic,1  $PLER
derle ic_periyot  "-DZ2_ONLY=1";   kos dynamic,32 $PLER
derle dis_guided  "";              kos guided     $P_FIZ
derle dis_lpt     "-DLPT=1";       kos dynamic,1  $P_FIZ
derle z4_task_simdsiz "-DZ4=2 -DZ4_BLOK=512 -DI4=0"; kos static $P_FIZ
make -B -s bls_paralel CC=gcc
YENI=$(tail -n +$((ONCE + 1)) "$BENCH_CSV")
echo "===== OZET: $(echo "$YENI" | grep -c .) yeni satır, yanlış (dogru=0): $(echo "$YENI" | grep -c ',0,[^,]*,[^,]*$')"
