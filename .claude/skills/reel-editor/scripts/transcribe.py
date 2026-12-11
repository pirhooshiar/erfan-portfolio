#!/usr/bin/env python3
"""Word-level transcript of a raw clip, for captions and smart cuts.

Usage:
  HF_HUB_DISABLE_XET=1 python3 transcribe.py --in raw.mp4 [--model small.en]

Writes next to the input:
  <name>.words.json   list of {"w","start","end","p"} in raw-clip seconds (p = confidence)
  <name>.transcript.txt  one line per phrase with [start-end] times, to read and pick takes from
"""
import argparse, json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--model', default='small.en')
    ap.add_argument('--prompt', default='', help='names or jargon to spell right, e.g. "Claude, Instagram, Erfan"')
    a = ap.parse_args()

    m = WhisperModel(a.model, device='cpu', compute_type='int8')
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.inp, '-vn', '-ac', '1', '-ar', '16000',
                          '-f', 's16le', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5,
                              initial_prompt=a.prompt or 'Claude, Instagram, AI, ChatGPT. Um, uh, so, like.')
    words, lines = [], []
    for s in segs:
        lines.append(f'[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}')
        for w in s.words or []:
            t = w.word.strip()
            if words and t[:1] in ',.' and t[1:2].isdigit():  # "10" + ",000" -> "10,000"
                words[-1]['w'] += t
                words[-1]['end'] = round(w.end, 3)
                continue
            words.append({'w': w.word.strip(), 'start': round(w.start, 3), 'end': round(w.end, 3),
                          'p': round(w.probability, 2)})
    base = os.path.splitext(a.inp)[0]
    json.dump(words, open(base + '.words.json', 'w'), indent=0)
    open(base + '.transcript.txt', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print(f'\n{len(words)} words -> {base}.words.json')


if __name__ == '__main__':
    main()
