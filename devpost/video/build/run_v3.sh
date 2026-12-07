#!/bin/zsh
cd "${0:A:h}"
OUTD=${1:-burst-out/v2a}
CMD='python3 -m pip install -q --break-system-packages pillow numpy scipy soundfile pyloudnorm 2>&1 | tail -2; cd $IN/stage3 && python3 make_plan2.py 2>&1 | tail -8 && cp plan.json captions.srt placement.json $OUT/ && python3 render.py $IN/stage3 $OUT 2>&1 | tail -30; rm -rf $OUT/ov $OUT/base $OUT/base.mp4; for t in 1.5 5 9.5 12 16.5 122 131 139 145.6 148 150.6 153 156 166; do ffmpeg -v error -ss $t -i $OUT/final.mp4 -frames:v 1 $OUT/k_$t.png; done; ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/final.mp4; ffmpeg -i $OUT/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"'
for i in {1..120}; do
  out=$(burst run -s d16 -t 40 -i stage3 -o $OUTD -- "$CMD" 2>&1 | tee ${OUTD:t}.log)
  if echo "$out" | grep -q "already running (max"; then sleep 15; continue; fi
  echo "$out" | tail -25; exit 0
done
