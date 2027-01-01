import sys, json, os
import numpy as np, soundfile as sf
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from speech import Kokoro   # says years, money, acronyms and names as people do
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel import config as scenes_config, text_of, who_of

EP = json.load(open(sys.argv[1]))
WORK = os.environ.get("WORK", "/tmp/wisewords_work"); os.makedirs(os.path.join(WORK, "wav"), exist_ok=True)
M = os.path.expanduser("~/.cache/kokoro")
speed = float(EP.get("speed", 0.84))
# Marco's voice comes from the episode; family voices (free Kokoro voices, American or British accent) from
# wisewords/host/scenes.json, overridable per episode with "cast": {"wife": "<voice id>", ...}.
voices = dict((scenes_config() or {}).get("voices", {}))
voices["marco"] = EP.get("voice", voices.get("marco", "am_onyx"))
voices.update(EP.get("cast", {}))
k = Kokoro(os.path.join(M, "kokoro.onnx"), os.path.join(M, "voices.bin"))
out = []
for si, seg in enumerate(EP["segments"]):
    for li, line in enumerate(seg["lines"]):
        who = who_of(line); v = voices.get(who, voices["marco"])
        lang = "en-gb" if v.startswith("b") else "en-us"
        a, sr = k.create(text_of(line), voice=v, speed=speed if who == "marco" else max(speed, 0.92), lang=lang)
        idx = np.where(np.abs(a) > 0.01)[0]
        a = a[max(idx[0] - 600, 0): idx[-1] + 1200]
        p = os.path.join(WORK, "wav", f"{si}_{li}.wav")
        sf.write(p, a, sr)
        out.append({"seg": si, "line": li, "who": who, "path": p, "dur": len(a) / sr, "sr": sr})
json.dump(out, open(os.path.join(WORK, "lines.json"), "w"), indent=1)
print("total speech", round(sum(o["dur"] for o in out), 2), "s in", len(out), "lines")
