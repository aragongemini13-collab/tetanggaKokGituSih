"""Write one part's files: episode.json, SHOTS.txt, rekam_epNNN.txt, script.md, captions.md"""
import json, os
from common import cfg, ep_path
from validate import words

def write(n, ep):
    d = ep_path(n); os.makedirs(d, exist_ok=True)
    json.dump(ep, open(os.path.join(d, 'episode.json'), 'w'), indent=1, ensure_ascii=False)
    open(os.path.join(d, 'SHOTS.txt'), 'w').write('\n'.join(f"{s['key']} | {s['text']}" for s in ep['shots']) + '\n')
    open(os.path.join(d, f'rekam_ep{n:03d}.txt'), 'w').write(f"=== NASKAH SUARA BUDI #{n} (rekam, lalu upload MP3-nya ke studio/episodes/ep{n:03d}/) ===\n\n" + '\n\n'.join(s['text'] for s in ep['shots']) + '\n')
    total = sum(len(words(s['text'])) for s in ep['shots']); kk = ep['konflik']
    md = [f"# #{n} {kk['judul']}, Part {kk['part']}: {ep['title']}", '', f"Jumlah kata: {total} (±{round(total / cfg('wpm', 165) * 60)} detik)", '',
          '| # | Suara Budi (POV) | Adegan | Budi | Balon kata |', '|---|---|---|---|---|']
    md += [f"| {i} | {s['text']} | {s['scene']} / {s['focus']} | {(s.get('dimas') or {}).get('action', '-')} | {' · '.join(b['text'] for b in s.get('bubbles', [])) or '-'} |" for i, s in enumerate(ep['shots'], 1)]
    md += ['', f"**Cliffhanger:** {kk['cliff'] or '(arc selesai)'}"]
    open(os.path.join(d, 'script.md'), 'w').write('\n'.join(md) + '\n')
    c = ep['captions']
    open(os.path.join(d, 'captions.md'), 'w').write(f"# Caption #{n}: {ep['title']}\n\n## TikTok\n{c['tiktok']}\n\n## Instagram Reels\n{c['instagram']}\n\n## YouTube Shorts\nJudul: {c['youtube_title']}\n\n{c['youtube_description']}\n")
    return total

