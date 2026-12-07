import os, json, urllib.request, sys
key = os.environ["ELEVENLABS_API_KEY"]
L = json.load(open("vo2/script.json"))
for i, (n, text) in enumerate(L["lines"]):
    prev = L["lines"][i-1][1] if i else ""
    nxt = L["lines"][i+1][1] if i+1 < len(L["lines"]) else ""
    body = {"text": text, "model_id": "eleven_multilingual_v2", "seed": 11, "previous_text": prev, "next_text": nxt,
            "voice_settings": {"stability":0.5,"similarity_boost":0.8,"style":0.2,"use_speaker_boost":True,"speed":0.9}}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/onwK4e9ZLuTAKqWW03F9?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    try: open(f"vo2/{n}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read()); print(n, "ok")
    except urllib.error.HTTPError as e: sys.exit(f"{n} HTTP {e.code} {e.read()[:200]!r}")
