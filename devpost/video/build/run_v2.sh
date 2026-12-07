#!/bin/zsh
cd "${0:A:h}"
OUTD=${1:-burst-out/v2a}
CMD='python3 -m pip install -q --break-system-packages pillow numpy scipy soundfile pyloudnorm 2>&1 | tail -2; cd $IN/stage2 && python3 make_plan2.py 2>&1 | tail -8 && cp plan.json captions.srt placement.json $OUT/ && python3 render.py $IN/stage2 $OUT 2>&1 | tail -30; rm -rf $OUT/ov $OUT/base $OUT/base.mp4; for t in 2 5.5 11 16.5 22 70 123 131 140 123 133 139 146 147.4 149.5 150.4 152 154.6 156 160 165.5; do ffmpeg -v error -ss $t -i $OUT/final.mp4 -frames:v 1 $OUT/k_$t.png; done; ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/final.mp4; ffmpeg -i $OUT/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"'
for i in {1..120}; do
  out=$(burst run -s d16 -t 40 -i stage2 -o $OUTD -- "$CMD" 2>&1 | tee ${OUTD:t}.log)
  if echo "$out" | grep -q "already running (max"; then sleep 15; continue; fi
  echo "$out" | tail -25; exit 0
done
