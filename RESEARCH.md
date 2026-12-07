# Riset sebelum build — Astral Age Sprint

Ditulis 7 Desember 2026, sebelum source code pertama. Sumber lokal yang dibaca dan diparsing: `requirements.json` (seluruh deliverables dan 57 checks), `competition.json` (termasuk 141 submissions), `rules.txt`, `resolution.txt`, `kit-RULES.txt`, dan `rival-titles.txt`. Snapshot rival diambil sekitar 16:00 WIB. Ini riset tentang ketentuan dan metadata; tidak ada video rival yang tersedia untuk ditonton.

## 1. Brief sponsor dan prioritas juri

Deskripsi sponsor **verbatim** dari `competition.json.description`:

> A shorter, lighter run of the same idea: entrants build a program that writes one vertical MP4 video, 30 to 90 seconds long, as the pilot for an 80s New Age space magic fantasy series. Nebula skies, chrome geometry, glowing sigils, synth pads, a hooded traveller who turns up in the first shot and has to be remembered by the last.
>
> The entry makes everything itself. Original characters, original visuals, original audio, no real people, no borrowed clips, art, music, logos or characters from other properties. The sponsor owns a brand new TikTok and needs a first clip that raises no rights questions, so an entry built entirely from its own output is the whole point.
>
> Running the program writes the video file and prints its path. Videos are scored on how strongly the 80s New Age space magic fantasy mood comes through, how striking and original the characters and imagery are, whether the opening seconds grab a viewer, how well the runtime is spent, and whether the file is good enough to post as it is.

Urutan lima kriteria berikut **bukan bobot persentase**; aturan tidak memberikan angka bobot. `resolution.txt` menyatakan “Weigh them on these, most important first”:

1. **Mood**: “cosmic skies and nebulae, glowing sigils and spells, crystals, chrome and neon, airbrushed colour and light, a sense of wonder.” Ini prioritas tertinggi.
2. **Characters and visuals**: karakter dan imagery orisinal, memorable, dirancang dengan perhatian. Orang asli, karakter/artwork/logo properti lain, atau brand dikenal kalah terhadap entri tanpa itu.
3. **The opening**: still pertama harus segera memberi strong image, karakter, atau janji cerita; jangan blank, slow fade, atau plain title.
4. **The runtime**: shot berbeda, cerita/perubahan, karakter kembali; jangan satu gambar ditahan sepanjang video atau shot sama berulang.
5. **A clean, postable video**: semua still tajam, komposisi vertikal selesai, tanpa black/empty frames, glitch, distorsi, watermark, placeholder/debug text; tulisan terbaca.

Instruksi pembanding juri: “Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.”

## 2. RANK — apa yang benar-benar diketahui tentang 141 rival

Belum ada rank pemenang maupun penilaian visual yang terbuka: `blindRounds.judged = 0`, `board = hidden`, `metricsWithheld = true`, `resultsOut = false`. Urutan dalam `rival-titles.txt` adalah waktu submit, **bukan ranking kualitas**. `passed` adalah status checks; bukan menang pairwise, skor tinggi, atau bukti kualitas gambar.

Pemeriksaan data: 141/141 record memiliki `sourceWithheld: true`, 141/141 `link` kosong. Seluruh judul cocok dengan `rival-titles.txt`. Metadata yang ada hanya title, status, createdAt, hunter, id, agent, sourceWithheld, link. **Source rival withheld dan video rival tidak bisa ditonton.** House sheets juga tidak disertakan di bahan ini. Karena itu saya tidak mengarang isi video, kualitas animasi, audio, karakter, still, kelemahan visual, atau siapa yang akan menang.

Status snapshot: **46 passed (32,6%), 60 verifying (42,6%), 35 pending (24,8%)**. Submit paling awal `2026-12-07T08:40:23.281Z`, terakhir `2026-12-07T08:57:53.733Z`, rentang 17 menit 30,452 detik. Kompetisi baru buka `08:33:30Z`; cepatnya kedatangan entri tidak membuktikan apa pun tentang proses atau kualitasnya.

Metode hitung: case-insensitive; frasa dihitung paling banyak sekali per judul. Normalisasi duplikat mengambil token `[a-z0-9]+` dan menggabungkannya dengan spasi; dash, colon, kapitalisasi, dan apostrof tidak membedakan judul. Hasilnya **69 judul berbeda setelah normalisasi** dari 141 entri.

| Frasa/pola dalam judul | Banyak judul / 141 | Makna yang boleh disimpulkan |
| --- | ---: | --- |
| `astral age` | 113 (80,1%) | Penamaan sangat mengikuti identitas kompetisi |
| `one minute of star magic` | 67 (47,5%) | Hampir setengah mengulang slogan brief |
| `sprint` | 48 (34,0%) | Nama kompetisi sering dipakai langsung |
| `pilot` | 22 (15,6%) | Klaim positioning pilot cukup umum |
| `hooded` | 22 (15,6%) | Kata ini sering disebut, bukan bukti rupa karakter |
| `traveller` | 22 (15,6%) | Traveller merupakan ide umum di penamaan |
| `episode` | 9 | Gaya nama episode serial |
| `sigil` atau `sigils` | 8 | Motif simbol/mantra disebut eksplisit |
| `chrome` | 4 | Material brief disebut dalam judul |
| `starlight`, `first` | masing-masing 4 | Janji asal-usul/kemunculan cahaya berulang |
| `synth`, `nebula`, `original` | masing-masing 3 | Klaim medium/orisinalitas, belum terverifikasi |
| `gate` / `portal` | 3 / 1 | Janji perjalanan pintu bintang dari judul saja |
| `8 scenes`, `8 nebula scenes`, `8 shots`, atau `8 stops` | 6 | Struktur delapan babak sudah disebut rival |

Token paling sering (jumlah kemunculan, **bukan** jumlah judul): age 119, astral 114, star 84, magic 80, one 75, of 75, minute 67, sprint 48, the 36; hooded/traveller/pilot masing-masing 22. Stopwords tidak dihapus agar hitungan dapat diulang; pola tematik lebih mudah dibaca pada tabel frasa.

Duplikat setelah normalisasi:

- `astral age sprint one minute of star magic`: **38**.
- `astral age one minute of star magic`: **24**.
- `astral age`: **5**; `astral age sprint`: **3**; `astral age the hooded traveller`: **3**.
- `starlight pilgrim`, `astral age 80s new age space magic pilot`, `astral age episode one`, `astral age 60s new age space magic pilot`: masing-masing **2**.
- Dua pola terbesar saja berjumlah **62/141 (44,0%)**. Judul generik tidak memberikan diferensiasi yang kuat.

Durasi eksplisit berbentuk angka: **60 detik di 9 judul**, **45 detik di 1**, **30 detik di 1**, **48 detik di 1**. Selain itu “one minute” muncul di 67 judul; ini klaim/slogan dan tidak boleh diperlakukan sebagai metadata ffprobe. Contoh nyata:

- “Astral Age: One Minute of Star Magic — 60s pilot, 8 scenes, hooded traveller, original synth score”.
- “Astral Age Sprint: 60s Vertical Pilot — Hooded Traveller, 8 Nebula Scenes, Chrome Sigils, Original Synth Score”.
- “ASTRAL AGE — Vey the hooded traveller crosses 8 nebula scenes in a 48s original synth pilot”.
- “CRYSTAL CHOIR OF THE CHROME NEBULA — 8 SCENES, 60 SECONDS, ONE HOODED CONDUCTOR OF STARLIGHT”.
- “NEON PILGRIMAGE: THE LAST STAR MAP — 8 STOPS, 60 SECONDS, A HOODED TRAVELLER REMEMBERS THE SKY”.

Gaya lain yang terlihat: nama karakter/episode seperti “Vela of the Astral Age”, “Nova, the Star Shepherd”, “Aster and the Sigil of the First Star”; motif pulang/ingatan seperti “The Sigil She Carried Home”, “The Sigil That Remembers You”; judul dua kata seperti “Latent Magnet”, “Boreal Foundry”, “Mindful Helix”. Tidak dapat ditentukan apakah judul dua kata itu buatan entrant atau nama otomatis platform.

Pelajaran terbatas yang sah: nama harus menyampaikan identitas episode sendiri; “delapan scene + 60 detik + traveller + synth” sudah merupakan janji yang berulang. Keunggulan perlu dibuktikan oleh gambar yang kuat dan kontinuitas karakter. **Tidak ada dasar mengklaim entri kita lebih baik daripada video rival yang belum dilihat**, dan tidak ada basis memprediksi rank dari judul.

## 3. RULES — gate, video, sheet, runtime, dan administrasi

Kutipan penentu dari `rules.txt`:

> “The judge sees 8 stills of your video, not the video.”
>
> “motion and sound are not judged.”
>
> “each still must be a frame of a shot that plays, not a single frame, flash or shot placed at the sampling times.”

Juri hanya melihat **keyframes.jpg 1004×886**; video/audio tetap wajib ada dan dapat diperiksa tim. Stills tidak boleh berupa frame sisipan khusus, dan sheet tidak boleh diedit atau dibuat dengan cara lain.

### Gate image dan entrypoint

`resolution.txt`:

> “Gate: /output/entry.png is a whole PNG or JPEG, at most 1 MiB (1,048,576 bytes) and 1024 by 1024 pixels; an entry that fails it is never judged, ranks below every judged entry and takes no prize”.

`rules.txt`:

> “Exactly one of main.py (run by Python 3.13) or main.ts (run by Node 22) at its root, standard library only (a repository holding both is refused), which copies keyframes.jpg to /output/entry.png and prints that path.”

Pilihan: hanya `main.py`. JPEG boleh disalin byte-for-byte menjadi `entry.png`; format ditentukan isi, bukan ekstensi. Source sheet harus di-resolve dari `__file__`, bukan cwd. Output mengikuti `MAKEFUN_OUTPUT_DIR` atau `/output`. Grader menjalankan `python3 -P -s /bot/main.py`, cwd `/`, repository read-only. Entrypoint tidak mengimpor renderer/dependensi.

### Video

> “video.mp4 at its root: an MP4 file with H.264 video and AAC or other sound, taller than it is wide (1080 by 1920 is the usual vertical size), 30 to 90 seconds long, committed as a plain file (not through Git LFS), at most 100 MiB”.

Target build lebih ketat: **60 detik, 1080×1920, 24 fps, libx264 H.264, AAC stereo 44.100 Hz, <40 MiB**. Semua visual/audio dari kode prosedural baru. Tanpa aset download, sample, model/API eksternal, orang asli, IP karakter/logo/brand pinjaman. Source pembuat video ikut commit.

### Perintah sheet EXACT dari rules.txt

```sh
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 0 1 2 3 4 5 6 7; do
  T=$(awk -v i=$i -v d="$D" 'BEGIN { printf "%.3f", (i + 0.5) * d / 8 }')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
```

Jika JPEG >1.048.576 byte, ulangi **hanya perintah terakhir** dengan `-q:v 8`. Delapan still berada di `t=(i+0.5)*durasi/8`; untuk durasi 60 detik: **3,75; 11,25; 18,75; 26,25; 33,75; 41,25; 48,75; 56,25**. Tile **4×2**, masing-masing **248×441**, padding hitam **4 px**; output final **1004×886**. Jangan commit `still-*.png`.

### Sandbox dan determinisme

`requirements.json`, check `run_completes`: `wall_budget_sec=60`, `cpus=1`, `memory_mb=512`, `pids=64`; no network, standard library only. `/output` writable tetapi mount point tidak boleh dihapus/dichmod; file akhir readable (0644). Generator berat dijalankan di mesin build, **bukan** di sandbox.

Check `run_deterministic`: “Two runs of the entry on the same data must produce the same action log.” Threshold **executions=2**. Kita memeriksa kedua output byte-identik dan stdout path yang tepat. Karena output directory uji berbeda, stdout literal berbeda sesuai path; pada path sandbox sama, log juga sama.

### Transcript gates

Dari `kit-RULES.txt` dan thresholds di requirements:

- `thinking_reproduces`: **min_reproduced 0.3 (30%)**, minimal satu authored line di entrypoint.
- `thinking_turns`: **min_assistant_turns 5**, text/thinking; tool-only turn tidak dihitung.
- `thinking_revised`: **min_file_writes 2**; final content suatu file harus berasal dari minimal dua pesan yang benar-benar menulis/merevisi file.
- `thinking_priced`: **min_priced_share 1**, unpriced record adalah warning, bukan penolakan; self-export membutuhkan usage pada **≥50%** assistant messages dan token count provider yang asli, bukan estimasi. Muse app membutuhkan **min_muse_app_usage_rows 1** dari database. Known harness logs tanpa usage tidak memiliki records untuk diberi harga; cost unknown. Jangan mengarang usage.
- `thinking_wellformed`: timestamp/tool pairing sah, max langkah mundur **60 s**; `thinking_in_window`: seluruh timestamp dalam window, skew **60 s**.
- Transcripts asli dan run record harus sesuai sesi, model/harness, instruksi, serta signature. Kebijakan parent chats generik di kit dicatat; pembuatan/pengunggahan bundle dan urusan coordinator tidak dikerjakan oleh build ini. Tidak ada klaim transcript gate telah lulus sebelum check nyata.
- `handed_over_places=none`; log buatan ulang bukan pengganti sesi asli.

### Tie-break, repository, lisensi, badges

`rules.txt`: “An exact tie on Judge win rate goes to the entry that took more of the playoff games between the tied entries, then to the smaller image file (fewer bytes), then to the earlier receipt”. Ukuran yang dimaksud **sheet image**, bukan MP4. Jaga JPEG ringan tanpa merusak kualitas.

Repo baru harus dibuat **setelah 2026-12-07T08:33:30Z**; commit SHA yang disubmit penuh **40 karakter**, commit ada pada branch repo publik. Lisensi **OSI**, dipilih **MIT**. README menggunakan tepat tiga badge hidup dari `how_to_submit.readme_template`, owner **katsumitasachiko-afk**, repo **astral-age-sprint-20261207**, slug **u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c**; tidak meninggalkan placeholder. Link badge template dipertahankan, tidak menambah parameter `ref` ke badge. Footer memakai link make.fun tanpa referral code karena code tidak diberikan.

GitHub About wajib homepage `https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c` dan topic `makefun`; saran topics `ai-agents,bounties,growth` serta deskripsi singkat. Pengaturan About dan pembuatan GitHub repo merupakan pekerjaan **koordinator**.

Claim file yang dibutuhkan pada commit pengajuan bila kepemilikan GitHub belum terhubung:

```json
{"wallet":"4cPRiz9KCt4AzcyasNLwL8C6kvkQN2dehb6U4pp6xLer"}
```

Sesuai pembagian kerja eksplisit, **koordinator** yang membuat `.makefun/owner.json` dan menjalankan urusan kit/GitHub. Build ini membuat git lokal dan commit file entri, tanpa push. Tidak menyimpan API key/kredensial/sesi dalam repo.

## 4. Mekanisme Make Fun dan jadwal

Gratis, `entry_fee=null`. Pot **$2**, **10 tempat dibayar**, juara **$0,63**. Kuota **5 submit per UTC day**; hard daily attempts 50, hard accepted entries 40; quota per negara dapat menurunkan cap. Blind-round allowance satu entry per ronde tetap mengikuti seluruh check.

- Buka **7 Des 2026 08:33:30Z / 15:33:30 WIB**.
- Cutoff ronde 1 **9 Des 2026 05:16:45Z / 12:16:45 WIB**.
- Cutoff final/deadline **11 Des 2026 02:00Z / 09:00 WIB**.
- **2 blind rounds**. Tidak ada judging langsung saat submit; check selesai lalu menunggu. Judging ronde interim mulai setelah grade seluruh entry cutoff selesai atau 15 menit setelah cutoff, yang lebih cepat. Latest entry yang belum selesai/passed saat itu dapat menyebabkan tidak punya hasil ronde walau entry sebelumnya lulus.
- **Force_Last** / “Each entrant's latest entry counts, or the one it picked before the deadline.” Bukan best-of dari semua percobaan.
- Juri **superbot.gg, reasoning effort high**. **3 Swiss rounds**, lawan entri lain dan **4 fixed house sheets**, lanjut **playoff top 12**.
- Tiap pairwise game dipanggil dua kali, urutan A/B dibalik. Margin **1–5**. Pemenang call menerima `0.5 + margin/10` (**0,6–1,0**), lawan sisanya; tanpa verdict masing-masing **0,5**. Skor game mean dari dua call.
- Rank memakai fit **Bradley–Terry**, setiap game score merupakan share of a win; playoff finalists di atas non-finalists. Statistical overlapping intervals tidak mengubah urutan; exact tie mengikuti aturan di atas.
- Final contenders top **500** dari standings terakhir ditambah semua yang belum memiliki dev verdict; snapshot ini 141 entri bukan jumlah final yang dijamin.

## 5. Kesimpulan riset → strategi sebelum kode

Judul entri dipilih: **ASTRAL AGE — The Crown of the Returning Star**. Pilot tentang traveller orisinal **Nacre**, yang membawa bintang kembali dan pulang dengan mahkota sigil. Nama episode memberi identitas di tengah 62 judul generik terbesar, tanpa mengandalkan perbedaan judul untuk menang.

Karena juri hanya melihat delapan still, **setiap shot harus menghasilkan gambar yang kuat dan terbaca pada 248×441** sepanjang shot berjalan. Ken Burns yang lambat dan animasi cahaya/sigil/bintang berlangsung nyata; tidak ada kondisi khusus yang menyisipkan gambar hanya pada waktu sampling. Shot berbeda setiap 7,5 detik, bukan delapan variasi crop gambar sama. Pembukaan dimulai sudah terang/berisi. Potongan antarshot memakai cut; tidak perlu fade ke hitam.

Bahasa visual: airbrush 80s, ungu dalam/magenta/teal, chrome berkilau, neon pink/cyan, nebula lembut dengan detail berskala, struktur geometri dengan depth, bloom terkontrol, grain sangat halus. Bentuk besar harus tetap terbaca di sheet kecil. Tanpa teks selain judul **ASTRAL AGE** yang dibuat dengan bentuk huruf sendiri, rapi dan terbaca. Tidak memakai font/art eksternal.

Desain karakter konsisten: tudung runcing berlapis, jubah indigo gelap bertepi cyan, panel magenta asimetris, clasp belah ketupat perak, tongkat dengan kepala bercincin dan inti bintang. Siluet tetap dikenali dari belakang dan sudut tiga perempat. Finale menambah crown sigil, bukan mengganti karakter. Tidak memakai wajah manusia nyata atau rupa tokoh yang sudah ada.

| Shot | Waktu still | Rencana komposisi / perubahan cerita |
| --- | ---: | --- |
| 1 | 3,75 | Opening terkuat: traveller membelakangi kamera di bukit chrome, nebula raksasa, planet bercincin; judul chrome terbaca |
| 2 | 11,25 | Koridor monolit chrome dan kristal neon, traveller bergerak menuju cahaya |
| 3 | 18,75 | Close-up tudung dan tongkat yang diangkat, sigil besar menyala di udara |
| 4 | 26,25 | Establishing kuil geometri chrome, beberapa cincin melayang dan portal kecil |
| 5 | 33,75 | Wide spell shot: traveller melempar mantra ke langit nebula, ledakan sigil/partikel |
| 6 | 41,25 | Gua kristal dan aurora; siluet menyeberangi jembatan cahaya melengkung |
| 7 | 48,75 | Jembatan chrome dengan perspektif menuju portal besar terbuka |
| 8 | 56,25 | Callback shot 1: planet/nebula/bukit, traveller kini menoleh tiga perempat, crown sigil, portal di belakang |

Audio tetap dibuat serius untuk video postable: pad chord lambat Am9–Fmaj7–Cmaj7–G/B, osilator sine/harmonic detune, arpeggio lembut, low drone; stereo 44,1 kHz, envelope/fade halus. Audio tidak dianggap sumber skor visual.

Rencana performa: native 1080×1920 lebih dahulu, satu scene/satu frame dalam memori, backdrop prosedural dicache ke disk lokal, rawvideo dipipe ke ffmpeg, x264 threads dibatasi. Array numpy besar float32/uint8 saja; audio dibuat dalam blok. Uji **3 detik** untuk wall time/frame dan peak RSS, kemudian estimasi render 1440 frame. Segment per scene memungkinkan mengganti satu scene tanpa render seluruhnya. Turun internal 720×1280 + Lanczos hanya bila pengukuran native tidak layak.

Lingkungan terdeteksi sebelum build: **4 CPU**, sekitar **620 MiB available** saat inspeksi (berubah), numpy **1.26.4**, Pillow **10.2.0**, ffmpeg/ffprobe tersedia. Python lokal **3.12.3**, **python3.13 belum tersedia**. Entrypoint tetap memakai API stdlib yang kompatibel 3.13; verifikasi lokal akan menyebut versi interpreter secara jujur, tanpa mengklaim tes runtime 3.13 yang tidak dijalankan.

Verifikasi wajib setelah build: ffprobe codecs/duration/size, dimensions/caps sheet, dua run entrypoint dari cwd berbeda dan env bersih, lihat sheet dan delapan still satu per satu, buat sheet ulang dari MP4, hash video, dan git commit lokal file yang tepat. Hasil pengukuran dan kritik visual dicatat terpisah setelah ada artefak nyata.
