#!/usr/bin/env python3
"""Serial "Tetangga Kok Gitu Sih?!" (POV Budi, ±45 detik per part, arc bersambung 3-4 part).
Tanpa Google Sheet: semua status ada di studio/episodes/index.json dan episodes/epNNN/episode.json.

Setiap run memilih SATU pekerjaan:
  1. ada MP3 baru di episodes/epNNN/ untuk episode yang menunggu suara  -> siapkan video (render)
  2. episode terakhir masih menunggu suara                                -> berhenti (atau TTS kalau suara=tts)
  3. selain itu                                                          -> tulis part berikutnya (lanjut arc / arc baru)
Env dari workflow: IN_SUARA (tts|upload_mp3), IN_EP, IN_IDE (ide arc baru), IN_ARAHAN, IN_AKUN, IN_KOMENTAR, IN_ARC_BARU (ya)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import cfg, log, ep_path, set_status, load_index, gh_output, gh, gh_available, repo_url, EPDIR
from validate import clean_episode, words

AUDIO_RE = re.compile(r'\.(wav|mp3|m4a|ogg|flac|aac)$', re.I)
SUARA = (os.environ.get('IN_SUARA') or os.environ.get('SUARA_JADWAL') or cfg('jadwal_suara', 'tts')).strip().lower()
WANT = (os.environ.get('IN_EP') or '').strip()
IDE = re.sub(r'\s+', ' ', os.environ.get('IN_IDE') or '').strip()[:300]
ARAHAN = re.sub(r'\s+', ' ', os.environ.get('IN_ARAHAN') or '').strip()[:300]
ARC_BARU = (os.environ.get('IN_ARC_BARU') or '').strip().lower() in ('ya', 'yes', 'true', '1')
IN_FORMAT = (os.environ.get('IN_FORMAT') or '').strip().lower()
akun = re.sub(r'[^\w.]', '', (os.environ.get('IN_AKUN') or '').strip().lstrip('@'))[:30]
komen = re.sub(r'\s+', ' ', os.environ.get('IN_KOMENTAR') or '').strip()[:300]
COMMENT = {'akun': akun or 'netizen', 'text': komen} if komen else None
TOTAL = int(cfg('parts_per_arc', 4))
BRAND = {'name': str(cfg('channel', 'Tetangga Kok Gitu Sih?!')).upper(), 'handle': cfg('handle', '@dimasnarik'), 'hero': cfg('hero', 'BUDI'), 'cta': cfg('cta', '')}

def stop(msg, **out):
    log(msg); gh_output(ready='false', **out); sys.exit(0)

def voice_file(n):
    d = ep_path(n)
    if not os.path.isdir(d): return None
    fs = sorted([f for f in os.listdir(d) if AUDIO_RE.search(f) and not f.lower().startswith(('tts', 'voiceover'))], key=lambda f: os.path.getmtime(os.path.join(d, f)), reverse=True)
    return os.path.join(d, fs[0]) if fs else None

def load(n):
    p = ep_path(n, 'episode.json')
    return json.load(open(p)) if os.path.exists(p) else None

ix = load_index()['episodes']
nums = sorted(int(k) for k in ix)
last = nums[-1] if nums else 0

# ---- 1/2: an episode waiting for its voice
if WANT.isdigit():
    n = int(WANT)
    if load(n):
        mode = 'tts' if SUARA == 'tts' else ('local' if voice_file(n) else None)
        if not mode: stop(f'Part #{n} belum punya MP3 di studio/episodes/ep{n:03d}/. Upload MP3-nya, atau jalankan dengan suara=tts.', ep=str(n))
        set_status(n, status='siap_video', voice_mode=mode); gh_output(ready='true', ep=str(n)); sys.exit(0)
    if n != last + 1: stop(f'Episode {n} tidak ada. Episode berikutnya yang bisa ditulis: {last + 1}.')
waiting = [k for k in nums if ix[str(k)].get('status') in ('menunggu_suara', 'siap_video')]
for k in waiting:
    if voice_file(k):
        set_status(k, status='siap_video', voice_mode='local'); log(f'MP3 Part #{k} ditemukan, video dibuat.'); gh_output(ready='true', ep=str(k)); sys.exit(0)
if waiting and not WANT:
    k = waiting[0]
    if SUARA == 'tts':
        set_status(k, status='siap_video', voice_mode='tts'); log(f'Part #{k} dibuat dengan suara TTS.'); gh_output(ready='true', ep=str(k)); sys.exit(0)
    if os.environ.get('GITHUB_EVENT_NAME') != 'workflow_dispatch' or not (IDE or ARC_BARU or COMMENT or ARAHAN):
        stop(f'Part #{k} masih menunggu MP3 di studio/episodes/ep{k:03d}/ (atau jalankan dengan suara=tts).', ep=str(k))

# ---- 3: write the next part
n = last + 1
prev = load(last) if last else None
pk = (prev or {}).get('konflik') or {}
if not prev or pk.get('selesai') or ARC_BARU or IDE and not pk:
    K = {'mode': 'baru', 'part': 1, 'ide': IDE, 'total': TOTAL}
else:
    part = int(pk.get('part') or 1) + 1
    riwayat = []
    for k in range(max(1, last - part + 2), last + 1):
        e = load(k) or {}
        if (e.get('konflik') or {}).get('judul') == pk.get('judul'):
            riwayat.append(f"Part {e['konflik'].get('part')}: " + ' '.join(s['text'] for s in e['shots'])[:600])
    tot = int(pk.get('total') or TOTAL)
    K = {'mode': 'tutup' if part >= tot else 'lanjut', 'total': tot, 'part': part, 'judul': pk.get('judul'), 'lawan': pk.get('lawan'), 'cliff': pk.get('cliff'), 'riwayat': '\n'.join(riwayat)}
arsip = []
for k in nums:
    e = load(k) or {}; kk = e.get('konflik') or {}
    if kk.get('judul') and kk.get('part') == 1: arsip.append(f"{kk['judul']} (lawan: {kk.get('lawan') or '-'}) - {e.get('note') or e.get('title')}")
log(f"Part #{n}: arc {K['mode']} part {K['part']}" + (f" ({K.get('judul')})" if K.get('judul') else '') + (f" | ide: {IDE}" if IDE else ''))

import gemini, rencana
from prompts import compose_tetangga
MOM = rencana.moments(); LED = rencana.ledger(); FMT = rencana.pick_format(n, K['mode'], IN_FORMAT)
EXTRA = ''.join([rencana.moment_block(MOM), f'== SUBPLOT JANGKA PANJANG (bumbu kecil, jangan jadi inti) ==\n- {rencana.subplot(n)}\n', rencana.ledger_block(LED), (f'== {rencana.FORMATS[FMT]} ==\n' if FMT else '')])
log('Variasi:', 'momen=' + (','.join(m for m, _ in MOM) or '-'), f"format={FMT or 'biasa'}")

def to_engine(raw):
    """Gemini writes 'budi' for the protagonist; the engine field is 'dimas'."""
    for s in raw.get('shots') or []:
        if isinstance(s, dict) and 'budi' in s: s['dimas'] = s.pop('budi')
        for b in (s.get('bubbles') or []) if isinstance(s, dict) else []:
            if isinstance(b, dict) and b.get('who') == 'budi': b['who'] = 'dimas'
    return raw

ep, problems, fb, raw = None, [], '', {}
for attempt in range(3):
    txt, _ = gemini.generate(compose_tetangga(n, K, arsip, ARAHAN, COMMENT, fb, extra=EXTRA), json_mode=True, temperature=0.95)
    try: raw = to_engine(gemini.parse_json(txt)); ep, problems = clean_episode(raw, n)
    except Exception as e: fb = f'JSON/struktur salah: {e}'; log(fb); continue
    if not problems: break
    fb = '\n'.join(problems); log('masalah naskah:', fb)
if ep is None: raise SystemExit('Gagal membuat naskah valid')

k = ep.get('konflik') or {'judul': K.get('judul') or ep['title'], 'lawan': K.get('lawan') or 'Pak Agus', 'selesai': False, 'cliff': ''}
if K['mode'] != 'baru' and K.get('judul'): k['judul'] = K['judul']
k['part'] = K['part']; k['total'] = K['total']; k['lawan'] = k.get('lawan') or 'Pak Agus'
if K['mode'] == 'tutup': k['selesai'] = True
if not k['selesai'] and not k.get('cliff'): k['cliff'] = 'Apa yang terjadi selanjutnya?'
if k['selesai']: k['cliff'] = ''
ep['konflik'] = k
ep['note'] = str(raw.get('note') or '')[:80]
ep['brand'] = BRAND
ep['shots'][0]['badge'] = f"{k['judul']} · Part {k['part']}"
ep['thumbnail']['sub'] = f"Part {k['part']}" + (' (tamat)' if k['selesai'] else '')
ep['outro'] = {'main': f"PART {k['part'] + 1} BESOK:", 'cta': 'TEBAK DI KOMENTAR!'} if not k['selesai'] else {'main': 'TAMAT!', 'cta': 'ARC BERIKUTNYA? KOMEN!'}
ep['utang'] = rencana.ledger_apply(LED, raw.get('utang'), n); rencana.ledger_save(LED)
if FMT: ep['format'] = FMT
if not any(sh.get('papan_utang') for sh in ep['shots']): ep.pop('utang', None)
if COMMENT: ep['comment'] = COMMENT
else: ep.pop('comment', None)

from tetangga_files import write as write_files
total = write_files(n, ep)
log(f"Naskah #{n}: {ep['title']} ({total} kata, {len(ep['shots'])} shot)")
if SUARA == 'tts':
    set_status(n, status='siap_video', voice_mode='tts', title=ep['title'], arc=k['judul'], part=k['part'])
    gh_output(ready='true', ep=str(n)); sys.exit(0)
set_status(n, status='menunggu_suara', voice_mode='local', title=ep['title'], arc=k['judul'], part=k['part'])
if gh_available():
    folder = f'studio/episodes/ep{n:03d}'
    body = f"""## Naskah #{n} siap: {k['judul']}, Part {k['part']}: {ep['title']}

**Rekam suara Budi (POV "gue")**, lalu upload MP3-nya di sini dan klik *Commit changes*. Video dibuat otomatis:
{repo_url()}/upload/main/{folder}

### Teks untuk direkam (salin semua)
```
{chr(10).join(x['text'] for x in ep['shots'])}
```
Rencana adegan: [{folder}/script.md]({repo_url()}/blob/main/{folder}/script.md)"""
    url = gh('issue', 'create', '--title', f"#{n} {k['judul']} Part {k['part']}: {ep['title']} (tunggu suara)", '--body', body)
    if url: set_status(n, issue=url); log('Issue:', url)
stop(f'Naskah #{n} selesai. Upload MP3 ke studio/episodes/ep{n:03d}/ (atau jalankan lagi dengan suara=tts).', ep=str(n), made='true')
