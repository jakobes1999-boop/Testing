# Prøvekjører viftedelene i PrusaSlicer: sh slic_vifte.sh <mappe>. Skriver tid, vekt og varsler
H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p $1; cd $1
kj(){ n=$1; lag=$2; veg=$3; fyll=$4; shift 4; rm -f $n.gcode; prusa-slicer -g --load $H/stl/print/innstillinger_PETG.ini --filament-type PETG --temperature 240 --first-layer-temperature 240 --bed-temperature 75 --first-layer-bed-temperature 75 --layer-height $lag --first-layer-height 0.2 --perimeters $veg --fill-pattern rectilinear --fill-density $fyll "$@" -o $n.gcode $H/stl/vifte_v2/$n.stl > $n.log 2>&1
 echo "$n: $(grep -E "filament used \[g\]|estimated printing time \(normal" $n.gcode | sed "s/.*= //" | tr "\n" " ") $(grep -iE "warn|error|empty|float|long bridg" $n.log | grep -v Calcul | head -3 | tr "\n" ";")"; }
kj rotor 0.1 4 100% --support-material --support-material-threshold 40 --support-material-buildplate-only --support-material-style snug --support-material-spacing 1.2 --support-material-contact-distance 0.12 --brim-width 2 --external-perimeter-speed 20 --perimeter-speed 25 &
kj hus 0.15 2 100% --external-perimeter-speed 25 & kj nesekon 0.1 3 100% --brim-width 3 & kj halekon 0.15 2 100% --brim-width 3 &
kj munning 0.2 2 15% & kj stativ 0.28 2 15% & wait
