# Tetangga Kok Gitu Sih?! 🏠🚗

Serial animasi komedi vertikal (TikTok / Reels / Shorts), **POV Budi**, ±45 detik per part.
Setiap konflik (arc) berjalan 3–5 part dan setiap part ditutup dengan cliffhanger.
Mesin animasinya sama dengan Dimas Narik: kartun 2D di dunia 3D, kamera bergerak, caption satu kata, balon kata, dan efek komedi.

```
Actions › "Tetangga Kok Gitu Sih - Part Berikutnya" › Run workflow
        │
        ▼  Gemini menulis part berikutnya (otomatis lanjut dari part terakhir)
        ▼  suara Budi: rekam sendiri (upload MP3) atau TTS otomatis
        ▼  render 3D paralel
        ▼  tab Releases › "Tetangga Kok Gitu Sih?! #N" berisi MP4, thumbnail, caption
```

## Tokoh tetap
| Tokoh | Kode adegan | Sifat |
|---|---|---|
| **Budi** (POV, narator "gue") | `budi` | gak enakan, sabar di luar, batinnya meledak; polo biru |
| **Pak Agus** | `pak_agus` | tetangga No. 14, muka tembok, jago gaslighting, "namanya juga tetangga" |
| **Bu Tini** | `bu_tini` | istri Pak Agus, kompor, nyinyir, daster pink |
| **Rani** | `rani` | istri Budi, realistis, gampang kesal lihat Budi terlalu baik |
| Pak Agus + Bu Tini berdua | `keluarga_agus` | `count 2`, balon `orang` = Pak Agus, `orang2` = Bu Tini |

Lokasi utama adalah adegan **`rumah_budi`**: rumah Budi (No. 12) dan rumah Pak Agus (No. 14) yang berdempetan, lengkap dengan carport, pagar, tembok pembatas, jemuran, dan jalan komplek.
Event khusus: `mobil_pergi`, `mobil_datang`, `gedor` (pagar digedor), `mata_merah` (mata menyala di jendela Pak Agus), `lampu`, `kilau`.

## Pasang (sekali saja)
1. **Settings › Actions › General › Workflow permissions** → pilih **Read and write permissions**.
2. **Settings › Secrets and variables › Actions** → tambahkan secret **`GEMINI_API_KEY`** (dari Google AI Studio).
3. Opsional: secret `ELEVENLABS_API_KEY` + `ELEVENLABS_VOICE_ID`, dan variable `TTS_PROVIDER` (`edge` / `gemini` / `elevenlabs`) serta `TTS_VOICE`.

## Membuat part berikutnya
Buka **Actions › Tetangga Kok Gitu Sih - Part Berikutnya › Run workflow**.

| Kolom | Isi |
|---|---|
| suara | `upload_mp3`: naskah dibuat dulu dan muncul **Issue** berisi teks yang harus direkam. Upload MP3-nya ke `studio/episodes/epNNN/`, lalu *Commit changes*; video dibuat otomatis. `tts`: suara otomatis dan video langsung jadi. |
| episode | kosongkan supaya otomatis. Isi nomor untuk merender episode tertentu (mis. `1` + `tts`). |
| arc_baru | `ya` = mulai konflik baru walaupun arc sekarang belum tamat |
| ide | ide konflik untuk arc baru, mis. *Pak Agus numpang colok listrik buat kulkas* |
| arahan | arahan khusus untuk part ini |
| akun + komentar | tebakan penonton untuk cliffhanger kemarin; tampil di awal video dan dijawab di cerita |

**Aturan lanjut otomatis:** kalau part terakhir belum tamat, part berikutnya melanjutkan arc yang sama. Part terakhir arc (default 4, arc pertama 5) wajib menutup konflik dengan balas dendam Budi yang cerdik dan legal. Setelah arc tamat, run berikutnya membuka arc baru: idenya diambil dari kolom `ide`, atau Gemini memilih ide yang belum pernah dipakai.

## Episode awal (sudah ada)
Arc **"Mobil Pertama"**, Part 1–4, ada di `studio/episodes/ep001` sampai `ep004`. Isinya: `episode.json`, `script.md` (tabel adegan), `rekam_epNNN.txt` (teks rekaman), dan `captions.md`.
Untuk membuat videonya, rekam teks di `rekam_ep001.txt` lalu upload MP3-nya ke `studio/episodes/ep001/`. Cara lain: Run workflow dengan `episode = 1` dan `suara = tts`.
Part 5 (penutup: rencana balas dendam Budi) ditulis otomatis setelah itu.

## Struktur
```
studio/
  config/channel.json     nama channel, handle, jumlah kata/shot, part per arc, suara TTS
  engine/                 mesin animasi (Remotion + three.js); adegan di engine/src/scenes/
  pipeline/tetangga.py    otak serial: pilih pekerjaan, tulis part berikutnya
  pipeline/prompts.py     "bible" serial + prompt Gemini (POV Budi)
  pipeline/video.py       suara → timing → render paralel → Release
  episodes/epNNN/         naskah & status tiap part
```
Ganti handle TikTok, nama, atau ajakan di akhir video lewat `studio/config/channel.json`.
