"""Variasi jangka panjang (tanggal hari raya disetel untuk 2027; perbarui FIXED tiap tahun) untuk serial Tetangga (semua diturunkan dari tanggal & nomor episode, tanpa state tambahan
kecuali buku utang): momen kalender, subplot yang berkembang pelan, format spesial sesekali, dan papan utang."""
import datetime as dt, json, os
from common import EPDIR

def today():
    return (dt.datetime.utcnow() + dt.timedelta(hours=7)).date()

# ---------------------------------------------------------------- momen kalender (WIB)
FIXED = [((1, 1), (1, 2), 'tahun_baru', 'Tahun baru: Pak Agus pinjam sesuatu buat bakar-bakar / pesta kembang api di depan rumah Budi.'),
         ((8, 10), (8, 18), 'agustusan', '17-an: lomba komplek, panjat pinang, Pak Agus jadi panitia dadakan yang "minjem" barang Budi buat lomba.'),
         ((12, 20), (12, 31), 'akhir_tahun', 'Libur akhir tahun: musim mudik/liburan, Pak Agus nitip-nitip barang & rumah ke Budi.'),
         ((2, 5), (2, 7), 'imlek', 'Imlek: libur panjang, komplek sepi, angpau.'),
         ((2, 8), (3, 8), 'ramadan', 'Ramadan: ngabuburit, takjil, sahur on the road, Pak Agus numpang buka puasa gratis.'),
         ((3, 9), (3, 16), 'lebaran', 'Lebaran: mudik, THR, open house; Pak Agus "pinjam" mobil buat mudik atau nitip kunci rumah.')]

def moments(d=None):
    d = d or today(); out = []
    for (m0, d0), (m1, d1), key, txt in FIXED:
        if (m0, d0) <= (d.month, d.day) <= (m1, d1): out.append((key, txt))
    if d.day >= 22 or d.day <= 2: out.append(('tanggal_tua', 'Tanggal tua: dompet Budi tipis, cicilan mobil tanggal 5 menghantui, Pak Agus tetap minta ditraktir.'))
    if d.day in (25, 26, 27, 28): out.append(('gajian', 'Habis gajian: Pak Agus tiba-tiba ramah banget ke Budi (curiga!).'))
    if d.month in (11, 12, 1, 2, 3): out.append(('musim_hujan', 'Musim hujan: jemuran Pak Agus pindah ke carport Budi, banjir kecil di jalan komplek.'))
    if d.weekday() >= 5: out.append(('akhir_pekan', 'Akhir pekan: Budi di rumah, Pak Agus punya banyak waktu buat ngerecokin.'))
    return out[:3]

def moment_block(ms):
    if not ms: return ''
    return '== MOMEN HARI INI (pakai SATU sebagai bumbu kalau cocok dengan arc, jangan dipaksakan) ==\n' + '\n'.join(f'- {t}' for _, t in ms) + '\n'

# ---------------------------------------------------------------- subplot yang berkembang pelan
SUBPLOT = [(1, 'Budi selalu ngalah dan gak enakan; Rani makin geregetan.'),
           (10, 'Budi mulai belajar bilang "nggak", tapi masih gagal di detik terakhir. Rani diam-diam bangga tiap Budi sedikit berani.'),
           (20, 'Budi & Rani mulai kompak menyusun strategi; Pak RT mulai tahu kelakuan Pak Agus tapi selalu netral.'),
           (35, 'Sesekali Pak Agus menunjukkan sisi baik kecil yang bikin Budi bingung harus kesal atau terharu (tetap muka tembok).'),
           (50, 'Rivalitas jadi "persahabatan aneh": Budi & Pak Agus saling balas, komplek ikut nonton seperti sinetron.')]

def subplot(n):
    cur = SUBPLOT[0][1]
    for start, txt in SUBPLOT:
        if n >= start: cur = txt
    return cur

# ---------------------------------------------------------------- format spesial (sesekali, hanya di part tengah)
FORMATS = {
    'grup_wa': 'FORMAT SPESIAL "GRUP WA KOMPLEK": sebagian besar cerita lewat chat di HP (field hp mode chat, dari "Grup Komplek" / "Bu Tini" / "Pak RT"), Budi bereaksi membaca chat. Minimal 3 shot pakai hp.',
    'dua_versi': 'FORMAT SPESIAL "VERSI PAK AGUS vs KENYATAAN": satu shot "versi Pak Agus" (suasana kilas_balik, Pak Agus terlihat pahlawan), lalu shot berikutnya kenyataannya (freeze dengan text "Kenyataannya:").',
    'freeze': 'FORMAT SPESIAL "FREEZE FRAME": 3 freeze frame di part ini, masing-masing dengan label lucu ala sinetron (mis. "Pak Agus, 45 tahun, belum pernah ngembaliin barang").',
    'malam': 'FORMAT SPESIAL "SATU MALAM": seluruh part terjadi dalam satu malam dengan field jam yang maju (21.00 → 23.45), suasana tegang dan lucu.',
}

def pick_format(n, mode, forced=''):
    forced = (forced or '').strip().lower()
    if forced in FORMATS: return forced
    if forced in ('biasa', 'tidak', 'off'): return None
    if mode != 'lanjut' or n % 5: return None
    keys = list(FORMATS); return keys[(n // 5) % len(keys)]

# ---------------------------------------------------------------- papan utang (barang Budi yang dipinjam Pak Agus)
LEDGER = os.path.join(EPDIR, 'utang.json')
AWAL = ['Tangga', 'Gergaji', 'Blender', 'Password WiFi']

def ledger():
    if os.path.exists(LEDGER): return json.load(open(LEDGER))
    return {'barang': [{'barang': b, 'status': 'dipinjam', 'sejak': 0} for b in AWAL]}

def ledger_block(L):
    aktif = [x['barang'] for x in L['barang'] if x['status'] != 'kembali']
    balik = [x['barang'] for x in L['barang'] if x['status'] == 'kembali'][-3:]
    return ('== PAPAN UTANG (running gag: barang Budi yang dipinjam Pak Agus dan belum balik) ==\n'
            f"Belum balik: {', '.join(aktif) or '-'}" + (f" | Sudah balik: {', '.join(balik)}" if balik else '') + '\n'
            '- Kalau di part ini Pak Agus meminjam barang baru atau mengembalikan barang, isi field "utang": {"pinjam": ["..."], "kembali": ["..."]} (nama barang singkat, maks 18 huruf). Kosongkan kalau tidak ada.\n'
            '- Boleh SATU shot per part dengan "papan_utang": true untuk memunculkan papan daftar utang di layar (pas Budi ngedumel soal barangnya). Jangan dipakai di shot yang ada freeze/hp/kenalan.\n')

def ledger_apply(L, ut, n):
    """update the ledger from Gemini's 'utang' field; returns the on-screen snapshot (new items flagged 'baru')"""
    ut = ut if isinstance(ut, dict) else {}
    names = {x['barang'].lower(): x for x in L['barang']}
    for b in [str(x).strip()[:18] for x in (ut.get('kembali') or []) if str(x).strip()]:
        x = names.get(b.lower())
        if x: x['status'] = 'kembali'; x['ep'] = n
    new = []
    for b in [str(x).strip()[:18] for x in (ut.get('pinjam') or []) if str(x).strip()]:
        x = names.get(b.lower())
        if x: x['status'] = 'dipinjam'; x['sejak'] = n
        else: x = {'barang': b, 'status': 'dipinjam', 'sejak': n}; L['barang'].append(x); names[b.lower()] = x
        new.append(b.lower())
    snap = [{'barang': x['barang'], 'status': 'baru' if x['barang'].lower() in new else x['status']} for x in L['barang'] if x['status'] != 'kembali' or x.get('ep') == n]
    return snap

def ledger_save(L):
    os.makedirs(EPDIR, exist_ok=True); json.dump(L, open(LEDGER, 'w'), indent=1, ensure_ascii=False)
