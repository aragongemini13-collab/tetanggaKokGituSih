"""Voice-over by TTS (fallback when no MP3 is uploaded to Drive).
providers: edge (free, Microsoft Edge voices), gemini (Gemini TTS), elevenlabs (needs ELEVENLABS_API_KEY)."""
import base64, os, re, subprocess, requests, wave
from common import cfg, log, run

def script_text(ep):
    # one paragraph per shot -> natural pause between shots
    return '\n\n'.join(s['text'] for s in ep['shots'])

def edge(text, out_mp3, voice=None, rate=None, pitch=None):
    voice = voice or os.environ.get('TTS_VOICE') or cfg('edge_voice', 'id-ID-ArdiNeural')
    cmd = ['edge-tts', '--voice', voice, f"--rate={rate or cfg('edge_rate', '+0%')}"]
    if pitch: cmd.append(f'--pitch={pitch}')
    run(cmd + ['--text', text, '--write-media', out_mp3])
    return out_mp3

def voice_for(who):
    """per-character Edge voice from channel.json 'voices' (budi = narrator); 'perempuan' -> rani"""
    V = cfg('voices', {}) or {}
    who = {'perempuan': 'rani'}.get(who, who) or 'budi'
    v = V.get(who) or V.get('budi') or {}
    if who == 'budi' and os.environ.get('TTS_VOICE'): v = {**v, 'voice': os.environ['TTS_VOICE']}
    return v.get('voice') or cfg('edge_voice', 'id-ID-ArdiNeural'), v.get('rate'), v.get('pitch')

def gemini(text, out_wav):
    key = os.environ['GEMINI_API_KEY']
    models = [m for m in [os.environ.get('GEMINI_TTS_MODEL', '')] if m] + ['gemini-2.5-flash-preview-tts', 'gemini-2.5-pro-preview-tts']
    try:
        r = requests.get('https://generativelanguage.googleapis.com/v1beta/models', params={'key': key, 'pageSize': 200}, timeout=60)
        models += sorted([m['name'].split('/')[-1] for m in r.json().get('models', []) if 'tts' in m['name']], reverse=True)
    except Exception: pass
    voice = os.environ.get('TTS_VOICE') or cfg('gemini_tts_voice', 'Charon')
    prompt = 'Bacakan dengan gaya narator dokumenter yang hangat, jelas, tempo sedang, dalam bahasa Indonesia:\n\n' + text
    last = None
    for m in dict.fromkeys(models):
        r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent', params={'key': key}, timeout=600,
                          json={'contents': [{'parts': [{'text': prompt}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}})
        if r.status_code != 200: last = f'{m}: {r.status_code} {r.text[:200]}'; log('tts gagal', last); continue
        try:
            part = r.json()['candidates'][0]['content']['parts'][0]['inlineData']
            pcm = base64.b64decode(part['data']); rate = int(re.search(r'rate=(\d+)', part.get('mimeType', '') or '').group(1)) if 'rate=' in part.get('mimeType', '') else 24000
        except Exception as e: last = f'{m}: {e}'; continue
        with wave.open(out_wav, 'wb') as wf: wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate); wf.writeframes(pcm)
        log('gemini tts ok:', m); return out_wav
    raise SystemExit(f'Gemini TTS gagal: {last}')

def elevenlabs(text, out_mp3):
    key = os.environ.get('ELEVENLABS_API_KEY'); vid = os.environ.get('ELEVENLABS_VOICE_ID') or cfg('elevenlabs_voice_id')
    if not key or not vid: raise SystemExit('ElevenLabs butuh secret ELEVENLABS_API_KEY dan ELEVENLABS_VOICE_ID')
    r = requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}', headers={'xi-api-key': key, 'accept': 'audio/mpeg'}, json={'text': text, 'model_id': cfg('elevenlabs_model', 'eleven_multilingual_v2')}, timeout=600)
    if r.status_code != 200: raise SystemExit(f'ElevenLabs gagal: {r.status_code} {r.text[:300]}')
    open(out_mp3, 'wb').write(r.content); return out_mp3

def edge_two_voices(ep, out_dir):
    """edge-tts per shot: Budi's voice for narration, the character's own voice for shots marked suara=<tokoh>;
    joined with short gaps so prepare_voice/align still find one pause per shot"""
    parts = []
    for i, s in enumerate(ep['shots']):
        f = os.path.join(out_dir, f'seg{i:02d}.mp3'); v, r, p = voice_for(s.get('suara')); edge(s['text'], f, v, r, p)
        w = f[:-4] + '.wav'; run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-ar', '48000', '-ac', '1', w]); parts.append(w)
    gap = os.path.join(out_dir, 'gap.wav'); run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '0.45', gap])
    lst = os.path.join(out_dir, 'list.txt'); open(lst, 'w').write(''.join(f"file '{os.path.basename(p)}'\nfile 'gap.wav'\n" for p in parts))
    out = os.path.join(out_dir, 'tts.wav'); run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', out], cwd=out_dir)
    return out

def synth(ep, out_dir, provider=None):
    provider = provider or os.environ.get('TTS_PROVIDER') or cfg('tts_provider', 'edge')
    text = script_text(ep); os.makedirs(out_dir, exist_ok=True)
    if provider == 'edge':   # always per shot: Budi's tuned voice + the other characters' voices
        try: return edge_two_voices(ep, out_dir)
        except (SystemExit, Exception) as e: log('TTS dua suara gagal, pakai satu suara:', e)
    order = [provider] + [p for p in ('edge', 'gemini') if p != provider]
    for p in order:
        try:
            if p == 'edge': v, r, pt = voice_for('budi'); return edge(text, os.path.join(out_dir, 'tts.mp3'), v, r, pt)
            if p == 'gemini': return gemini(text, os.path.join(out_dir, 'tts.wav'))
            if p == 'elevenlabs': return elevenlabs(text, os.path.join(out_dir, 'tts.mp3'))
        except SystemExit as e: log(f'TTS {p} gagal: {e}; coba berikutnya')
        except Exception as e: log(f'TTS {p} error: {e}; coba berikutnya')
    raise SystemExit('Semua TTS gagal')
