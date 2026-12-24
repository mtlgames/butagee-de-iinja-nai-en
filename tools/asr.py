"""asr.py: transcribe the radio's voice clips (tools/radio.py) with faster-whisper on the GPU, resumable.

    python -X utf8 tools/asr.py [--model large-v3] [--limit N]   # work/radio/*.wav, work/radio/asr.jsonl

CUDA DLLs: `pip install --target work/cuda nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`, or CUDA_DLLS=<folder that holds
nvidia/>. One JSON line per clip: voice (hex), seconds, segments [start, end, text, avg_logprob, no_speech_prob] and the
words' times. A draft: names and wordplay need correcting before translation.
"""
import argparse
import glob
import json
import os
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

import radio

OUT = Path(__file__).resolve().parents[1] / "work" / "radio"
PROMPT = "ブタのレース、豚券、競豚場、ナリタブー、フジキントン、サクラ、マヤノピッグ、ブータリアン、ラジオ。"
HZ, WINDOW = 16000, 29.0  # Whisper hears 30 s at a time


def pcm(v):
    with wave.open(str(OUT / f"v{v:04x}.wav")) as w:  # not the path: the installed PyAV can't open it
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def pieces(a):
    """Cut a clip into parts of at most WINDOW seconds, at the quietest moment of each part's last 8 s."""
    out, pos, step = [], 0, HZ // 10
    while len(a) - pos > WINDOW * HZ:
        lo, hi = pos + int((WINDOW - 8) * HZ), pos + int(WINDOW * HZ)
        cut = min(range(lo, hi - step, step), key=lambda i: float(np.abs(a[i:i + step]).mean()))
        out.append((pos, cut))
        pos = cut
    return out + [(pos, len(a))]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--all", action="store_true", help="after the radio and the race commentary, every other voice")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--batch", type=int, default=8)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    r = radio.Radio()
    order = list(dict.fromkeys(v for p in range(1, 0x7A) for v in r.voices(p)))  # programme order
    order += [v for v in radio.race_voices() if v not in order]
    if args.all:
        order += sorted(set(range(1, (0x80090532 - radio.REMAP) // 2)) - set(order))
    log = OUT / "asr.jsonl"
    done = {json.loads(line)["voice"] for line in log.read_text("utf-8").splitlines()} if log.exists() else set()
    todo = [v for v in order if f"{v:04x}" not in done][:args.limit]

    def extract(v):
        path = OUT / f"v{v:04x}.wav"
        if not path.exists():
            part = path.with_suffix(".part.wav")
            radio.wav(r.sectors(v), part)
            part.replace(path)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(extract, todo))
    print(f"{len(todo)} clips extracted", flush=True)

    for d in glob.glob(os.path.join(os.environ.get("CUDA_DLLS", "work/cuda"), "nvidia/*/bin")):
        os.environ["PATH"] = os.path.abspath(d) + os.pathsep + os.environ["PATH"]  # ctranslate2 loads them by name
    from faster_whisper import BatchedInferencePipeline, WhisperModel
    model = BatchedInferencePipeline(WhisperModel(args.model, device="cuda", compute_type="int8_float16"))
    with log.open("a", encoding="utf-8", newline="\n") as f:
        for n in range(0, len(todo), 32):
            audio, spans, at = [], [], 0  # clips end to end; every piece is its own window
            for v in todo[n:n + 32]:
                a = pcm(v)
                spans += [(v, at / HZ, (at + s) / HZ, (at + e) / HZ) for s, e in pieces(a)]
                audio.append(a)
                at += len(a)
            # max_new_tokens: a clip that sends Whisper into a repeat loop held a run for minutes
            segs, _ = model.transcribe(np.concatenate(audio), language="ja", beam_size=5, batch_size=args.batch,
                                       clip_timestamps=[dict(start=s, end=e) for _, _, s, e in spans], vad_filter=False,
                                       word_timestamps=True, without_timestamps=False, initial_prompt=PROMPT,
                                       max_new_tokens=200)
            rows = {v: ([], []) for v, *_ in spans}
            for s in segs:
                mid = (s.start + min(s.end, s.start + 0.2)) / 2
                v, base = next(((v, b) for v, b, lo, hi in spans if lo <= mid < hi), (spans[-1][0], spans[-1][1]))
                rows[v][0].append([round(s.start - base, 2), round(s.end - base, 2), s.text, round(s.avg_logprob, 2),
                                   round(s.no_speech_prob, 2)])
                rows[v][1].extend([round(w.start - base, 2), round(w.end - base, 2), w.word] for w in s.words or [])
            for v, (segments, words) in rows.items():
                secs = round(len(r.sectors(v)) * radio.SAMPLES / radio.RATE, 2)
                f.write(json.dumps(dict(voice=f"{v:04x}", seconds=secs, segments=segments, words=words),
                                   ensure_ascii=False) + "\n")
            f.flush()
            print(n + len(rows), "of", len(todo), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
