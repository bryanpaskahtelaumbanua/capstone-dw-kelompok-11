# AI_LOG — <Nama tim>

Satu baris per pemakaian AI yang bermakna (ChatGPT, Claude, Copilot, Bravais, dan sejenisnya).
Ringkas dan jujur; transkrip penuh tidak diminta. Yang dinilai bukan "pakai AI atau tidak",
melainkan "mengerti atau tidak" — isi kolom terakhir dengan apa yang Anda ubah dari keluarannya.

| Tanggal | Siapa (NIM) | Alat | Untuk apa | Apa yang diubah dari keluarannya |
|---|---|---|---|---|
| 2026-11-03 | 12345678 | Copilot | kerangka DataLoader | ganti normalisasi, tambah seed worker |
| 2026-11-20 | 124450007 | Deepseek | Membantu membuat skrip pembaca arsip WDI | Menyesuaikan filter dari `Country=="IDN"` menjadi `Country in ("IDN", "Indonesia")` karena struktur JSON asli berbeda |
| 2026-11-21 | 124450003 | Claude | Pembaca BPS (CSV dan JSON) dan ujinya | Pencari berkas diperbaiki setelah manifest asli ternyata dict datar {path: sha256}, dan kolom periode CSV ternyata periode, bukan turtahun. Jumlah baris, periode, hash, dan uji silang CSV vs JSON saya jalankan sendiri pada data asli. |
| 2026-11-21 | 124450003 | Claude | Pembaca WDI | <ISI jujur: ada atau tidak ada perubahan kode>; saya memeriksa jumlah rekaman dan baris per berkas dan hash terhadap MANIFEST. |
| 2026-11-21 | 124450003 | Claude | Pembaca ILOSTAT, DSD, dan pemetaan triwulan | struktur_dsd ditambah setelah isi DSD asli saya tempelkan karena kamus kode pertama hanya menemukan 1 simpul. Saya memeriksa 17 komponen DSD cocok dengan kolom CSV dan 2.661 baris FREQ=Q terpetakan. |
| 2026-11-21 | 124450003 | Claude | Penyatuan src/ekstraksi/__init__.py dan metrik | Placeholder NIM = "nim" dan variabel yang belum didefinisikan (df_ilostat, n_baris) saya perbaiki; metrik ekstraksi dipisah dari Silver. Saya menjalankan python pipeline.py sampai ekstraksi selesai. |
| 2026-11-21 | 124450003 | Claude | Log keputusan ekstraksi | Id disesuaikan dengan log tim, dan angka diganti dengan keluaran asli. |
| 2026-11-25 | 124450081 | Claude | aturan satu nilai per sel Gold, src/gold/pilih.py (#25) | menyalin aturan dari kode lama agar panel identik (dibuktikan equals True, 1939 x 7); tidak memasukkan aturan sumber kanonik karena tidak pernah ada di kode lama; menulis ulang baris log agar sesuai kode |
| 2026-11-26 | 124450003 | Claude | Tabel nasional Gold (nasional.py) | Nama rincian keseluruhan ILO ditetapkan dari daftar rincian di Silver asli, bukan dugaan, dan saya membuktikan empat versi usia 15+ identik sebelum memilih. Mode laporan dan klon bersih saya jalankan sendiri. |
| 2026-11-28 | 124450081 | Claude | revisi #25: aturan snapshot dan periode eksplisit | menambah aturan periode; menguji dengan Silver tiruan; memperbaiki angka nasional 5556 menjadi 61 (salah hitung di skrip) |
| 2026-11-28 | 124450007 | Claude | Membantu membuat skrip `tabel_nasional.py` dan menyelesaikan merge conflict laporan | Menambahkan fungsi `np.where` untuk mengategorikan selisih dan menyusun ulang laporan tim agar strukturnya rapi |
| 2026-11-30 | 124450081 | Claude | bukti eksekusi pipeline Gold | menemukan gold.jalankan() jadi kode mati setelah merge tabel nasional dan memperbaikinya; menambah print ringkasan di simpan(); memperbarui angka ke 7572 baris (ada WDI 77) |
| 2026-12-06 | 124450007 | Deepseek | Meminta saran format laporan individu dan menyusun draf laporan | Menyesuaikan isi laporan dengan data asli dari metrics (selisih 1.5335) dan menambahkan penjelasan kegagalan filter WDI |
| 2026-12-06 | 124450003 | Claude | Kerangka laporan tim dan laporan perorangan | <ISI jujur: apa yang saya tulis ulang, periksa, dan ganti>. |