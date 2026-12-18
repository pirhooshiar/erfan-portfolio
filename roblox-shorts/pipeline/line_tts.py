"""Record ONE narration line in the channel voice (for re-cuts), trimmed, and check it with Scribe.

Usage: python3 pipeline/line_tts.py out.wav "Line text." [--prev "line before"] [--next "line after"] [--speed 1.1]
Prints what Scribe heard + duration. Liam voice, same settings and pitch-up as audio.sh.
Speed: 1.1 normally; 1.0 for tongue-twisters (at 1.2 "I aimed at" came out "I am at").
"""
import argparse, json, subprocess, tempfile, os

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('text')
ap.add_argument('--prev', default=''); ap.add_argument('--next', default='')
ap.add_argument('--speed', type=float, default=1.1)
a = ap.parse_args()
VOICE = 'TX3LPaxmHKxFdv7VOQHJ'
d = tempfile.mkdtemp()
body = {'text': a.text.replace('[BEEP]', 'bleep'), 'model_id': 'eleven_multilingual_v2',
        'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.3, 'speed': a.speed}}
if a.prev: body['previous_text'] = a.prev
if a.next: body['next_text'] = a.next
json.dump(body, open(f'{d}/b.json', 'w'))
subprocess.run(['curl', '-sf', '-o', f'{d}/raw.mp3', f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_192',
                '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '-d', f'@{d}/b.json'], check=True)
trim = 'silenceremove=start_periods=1:start_threshold=-60dB'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{d}/raw.mp3', '-af',
                f'asetrate=44100*1.26,aresample=44100,{trim},areverse,{trim},areverse', '-ac', '1', a.out], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.out, f'{d}/c.mp3'], check=True)
r = subprocess.run(['curl', '-sf', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: dummy',
                    '-F', 'model_id=scribe_v1', '-F', f'file=@{d}/c.mp3'], capture_output=True, text=True, check=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.out]))
heard = json.loads(r.stdout)['text']
print(f'{dur:.2f}s | heard: {heard}')
