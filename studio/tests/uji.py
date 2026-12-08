#!/usr/bin/env python3
"""Uji template tanpa Gemini/TTS: (1) semua episode lolos validasi, (2) simulasi tetangga.py dengan Gemini tiruan
(lanjut arc, penutup, arc baru, papan utang), (3) siapkan fixture render + timing tiruan untuk cuplikan.
usage: python3 tests/uji.py [--render-fixture]"""
import glob, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
from validate import clean_episode
bad = []
for p in sorted(glob.glob(os.path.join(ROOT, 'episodes', 'ep*', 'episode.json'))):
    ep = json.load(open(p)); n = int(os.path.basename(os.path.dirname(p))[2:])
    try: _, pr = clean_episode(ep, n)
    except Exception as e: bad.append(f'{p}: {e}'); continue
    for s in ep['shots']:
        if any(ch.isdigit() for ch in s['text']): bad.append(f'{p} {s["key"]}: digit di text')
print('validasi episode:', 'OK' if not bad else bad)

# ---- simulation with a fake Gemini
tmp = tempfile.mkdtemp(); sim = os.path.join(tmp, 'studio')
shutil.copytree(ROOT, sim, ignore=shutil.ignore_patterns('node_modules', 'build', 'work', 'out', '__pycache__'))
open(os.path.join(sim, 'pipeline', 'gemini.py'), 'w').write('''import json, os
def generate(prompt, **k):
    open(os.environ['SIM_PROMPT'], 'w').write(prompt)
    ep = json.load(open(os.environ['SIM_SRC']))
    for s in ep['shots']: s['budi'] = s.pop('dimas')
    ep['shots'][2]['papan_utang'] = True
    ep['konflik'] = {'judul': 'X', 'lawan': 'Pak Agus', 'selesai': 'PENUTUP' in prompt, 'cliff': 'Lalu gimana?'}
    ep['utang'] = {'pinjam': ['Kursi Plastik'], 'kembali': ['Tangga']}
    return json.dumps(ep), None
def parse_json(t): return json.loads(t)
''')
def run(**env):
    e = {**os.environ, 'SIM_PROMPT': os.path.join(tmp, 'prompt.txt'), 'SIM_SRC': os.path.join(ROOT, 'episodes', 'ep004', 'episode.json'), 'GITHUB_EVENT_NAME': 'workflow_dispatch', **env}
    for k in ('GITHUB_OUTPUT', 'GITHUB_ACTIONS', 'GH_TOKEN'): e.pop(k, None)
    r = subprocess.run([sys.executable, 'pipeline/tetangga.py'], cwd=sim, env=e, capture_output=True, text=True)
    if r.returncode: bad.append('tetangga.py gagal: ' + r.stderr[-400:])
    return r.stdout
ix = lambda: json.load(open(os.path.join(sim, 'episodes', 'index.json')))['episodes']
out = run(IN_SUARA='upload_mp3'); assert 'menunggu MP3' in out, out
out = run(IN_SUARA='tts'); assert ix()['1']['status'] == 'siap_video', out
for k in ix(): pass
d = ix(); last = max(map(int, d))
out = run(IN_SUARA='tts', IN_EP=str(last + 1))
e5 = json.load(open(os.path.join(sim, 'episodes', f'ep{last + 1:03d}', 'episode.json')))
pr = open(os.path.join(tmp, 'prompt.txt')).read()
if not (e5['konflik']['selesai'] and 'PENUTUP' in pr): bad.append('part penutup arc tidak terdeteksi')
if not any(x['barang'] == 'Kursi Plastik' and x['status'] == 'baru' for x in e5.get('utang', [])): bad.append('papan utang tidak diperbarui')
if 'PAPAN UTANG' not in pr or 'SUBPLOT' not in pr: bad.append('blok variasi tidak masuk prompt')
out = run(IN_SUARA='tts', IN_EP=str(last + 2))
e6 = json.load(open(os.path.join(sim, 'episodes', f'ep{last + 2:03d}', 'episode.json')))
if e6['konflik']['part'] != 1 or 'ARC BARU' not in open(os.path.join(tmp, 'prompt.txt')).read(): bad.append('arc baru tidak dimulai setelah tamat')
print('simulasi pipeline:', 'OK' if not bad else bad)
shutil.rmtree(tmp, ignore_errors=True)

if '--render-fixture' in sys.argv:   # fixture episode with every custom scene + evenly spaced fake timing
    ep = json.load(open(os.path.join(HERE, 'fixtures', 'uji_adegan.json')))
    eng = os.path.join(ROOT, 'engine', 'src')
    json.dump(ep, open(os.path.join(eng, 'episode.json'), 'w'), ensure_ascii=False)
    t, shots = 0.3, []
    for s in ep['shots']:
        w = len(s['text'].split()); d = w / 2.6 + 0.6
        shots.append({'key': s['key'], 'text': s['text'], 'start': round(t, 2), 'end': round(t + d, 2), 'words': w}); t += d + 0.25
    json.dump({'duration': round(t, 2), 'shots': shots}, open(os.path.join(eng, 'timing.json'), 'w'))
    frames = [round((x['start'] + x['end']) / 2 * 30) for x in shots[::2]]
    open('/tmp/frames', 'w').write(' '.join(map(str, frames))); print('frames', frames)
sys.exit(1 if bad else 0)
