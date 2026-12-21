cd "$(dirname "$0")"
i=0; for a in "0.5 0.17,0.03" "0 0.3,0.05"; do set -- $a; for nw in 50 200; do i=$((i+1)); ./gfmc geom=../geom/void_c1.txt init=../init/void_c1_z.state mu=$1 nw=$nw par=$2 steps=$((4000000/nw)) eq=400 seed=5$i out=../runs/s2_mu$1_nw$nw & done; wait; done
./gfmc geom=../geom/void_c1.txt init=../init/void_c1_z.state mu=1 nw=50 par=0,0 steps=2000 eq=100 seed=59 out=../runs/s2_mu1_nw50
