"""Image -> 3D GLB with the public TRELLIS Space (MIT), for ONE prop.
Written fresh for this project; the approach follows the asset-pipeline notes (FLUX concept -> TRELLIS).
Usage: python trellis_one.py <name>   reads out/<name>.png, writes out/<name>.glb and out/<name>.json.
The Hugging Face token is read from the HF CLI cache and never printed. Log every run in hf-quota-ledger.md first."""
import json, pathlib, shutil, sys, time
from gradio_client import Client, handle_file

OUT = pathlib.Path(__file__).resolve().parent / "out"
SPACE = "trellis-community/TRELLIS"


def attempt(fn, label, tries=5):
    for k in range(tries):
        try:
            return fn()
        except Exception as error:
            message = str(error)
            if "quota" in message.lower():
                raise SystemExit(f"{label}: quota exhausted, use the procedural fallback")
            print(f"{label}: {message[:160]} (retry {k + 1})", flush=True)
            time.sleep(30 * (k + 1))
    raise SystemExit(f"{label}: failed")


name = sys.argv[1]
png, glb = OUT / f"{name}.png", OUT / f"{name}.glb"
token = (pathlib.Path.home() / ".cache/huggingface/token").read_text().strip()
client = attempt(lambda: Client(SPACE, token=token, verbose=False, httpx_kwargs={"timeout": 900}), "connect")
attempt(lambda: client.predict(api_name="/start_session"), "session")
result = attempt(lambda: client.predict(image=handle_file(str(png)), multiimages=[], seed=1,
                                        ss_guidance_strength=7.5, ss_sampling_steps=12,
                                        slat_guidance_strength=3.0, slat_sampling_steps=12,
                                        multiimage_algo="stochastic", mesh_simplify=0.95, texture_size=1024,
                                        api_name="/generate_and_extract_glb"), "generate")
source = result[1] if isinstance(result[1], str) else result[1].get("path")
shutil.copy(source, glb)
(OUT / f"{name}.json").write_text(json.dumps({
    "concept": f"{name}.png from Azure AI Foundry FLUX.2-pro (prompt in {name}.prompt.txt)",
    "mesh_model": f"TRELLIS (MIT) via {SPACE}", "generated": time.strftime("%Y-%m-%d %H:%M")}, indent=2))
print("saved", glb, glb.stat().st_size // 1024, "KB", flush=True)
