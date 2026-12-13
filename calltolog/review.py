"""Build a static review page: audio, transcript, and the draft entry with uncertain fields highlighted.

python -m calltolog.review CALLS.jsonl TRANSCRIPTS.jsonl PREDS.json AUDIO_DIR OUT.html
"""
import html
import json
import sys

from .schema import FIELDS

CSS = """body{font:14px system-ui,sans-serif;max-width:980px;margin:24px auto;color:#1b1b1b}
.call{border:1px solid #ccc;border-radius:8px;padding:12px 16px;margin:12px 0}
.t{color:#555;font-style:italic;margin:6px 0 10px} table{border-collapse:collapse}
td{padding:3px 10px;border-bottom:1px solid #eee} td.k{color:#666;width:110px}
.unc{background:#fff3c4;font-weight:600} .safety{color:#a00}
.btn{display:inline-block;border:1px solid #888;border-radius:6px;padding:3px 10px;margin-right:6px}"""


def page(calls, transcripts, preds, audio_dir):
    out = [f"<!doctype html><meta charset='utf-8'><title>Call-to-Log review</title><style>{CSS}</style>",
           "<h1>Call-to-Log review queue</h1><p>Yellow fields were flagged uncertain. Safety fields in red are "
           "always read before accepting.</p>"]
    for c in calls:
        i = c["id"]; p = preds.get(i, {}); unc = set(p.get("uncertain") or [])
        rows = "".join(
            f"<tr><td class='k{' safety' if f in ('injuries','police','ems') else ''}'>{f}</td>"
            f"<td class='{'unc' if f in unc else ''}' contenteditable='true'>{html.escape(str(p.get(f)))}</td></tr>"
            for f in FIELDS)
        out.append(f"<div class='call'><b>{i}</b> <audio controls src='{audio_dir}/{i}_radio.wav'></audio>"
                   f"<div class='t'>{html.escape(transcripts.get(i, ''))}</div><table>{rows}</table>"
                   f"<p><span class='btn'>Accept</span><span class='btn'>Reject</span></p></div>")
    return "\n".join(out)


if __name__ == "__main__":
    calls = [json.loads(l) for l in open(sys.argv[1])]
    tr = {json.loads(l)["id"]: json.loads(l)["text"] for l in open(sys.argv[2])}
    preds = json.load(open(sys.argv[3]))
    open(sys.argv[5], "w").write(page(calls, tr, preds, sys.argv[4]))
