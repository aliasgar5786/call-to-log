"""Transcribe radio clips with faster-whisper (local, CPU).

python -m calltolog.transcribe AUDIO_DIR OUT.jsonl --model small --kind radio [--prompt]
"""
import argparse
import json
import pathlib
import time

import soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly


def load16k(path):
    x, sr = sf.read(str(path), dtype='float32')
    if x.ndim > 1:
        x = x.mean(axis=1)
    return resample_poly(x, 16000, sr).astype('float32') if sr != 16000 else x

# Optional domain hint: words a control-center model would expect. Tested with and without in evals.
DOMAIN_PROMPT = ("Bus radio call to Bayline control. Route, bus number, inbound, outbound, EMS, police, "
                 "road call, change-off bus, detour, short-turn, correction, over.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_dir"); ap.add_argument("out")
    ap.add_argument("--model", default="small"); ap.add_argument("--kind", default="radio")
    ap.add_argument("--prompt", action="store_true")
    ap.add_argument("--places", help="place-list file; its names are added to the prompt (vocabulary hint)")
    a = ap.parse_args()
    prompt = DOMAIN_PROMPT if a.prompt else None
    if a.places:
        names = [l.strip() for l in open(a.places) if l.strip() and not l.startswith("#")]
        prompt = (prompt or "") + " Places: " + ", ".join(names) + "."
    model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=4)
    files = sorted(pathlib.Path(a.audio_dir).glob(f"*_{a.kind}.wav"))
    t0 = time.time(); n = 0
    with open(a.out, "w") as f:
        for p in files:
            segs, info = model.transcribe(load16k(p), language="en", beam_size=5, vad_filter=False,
                                          initial_prompt=prompt)
            text = " ".join(s.text.strip() for s in segs).strip()
            f.write(json.dumps({"id": p.name.split("_")[0], "text": text}) + "\n"); n += 1
    print(f"{n} clips in {time.time() - t0:.0f}s with {a.model}")


if __name__ == "__main__":
    main()
