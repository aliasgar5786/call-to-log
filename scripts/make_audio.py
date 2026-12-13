"""Speak each call with an open Piper voice, then make a radio-degraded copy.

python scripts/make_audio.py data/calls_dev.jsonl data/audio/dev VOICE_DIR
Writes <id>_clean.wav and <id>_radio.wav. Audio is not committed (voice licenses vary); this script regenerates it.
"""
import io
import json
import pathlib
import sys
import wave

import numpy as np
import soundfile as sf
from piper import PiperVoice

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from calltolog.radio import degrade  # noqa: E402

VOICES = ["en_US-amy-medium", "en_US-joe-medium", "en_US-ryan-medium", "en_US-lessac-medium"]

src, out, vdir = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
voices = {v: PiperVoice.load(str(vdir / f"{v}.onnx")) for v in VOICES}
rng = np.random.default_rng(5)
meta = []
for i, line in enumerate(open(src)):
    c = json.loads(line)
    vname = VOICES[i % len(VOICES)]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        voices[vname].synthesize_wav(c["text"], w)
    buf.seek(0)
    x, sr = sf.read(buf, dtype="float32")
    sf.write(out / f"{c['id']}_clean.wav", x, sr)
    snr = float(rng.uniform(4, 14))
    y, sr2 = degrade(x, sr, rng, snr)
    sf.write(out / f"{c['id']}_radio.wav", y, sr2)
    meta.append({"id": c["id"], "voice": vname, "snr_db": round(snr, 1), "seconds": round(len(x) / sr, 2)})
json.dump(meta, open(out / "audio_meta.json", "w"), indent=1)
print(len(meta), "calls,", round(sum(m["seconds"] for m in meta) / 60, 1), "minutes of speech")
