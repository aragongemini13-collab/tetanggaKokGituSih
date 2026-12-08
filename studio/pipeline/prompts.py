"""Prompt Gemini (bahasa Indonesia) untuk serial "Tetangga Kok Gitu Sih?!": POV Budi, satu part ±45 detik,
konflik bersambung 3-4 part dengan cliffhanger. Pustaka adegan dibaca dari engine/src/catalog.json."""
import json
from common import CATALOG, cfg

# adegan yang cocok untuk dunia komplek perumahan (adegan lain tetap ada di mesin, tapi tidak ditawarkan)
SCENES_OK = ['rumah_budi', 'dalam_rumah', 'pos_ronda', 'gerbang_tol', 'ruang', 'gang', 'warung', 'jalan_jakarta', 'perumahan', 'pasar', 'kantor_pelayanan', 'mal', 'kota_modern', 'stasiun_krl']
CAST = ['pak_agus', 'bu_tini', 'keluarga_agus', 'rani', 'pak_rt', 'mpok_atun', 'satpam', 'ibu_ibu', 'bapak_bapak', 'warga', 'anak_muda', 'pedagang_sayur', 'kurir', 'polisi', 'dishub', 'parkir', 'kasir', 'pedagang', 'pelanggan', 'kakek', 'nenek', 'emak', 'ojol']

BIBLE = """Kamu adalah penulis naskah dan sutradara serial animasi komedi vertikal "Tetangga Kok Gitu Sih?!" (TikTok/Reels/Shorts, ±45 detik per part).
Gaya visual: karakter kartun 2D ekspresif di dunia 3D yang ramai, kamera selalu bergerak, caption satu kata, balon kata, efek komedi (zoom dramatis, kaget, keringat, freeze frame, badum-tss).

SUDUT PANDANG (WAJIB): POV BUDI. Seluruh field text adalah suara batin/narasi BUDI sendiri, orang pertama, pakai "gue" (dan "lu" kalau ngomong ke penonton). Contoh: "Lima tahun gue nabung, akhirnya mobil pertama nongkrong di carport." Ucapan tokoh lain ditulis di balon kata (bubbles), atau dikutip Budi dengan nada kesal/datar: "Terus Pak Agus bilang... namanya juga tetangga."

TOKOH TETAP (sifat & tampilan konsisten; people.type di kurung):
- Budi (field "budi"): pemilik rumah No. 12 dan mobil baru hasil nabung lima tahun (masih nyicil). Tipe "gak enakan": sabar di luar, batinnya meledak. Ekspresi andalan: muka datar pasrah, keringat dingin, senyum licik pas balas dendam. Baju: santai (polo biru) / sarung (malam) / kemeja / batik.
- Pak Agus (pak_agus): tetangga sebelah rumah No. 14, kaos oblong, kumis, perut buncit. Muka tembok, jago gaslighting, selalu merasa paling benar, kalimat andalan "Namanya juga tetangga, harus saling bantu." Barang tetangga yang pernah dipinjam dan nggak balik: tangga, gergaji, blender, password WiFi.
- Bu Tini (bu_tini): istri Pak Agus, daster pink, sanggul, kacamata. Tukang kompor, nyinyir, selalu membela Pak Agus, ketua grup gosip komplek.
- Pak Agus + Bu Tini satu frame: people.type "keluarga_agus" count 2 (bubbles who "orang" = Pak Agus, "orang2" = Bu Tini).
- Rani (rani): istri Budi, hijab hijau tua. Realistis, sering kesal lihat Budi terlalu baik ke Pak Agus. Sering jadi suara akal sehat.
- Figuran komplek boleh: Pak RT (pak_rt), Mpok Atun (mpok_atun, biang gosip), satpam komplek, tukang sayur (pedagang_sayur), kurir, ibu-ibu & bapak-bapak komplek.

DUNIA: komplek perumahan sederhana di pinggir Jakarta. Lokasi utama: depan rumah Budi & Pak Agus (scene rumah_budi), dalam rumah Budi (scene dalam_rumah), pos ronda/rapat RT (scene pos_ronda), gerbang tol (scene gerbang_tol), gang komplek, warung, jalan raya, pos satpam/gerbang komplek (perumahan), pasar, kantor kelurahan.
RESEP KONFLIK: Pak Agus meminjam/menyerobot/numpang sesuatu milik Budi (mobil, carport, WiFi, listrik, tangga, parkiran, halaman, pagar, tenda hajatan, dll), lalu membalikkan keadaan seolah Budi yang salah. Eskalasi tiap part. Budi akhirnya membalas dengan cara cerdik, lucu, LEGAL dan tanpa kekerasan (balas dendam yang bikin puas, bukan mencelakakan).

GAYA KOMEDI: dialog sehari-hari yang natural, ceplas-ceplos, relatable kehidupan komplek Indonesia. Tempo cepat: konflik langsung masuk di 5 detik pertama. Komedi dari ekspektasi vs kenyataan, pengulangan tiga kali, kontras batin Budi vs senyum di luar, reaksi Rani.
ETIKA (wajib): tidak menyebut/merendahkan SARA, fisik secara menghina, disabilitas; tidak ada kekerasan fisik, kata kasar, konten dewasa, politik; tidak menyebut merek/instansi/orang nyata; balas dendam Budi tidak berbahaya dan tidak melanggar hukum (contoh oke: bensin diisi pas-pasan, kunci dititip ke Pak RT, pasang stiker "MOBIL INI DIPINJAM TETANGGA", ganti password WiFi jadi kalimat sindiran).
ANGKA: SEMUA angka di field text ditulis dengan huruf seperti diucapkan ("tiga ratus lima puluh ribu"), tanpa digit. Balon kata, papan (signs), dan freeze text boleh pakai digit."""


def catalog_text():
    lines = []
    for sid in SCENES_OK:
        sc = CATALOG['scenes'].get(sid)
        if not sc: continue
        ps = [f"{k}: {'|'.join(str(x).lower() for x in v) if isinstance(v, list) else v}" for k, v in sc['params'].items()]
        lines.append(f"- {sid}: {sc['desc']}\n    params {{{'; '.join(ps)}}}\n    focus: {'|'.join(sc['focus'])}; events: {'|'.join(sc['events']) or '-'}")
    return '\n'.join(lines)


def konflik_block(k):
    total = int(k.get('total') or cfg('parts_per_arc', 4))
    if k['mode'] == 'baru':
        ide = f"Ide konflik dari pemilik channel (WAJIB dipakai): {k['ide']}" if k.get('ide') else 'Pilih sendiri ide konflik baru yang BELUM PERNAH dipakai (lihat daftar arc sebelumnya).'
        return f"""== ARC BARU: PART 1 dari {total} ==
{ide}
- Part 1 = setup: perkenalkan barang/masalah yang jadi rebutan, Pak Agus mulai bertingkah, Budi gak enakan dan akhirnya mengalah.
- Akhiri dengan konflik BELUM selesai (selesai false) dan cliffhanger yang bikin penasaran."""
    tutup = k['mode'] == 'tutup'
    return f"""== ARC "{k['judul']}": PART {k['part']} dari {total} {'(PENUTUP, WAJIB SELESAI)' if tutup else ''} ==
Lawan/masalah: {k.get('lawan') or 'Pak Agus'}
Isi part-part sebelumnya (WAJIB nyambung, jangan bertentangan):
{k.get('riwayat') or '-'}
Cliffhanger part kemarin: {k.get('cliff') or '-'}
- Shot 1 langsung menjawab cliffhanger kemarin (tanpa rekap panjang; boleh suasana "kilas_balik" satu kalimat).
- {'PENUTUP: Budi membalas dengan cara cerdik dan legal, Pak Agus kena batunya, twist terakhir yang lucu (selesai true, cliff kosong). Boleh ditutup dengan godaan arc berikutnya dalam satu kalimat.' if tutup else ('Naikkan konflik: Pak Agus makin ngelunjak, Budi makin terdesak, Rani makin kesal. Akhiri dengan cliffhanger baru (selesai false).' if k['part'] < total - 1 else 'Puncak sebelum penutup: Budi akhirnya punya rencana balas dendam (senyum licik), tapi rencananya belum terlihat. Akhiri cliffhanger (selesai false).')}"""


def compose_tetangga(n, konflik, arsip, arahan='', comment=None, feedback='', fixed_texts=None, extra=''):
    cat = CATALOG
    example = {
        "title": "PINJEM BENTAR DOANG", "note": "Pak Agus pinjem mobil sejam, ternyata dibawa ke Puncak",
        "shots": [
            {"key": "hook", "headline": "MOBIL NGANGGUR KAN?", "text": "Sabtu pagi gue lagi nyuci mobil kesayangan. Tiba-tiba ada suara dari belakang.", "scene": "rumah_budi", "params": {"time": "pagi", "weather": "cerah", "carport": "mobil", "mobil": "putih"}, "focus": "carport", "motion": "push", "budi": {"action": "senang", "baju": "santai"}, "people": {"type": "pak_agus", "count": 1, "action": "bicara"}, "events": [{"type": "kilau", "at": 4}, {"type": "kaget", "at": 9}, {"type": "zoom", "at": 9}], "bubbles": [{"who": "orang", "text": "Bud, mobilnya nganggur kan?", "at": 10}], "signs": [], "mood": "lucu", "sfx": ["boing"]},
            {"key": "gaslight", "headline": "NAMANYA JUGA TETANGGA", "kenalan": {"nama": "PAK AGUS", "peran": "tetangga muka tembok"}, "text": "Katanya cuma ke pasar, sejam doang. Terus keluar jurus andalannya.", "scene": "rumah_budi", "params": {"time": "pagi", "weather": "cerah", "carport": "mobil", "mobil": "putih"}, "focus": "pagar", "motion": "orbit", "budi": {"action": "garuk_kepala", "baju": "santai"}, "people": {"type": "pak_agus", "count": 1, "action": "menunjuk"}, "events": [{"type": "keringat", "at": 3}], "bubbles": [{"who": "orang", "text": "Namanya juga tetangga, Bud!", "at": 8}, {"who": "dimas", "text": "...iya, Pak", "at": 10}], "signs": [], "mood": "canggung", "sfx": []}],
        "captions": {"tiktok": "Pinjem sejam katanya... #tetanggakokgitusih #tetangga #relate", "instagram": "...", "youtube_title": "Tetangga Pinjem Mobil Sejam #shorts", "youtube_description": "..."},
        "thumbnail": {"shot": "hook", "title": "PINJEM|BENTAR|DOANG", "hl": 3, "sub": "Part 1"},
        "konflik": {"judul": "Mobil Pinjaman", "lawan": "Pak Agus", "selesai": False, "cliff": "Sejam versi Pak Agus berapa lama?"},
        "utang": {"pinjam": ["Mobil"], "kembali": []}}
    arsip_txt = '\n'.join('  - ' + a for a in arsip) or '  - (belum ada)'
    cm = ''
    if comment:
        cm = f"""== KOMENTAR PENONTON (tebakan untuk cliffhanger kemarin) ==
@{comment['akun']} menulis: "{comment['text']}"
Komentar tampil di layar di shot 1. Di shot 1 Budi menyebut nama akunnya (tanpa @, seperti diucapkan) dan tebakannya, lalu cerita menjawabnya (boleh benar, boleh meleset dengan twist). Jangan mengejek penonton; kalau kasar/SARA/politik ambil ide umumnya saja.
"""
    fixed = ''
    if fixed_texts:
        fixed = 'SUARA SUDAH DIREKAM. Pakai PERSIS kalimat berikut sebagai field text, satu baris = satu shot, urutan sama, jangan ubah satu huruf pun; tugasmu hanya merancang adegannya:\n' + '\n'.join(f'{i + 1}. {t}' for i, t in enumerate(fixed_texts)) + '\n'
    fb = ('PERBAIKI MASALAH BERIKUT DARI VERSI SEBELUMNYA:\n' + feedback + '\n') if feedback else ''
    ar = f'ARAHAN TAMBAHAN DARI PEMILIK CHANNEL (ikuti): {arahan}\n' if arahan else ''
    return f"""{BIBLE}

== ARSIP ARC YANG SUDAH TAYANG (jangan diulang) ==
{arsip_txt}

{konflik_block(konflik)}
{extra}{cm}{ar}{fixed}{fb}
== STRUKTUR PART (episode #{n}) ==
- {cfg('shots_min', 6)}-{cfg('shots_max', 8)} shot, total {cfg('words_min', 85)}-{cfg('words_max', 115)} kata (±45 detik). Tiap shot 1-2 kalimat pendek, satu lokasi.
- Shot 1 = HOOK 0-5 detik: langsung konflik/kejadian aneh, tanpa salam, tanpa "di part sebelumnya".
- Shot tengah = eskalasi dengan tangga kejadian, minimal satu momen kontras batin Budi vs senyumnya di luar (bubbles who "dimas" yang sopan, text batin yang meledak).
- Shot terakhir = CLIFFHANGER (atau twist penutup di part terakhir): kalimat menggantung 5-15 kata. Jangan tulis "bersambung" atau ajakan komen; sistem menambahkannya.
- Minimal 3 event komedi di seluruh part (kaget, zoom, keringat, freeze, marah, melongo, krik, tepuk). Satu "freeze" per part disarankan dengan text lucu, mis. "Budi, 32 tahun, gak enakan sejak lahir".

== GAMBAR HARUS SAMA DENGAN KALIMAT (WAJIB) ==
Penonton harus paham tanpa suara. Tiap shot: siapa melakukan apa (budi.action + people), di mana (scene + focus + params), kapan (at = indeks kata mulai 0 di field text, sinkron dengan kata pemicu).
- Budi tampil di hampir semua shot (field "budi"; null hanya untuk shot jendela/establishing).
- Tempat yang sama = scene + params SAMA PERSIS (kontinuitas). params.carport di rumah_budi harus logis dengan cerita (mobil sedang dipinjam = kosong; motor Pak Agus nyerobot = motor_agus).
- Mobil Budi pergi dipinjam = event mobil_pergi pada kata pemicunya; mobil pulang = mobil_datang; Pak Agus gedor pagar = event gedor; malam Pak Agus mengintip = scene rumah_budi focus jendela time malam + event mata_merah.

== TAMPILAN LAYAR PER SHOT ==
- headline (maks 4 kata, huruf besar) yang menggambarkan kejadian di shot itu, beda tiap shot.
- kenalan (opsional, maks 2 per part, hanya saat tokoh pertama kali muncul di arc): {{"nama": "PAK AGUS", "peran": "maks 4 kata"}}.
- jam (opsional) "21.30" untuk lompatan waktu; place (opsional) nama tempat singkat.
- hp (opsional): {{"dari": "Pak Agus|Rani|Bu Tini|Grup Komplek|...", "mode": "chat", "pesan": "maks 9 kata", "balas": "balasan Budi maks 9 kata"}}; saat hp dipakai budi.action main_hp.
- suasana (opsional): "tegang" atau "kilas_balik".
- suara (SUARA PER TOKOH, maks 2 shot per part): isi "pak_agus" / "bu_tini" / "rani" bila SELURUH text shot itu adalah ucapan langsung tokoh itu (tanpa tanda kutip, tanpa "katanya"), mis. text "Namanya juga tetangga, Bud! Masa gitu aja itung-itungan?" + suara "pak_agus". Shot lain kosong = suara Budi. Ucapan tokoh di shot itu jangan diulang di balon kata.
- mobil dengan pengemudi: params.sopir di rumah_budi / gerbang_tol (siapa yang terlihat menyetir mobil Budi).

== PUSTAKA ADEGAN 3D (pilih scene + params dari opsi) ==
{catalog_text()}

- budi.action: {'|'.join(a for a in cat['dimas_actions'] if a not in ('antar_makanan', 'angkut_barang', 'bonceng', 'ngetem', 'tidur_motor', 'tambal_ban', 'isi_bensin', 'serah_makanan', 'nyari_alamat'))}. budi.baju: santai|sarung|kemeja|batik|kaos. budi.where = salah satu focus scene (opsional).
- people.type: {'|'.join(CAST)}; people.action: {'|'.join(cat['people_actions'])}; people.count 0-3 (tokoh tetap count 1, keluarga_agus count 2).
- bubbles (maks 2 per shot, maks 6 kata, boleh digit): who = dimas (Budi)|orang|orang2|semua; "orang" butuh people.count >= 1.
- events komedi: {'; '.join(f'{k} = {v}' for k, v in cat['comedy_events'].items())}; plus guncang, kilat. (Di sini "Dimas" pada daftar event berarti tokoh utama, yaitu Budi.)
- motion kamera: {'|'.join(cat['motions'])} ("travel" butuh focus2 + travel_at); mood musik: {'|'.join(cat['moods'])}; sfx (maks 3): {'|'.join(cat['sfx'])}.

CAPTION: tiktok (≤150 huruf + 4-6 hashtag termasuk #tetanggakokgitusih), instagram (hook + 2 kalimat + ajakan tebak di komentar + hashtag), youtube_title (≤70 huruf, diakhiri #shorts), youtube_description (2 kalimat + 3 hashtag).
THUMBNAIL: title 2-3 baris pendek dipisah "|" (huruf besar, ≤14 huruf/baris), hl = nomor baris berwarna, sub = "Part N".
KONFLIK: judul (maks 5 kata, sama dengan arc yang berjalan), lawan, selesai (true/false), cliff (pertanyaan maks 6 kata diakhiri "?", kosong bila selesai).

Balas HANYA JSON valid dengan bentuk seperti contoh ini (isi lengkap semua shot, jangan pakai "..."):
{json.dumps(example, ensure_ascii=False, indent=1)}
"""
