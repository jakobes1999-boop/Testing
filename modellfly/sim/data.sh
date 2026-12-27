#!/bin/bash
# bash data.sh <python> <mappe med CFD>: masse -> aerodynamikk -> gassmiks -> tekster. Rekkefølgen er viktig: aero_sim.py skriver aero.json på nytt uten miks og tekster
set -e; cd "$(dirname "$0")"; (cd ../src; "$1" masse.py > /tmp/masse.log; "$1" aero_sim.py "$2"; "$1" jet20.py data "$2"); for f in korp yf23 sr71 sr71j yf23j; do node miks.js $f; done; node data_tekst.js
node -e "const A=require('./data/aero.json');for(const n in A)for(const y in A[n].tekster)if(!A[n].mikser||!A[n].mikser[y]||A[n].mikser[y].some(x=>!isFinite(x))||!A[n].neser||!A[n].neser[y]||A[n].neser[y].some(x=>!isFinite(x))||(n.endsWith('j')&&!A[n].farter[y].every((x,i,L)=>!i||x>L[i-1]))||!isFinite(A[n].tekster[y].topp))throw n+' '+y+' mangler miks eller tall';console.log('aero.json er komplett')"
