#!/bin/bash
# bash data.sh <python> <mappe med CFD>: masse -> aerodynamikk -> gassmiks -> tekster. Rekkefølgen er viktig: aero_sim.py skriver aero.json på nytt uten miks og tekster
set -e; cd "$(dirname "$0")"; (cd ../src; "$1" masse.py > /tmp/masse.log; "$1" aero_sim.py "$2"); for f in korp yf23 sr71; do node miks.js $f; done; node data_tekst.js
node -e "const A=require('./data/aero.json');for(const n in A)for(const y in A[n].tekster)if(!A[n].mikser||!A[n].mikser[y]||A[n].mikser[y].some(x=>!isFinite(x))||!isFinite(A[n].tekster[y].topp))throw n+' '+y+' mangler miks eller tall';console.log('aero.json er komplett')"
