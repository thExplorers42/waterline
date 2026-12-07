#!/bin/zsh
set -a; . ~/.config/azure-burst/foundry.env; set +a
FAM="the same family throughout: a South Asian mother in her thirties in a faded green cotton kurta, a father in his thirties in a grey t-shirt, and their eight-year-old daughter with a short braid and a yellow raincoat"
STYLE="cinematic photoreal film still, 35mm, shallow depth of field, low light at night, practical torch and street-lamp light, muted teal and warm sodium tones, natural skin, documentary realism, no text, no watermark"
gen() { curl -s "https://${AZURE_FOUNDRY_RESOURCE}.services.ai.azure.com/providers/blackforestlabs/v1/flux-2-pro?api-version=preview" -H "api-key: $AZURE_FOUNDRY_KEY" -H content-type:application/json \
  -d "$(python3 -c 'import json,sys; print(json.dumps({"model":"FLUX.2-pro","prompt":sys.argv[1],"width":1920,"height":1088}))' "$2")" | python3 -c 'import json,sys,base64; d=json.load(sys.stdin); open(sys.argv[1],"wb").write(base64.b64decode(d["data"][0]["b64_json"]))' v3/family/$1.png && echo $1 ok || echo $1 FAIL; }
gen f1 "Night, a narrow residential lane in a low-rise city, brown floodwater ankle-deep flowing along the street and over the doorstep of a small home. $FAM stand in the open doorway looking out at the water, the father holding a torch. $STYLE" &
gen f2 "Inside a small home at night, floodwater a hand's depth across the tiled floor. The mother from $FAM crouches at a low wooden shelf, lifting a soaked plastic folder of family documents from the bottom shelf, papers wet, torch light from the side, the daughter watching from behind. $STYLE" &
gen f3 "Inside a small home at night, $FAM sit together on the stairs above dark floodwater that covers the ground floor, the daughter leaning on her mother, the father holding a damp folder of papers, faces tired and quiet. $STYLE" &
wait
