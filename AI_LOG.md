# AI_LOG — <Nama tim>

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-03 | 12345678 | Copilot | kerangka DataLoader | ganti normalisasi, tambah seed worker |
| 2026-11-25 | 124450081 | Claude | aturan satu nilai per sel Gold, src/gold/pilih.py (#25) | menyalin aturan dari kode lama agar panel identik (dibuktikan equals True, 1939 x 7); tidak memasukkan aturan sumber kanonik karena tidak pernah ada di kode lama; menulis ulang baris log agar sesuai kode |
| 2026-11-28 | 124450081 | Claude | revisi #25: aturan snapshot dan periode eksplisit | menambah aturan periode; menguji dengan Silver tiruan; memperbaiki angka nasional 5556 menjadi 61 (salah hitung di skrip) |
| 2026-11-30 | 124450081 | Claude | bukti eksekusi pipeline Gold | menemukan gold.jalankan() jadi kode mati setelah merge tabel nasional dan memperbaikinya; menambah print ringkasan di simpan(); memperbarui angka ke 7572 baris (ada WDI 77) |
| 2026-11-20 | 124450007 | Deepseek | Membantu membuat skrip pembaca arsip WDI | Menyesuaikan filter dari `Country=="IDN"` menjadi `Country in ("IDN", "Indonesia")` karena struktur JSON asli berbeda |
| 2026-11-28 | 124450007 | Claude | Membantu membuat skrip `tabel_nasional.py` dan menyelesaikan merge conflict laporan | Menambahkan fungsi `np.where` untuk mengategorikan selisih dan menyusun ulang laporan tim agar strukturnya rapi |
| 2026-12-06 | 124450007 | Deepseek | Meminta saran format laporan individu dan menyusun draf laporan | Menyesuaikan isi laporan dengan data asli dari metrics (selisih 1.5335) dan menambahkan penjelasan kegagalan filter WDI |