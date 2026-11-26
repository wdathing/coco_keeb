#!/bin/bash
# Build a JLCPCB ordering package from a KiCad board.
# usage: scripts/make_fab.sh <board.kicad_pcb> <out_dir> <zip_name> [sch]
# Produces <out_dir>/gerbers/*, <out_dir>/<zip_name>.zip, <out_dir>/bom.csv (if sch given),
# and <out_dir>/drc.rpt. Fails if DRC reports any error.
# EXTRA_LAYERS=User.1,User.2 adds drawing layers (e.g. flex stiffeners) to the Gerbers.
set -euo pipefail
pcb=$1; out=$2; zipname=$3; sch=${4:-}
rm -rf "$out/gerbers"; mkdir -p "$out/gerbers"
kicad-cli pcb drc --refill-zones --save-board --severity-error --exit-code-violations -o "$out/drc.rpt" "$pcb" \
  || { echo "DRC errors - see $out/drc.rpt"; exit 1; }
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts${EXTRA_LAYERS:+,$EXTRA_LAYERS} \
  --subtract-soldermask --use-drill-file-origin -o "$out/gerbers/" "$pcb" >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th --drill-origin plot \
  --excellon-units mm -o "$out/gerbers/" "$pcb" >/dev/null
( cd "$out/gerbers" && rm -f "../$zipname.zip" && zip -q "../$zipname.zip" * )
if [ -n "$sch" ]; then
  kicad-cli sch export bom --fields 'Reference,Value,Footprint,${QUANTITY}' --labels 'Reference,Value,Footprint,Qty' \
    --group-by 'Value,Footprint' --ref-range-delimiter '-' -o "$out/bom.csv" "$sch" >/dev/null
fi
echo "OK: $out/$zipname.zip"; unzip -l "$out/$zipname.zip" | tail -n +4 | head -n -2 | awk '{print "  "$4}'
