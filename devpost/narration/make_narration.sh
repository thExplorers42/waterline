#!/usr/bin/env bash
# Regenerate narration wavs from lines.json with Azure AI Foundry gpt-4o-mini-tts.
#   ./make_narration.sh          all lines
#   ./make_narration.sh 07 12    only these line numbers
# After regenerating, run the duration/placement check printed at the end; if a line grew,
# move its film_start_s (and the next lines) in lines.json so no two lines overlap.
# The key is read from ~/.config/azure-burst/foundry.env and never printed.
set -euo pipefail
cd "$(dirname "$0")"
set -a; source ~/.config/azure-burst/foundry.env; set +a
voice=$(jq -r .voice lines.json)
instr=$(jq -r .instructions lines.json)
want=" ${*:-} "
jq -c '.lines[]' lines.json | while read -r row; do
  n=$(jq -r .n <<<"$row"); f=$(jq -r .file <<<"$row"); text=$(jq -r .text <<<"$row")
  [[ "$want" == "  " || "$want" == *" $n "* ]] || continue
  body=$(jq -n --arg t "$text" --arg v "$voice" --arg i "$instr" \
    '{model:"gpt-4o-mini-tts",voice:$v,input:$t,instructions:$i,response_format:"wav"}')
  code=$(curl -s -w '%{http_code}' -o "$f" "${AZURE_FOUNDRY_OPENAI_V1}audio/speech" \
    -H "api-key: $AZURE_FOUNDRY_KEY" -H content-type:application/json -d "$body")
  [[ "$code" == 200 ]] || { echo "line $n: HTTP $code (SPEND LOCK? check: burst guard)"; head -c 300 "$f"; exit 1; }
  echo "line $n -> $f"
done
python3 - <<'EOF'
import json, subprocess
d = json.load(open("lines.json"))
for l in d["lines"]:
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", l["file"]]).decode())
    l["duration_s"] = round(dur, 2); l["film_end_s"] = round(l["film_start_s"] + dur, 2)
for a, b in zip(d["lines"], d["lines"][1:]):
    if a["film_end_s"] > b["film_start_s"]:
        print("OVERLAP: line %s ends %.2f after line %s starts %.2f" % (a["n"], a["film_end_s"], b["n"], b["film_start_s"]))
d["total_narration_s"] = round(sum(l["duration_s"] for l in d["lines"]), 2)
json.dump(d, open("lines.json", "w"), indent=2, ensure_ascii=False)
print("total narration %.2f s" % d["total_narration_s"])
EOF
