# Laporan tim — Kelompok 11_DW_RB, Kasus 11 Pengangguran Terbuka (SDG 8.5.2)

Satu dokumen bersama, enam bagian. Angka harus dapat ditarik ulang dari `data/silver`, `data/gold`,
dan `log-keputusan.csv` yang sudah di-*commit*.

## Ringkasan
Kasus 11 menganalisis indikator Tingkat Pengangguran Terbuka (SDG 8.5.2) pada seri utama BPS (`var543`, 38 provinsi dan nasional, 1986–2026-02) serta 5 seri pembanding nasional dari WDI dan ILOSTAT (`SL.UEM.TOTL.ZS`, `SL.UEM.TOTL.NE.ZS`, `SDG_0852_SEX_AGE_RT`, `SDG_0852_SEX_DSB_RT`, `UNE_DEAP_SEX_AGE_RT`). Seluruh 14 berkas mentah tervalidasi SHA-256 dan diseragamkan menjadi 7.572 baris observasi valid pada lapisan Silver (`data/silver/silver.parquet`).

## Data dan lineage
*(Draf — dilengkapi pada Sprint 2–3 bersama komponen Ekstraksi)*

## Masalah data dan penanganannya

| ID Log | Kategori Masalah | Seri Terdampak | Temuan & Jumlah Terdampak | Keputusan Penanganan | Alternatif yang Ditolak |
|---|---|---|---|---|---|
| `K-001` | Pemekaran wilayah | Semua (`var543`) | Perubahan jumlah provinsi sejak 1986 hingga susunan 38 provinsi tahun 2025 (`1100` s.d. `9700`). | Menyeragamkan kode wilayah ke susunan 38 provinsi tahun 2025; provinsi pemekaran memakai data sejak tahun berdiri dan provinsi induk dibiarkan apa adanya. | Menggabungkan provinsi baru ke induk dengan bobot penduduk atau membuang provinsi pemekaran. |
| `K-002` | Granularitas level & periode campur | `var543` | Terdapat 61 baris agregat nasional (`9999` Indonesia) tercampur dengan 1.939 baris provinsi, serta periode campur (`Tahunan`, `Februari`, `Agustus`). | Memisahkan baris nasional (`9999`) dari grid 38 provinsi dan mempertahankan periode asli (`YYYY`, `YYYY-02`, `YYYY-08`) di Silver tanpa merata-ratakan. | Menggabungkan baris nasional ke grid provinsi atau merata-ratakan Februari dan Agustus menjadi tahunan di Silver. |
| `K-003` | Kekosongan struktural vs *missing* | `var543` | Dari 379 sel kosong pada grid 38 provinsi × periode, 378 sel merupakan kekosongan struktural sebelum provinsi pemekaran berdiri atau sebelum seri terbit. | Membedakan kekosongan struktural (belum terbentuk/terbit) dari *missing value* operasional dan hanya menyimpan observasi valid di Silver. | Menganggap seluruh 379 sel kosong pada grid sebagai *missing value* seragam. |
| `K-004` | Ketidaksesuaian satuan & kode SDG | Semua (6 seri) | Satuan mentah berbeda antar-sumber (`Persen` BPS, `PT` ILOSTAT, `None` WDI) serta kode SDG WDI kosong (`—`) di katalog awal (7.572 baris). | Menyeragamkan seluruh satuan menjadi `persen` dan menetapkan kode SDG `8.5.2` pada `SL.UEM.TOTL.ZS` dan `SL.UEM.TOTL.NE.ZS` sesuai metadata WDI. | Membiarkan satuan heterogen atau membiarkan kode SDG kosong di katalog. |
| `K-005` | Duplikasi format sumber BPS | `var543` | Berkas `sdg8_tpt.csv` (2.000 baris) dan `json/sdg8_tpt.json` (2.000 baris) terbukti 100% identik (0 selisih nilai maupun periode). | Menggunakan berkas CSV BPS terstruktur sebagai sumber Silver (`bps/2026-10-17/sdg8_tpt.csv`) sehingga mengeliminasi 2.000 baris duplikat JSON. | Memuat kedua format CSV dan JSON BPS sekaligus ke tabel Silver. |
| `K-006` | Encoding dimensi, triwulan, & nilai null | Seri ILOSTAT & WDI | Rincian dimensi `SEX`, `AGE`, dan `DSB` ILOSTAT belum ter-encode (94 kombinasi unik di Silver), frekuensi tahunan (`A`) bercampur triwulanan (`Q`), serta terdapat 281 observasi bernilai `null`. | Meng-encode dimensi rincian (`SEX|AGE` dan `SEX|DSB`), memisahkan format `tahun` (`YYYY`) dan `triwulan` (`YYYY-Q1..Q4`), serta membuang 281 baris `null` sesuai skema Silver. | Mengabaikan rincian dimensi (menyebabkan bentrok kunci unik Silver) atau menyimpan nilai `null`. |

*Catatan deteksi anomali (`reports/profil/daftar_calon_anomali.csv`): ditemukan 79 calon anomali pada `var543` berdasarkan metode IQR dan Z-score (ditandai pada tahap profil tanpa mengubah nilai mentah, untuk diklasifikasikan lebih lanjut pada tahap pembersihan dan rekonsiliasi).*

## Integrasi dan rekonsiliasi
*(Kartu #33 ? disusun dari `data/silver/silver.parquet` [7.572 baris], `data/gold/panel.parquet` [1.939 baris, 38 provinsi], tabel nasional Gold `data/gold/tabel_nasional.csv` / `data/gold/tabel_nasional.parquet` [245 baris, pembangkit: `src/gold/nasional.py`], serta tabel rekonsiliasi lebar `results/124450007/tabel_nasional.csv` [47 baris tahunan, pembangkit: `src/skala/tabel_nasional.py`])*

### 1. Skema Integrasi Lapisan Gold, Sumber Tabel Rekonsiliasi, dan Kunci Penggabungan
Integrasi pada lapisan Gold memisahkan secara ketat dua tingkat granularitas agar tidak terjadi agregasi ganda maupun percampuran unit analisis (`K-002`, `K-023`, `K-032`, `K-033`):
1. **Panel Provinsi (`data/gold/panel.parquet` ? Kartu #26, pembangkit `src/gold/panel.py`)**: Dibentuk dari seri utama BPS `var543` tingkat provinsi (`wilayah_kode != 9999`, 38 provinsi susunan 2025 sesuai `K-001`) melalui operasi `.pivot()` ketat pada kunci unik `(wilayah_kode, nama_wilayah, periode)`. Sebanyak **1.939 baris** panel terbentuk (mempertahankan granularitas periode asli `YYYY` untuk 1986?2004 dan `YYYY-02`/`YYYY-08` untuk 2005?2026-02 sesuai `K-035` dan `K-038`), sementara **5.556 baris** Silver lainnya dikeluarkan sesuai `K-023` dan `K-032`. Setiap sel Gold mempertahankan jejak ketelusuran 1:1 ke Silver melalui `_berkas_raw` dan `_sha256_raw` serta penanda anomali Sprint 1 (`1.862` `normal`, `75` `outlier_asli`, `2` `patahan_seri` sesuai `K-036`).
2. **Tabel Nasional Gold (`data/gold/tabel_nasional.csv` & `data/gold/tabel_nasional.parquet` ? 245 baris, pembangkit `src/gold/nasional.py`)**: Memuat deret tingkat nasional (`wilayah_kode = 9999`) dari seluruh 6 seri pada kunci komposit `(seri_kode, periode, rincian)`:
   * `var543` (**61 baris**, `asal_nilai = baris_indonesia`): memakai baris agregat Indonesia resmi yang diterbitkan BPS tanpa menghitung rata-rata antarprovinsi (`K-030`).
   * `SL.UEM.TOTL.NE.ZS` (**42 baris**, `asal_nilai = pembanding`) dan `SL.UEM.TOTL.ZS` (**35 baris**, `asal_nilai = pembanding`): seri pembanding WDI tingkat nasional (`rincian = total`, `satuan = persen` sesuai `K-004`).
   * `SDG_0852_SEX_AGE_RT` (**24 baris**), `UNE_DEAP_SEX_AGE_RT` (**74 baris**), dan `SDG_0852_SEX_DSB_RT` (**9 baris**, `asal_nilai = pembanding`): disaring hanya pada rincian agregat keseluruhan usia 15+ (`SEX_T|AGE_YTHADULT_YGE15` dan `SEX_T|DSB_STATUS_TOTAL`) agar satu baris per seri ? periode tanpa tumpang tindih kelompok umur (`K-031`, `K-032`).
3. **Tabel Rekonsiliasi Lintas Sumber (`results/124450007/tabel_nasional.csv` ? 47 baris tahunan `1976`?`2025`, pembangkit `src/skala/tabel_nasional.py`)**: Menggabungkan keenam seri dari `data/gold/tabel_nasional.csv` secara horizontal per tahun kalender (`outer join`, mempertahankan baris `tanpa pasangan` seperti `1976`?`1985` yang hanya memiliki WDI `SL.UEM.TOTL.NE.ZS` = `1,921%` s.d. `2,098%`), menghitung kolom `selisih`, dan melabeli setiap baris dengan `kategori`.

### 2. Ringkasan Empat Pasangan Rekonsiliasi (`P1`?`P4`) dan Tautan ke Baris Gold serta Keputusan

| Pasangan | Seri Utama (BPS) | Seri Pembanding | Periode Tumpang Tindih | Selisih Median (`BPS - Pembanding`) | Rentang Selisih (`Min` s.d. `Maks`) | Tautan Baris Gold (`data/gold/tabel_nasional.csv`) & Keputusan (`log-keputusan.csv`) |
|---|---|---|---|---|---|---|
| **P1** | `var543` (`9999`, Tahunan `1986`?`2004` & Agustus `2005`?`2023`) | WDI `SL.UEM.TOTL.NE.ZS` *(estimasi nasional)* | 36 tahun (`1986`?`2023`) | **+1,5830 pp** | `-0,0060` s.d. `+3,2950 pp` | `var543` (`asal_nilai=baris_indonesia`, 61 baris) vs `SL.UEM.TOTL.NE.ZS` (`rincian=total`, 42 baris); contoh baris `2023`: `var543` (`2023-08`) = `5,320%` vs `SL.UEM.TOTL.NE.ZS` (`2023`) = `3,424%` (`selisih = +1,896 pp`). Keputusan: `K-004`, `K-030`, `K-033`, `K-035`. |
| **P2** | `var543` (`9999`, Tahunan `1986`?`2004` & Agustus `2005`?`2025`) | WDI `SL.UEM.TOTL.ZS` *(estimasi model ILO)* | 34 tahun (`1991`?`2025`) | **+1,6510 pp** | `-0,0060` s.d. `+3,2950 pp` | `var543` (`asal_nilai=baris_indonesia`, 61 baris) vs `SL.UEM.TOTL.ZS` (`rincian=total`, 35 baris); contoh baris `2023`: `var543` (`2023-08`) = `5,320%` vs `SL.UEM.TOTL.ZS` (`2023`) = `3,308%` (`selisih = +2,012 pp`). Keputusan: `K-004`, `K-030`, `K-033`, `K-035`. |
| **P3** | `var543` (`9999`, Tahunan `2000`?`2004` & Agustus `2005`?`2023`) | ILOSTAT `SDG_0852_SEX_AGE_RT` (`SEX_T\|AGE_YTHADULT_YGE15`) | 24 tahun (`2000`?`2023`) | **+1,8625 pp** | `+0,0020` s.d. `+3,2950 pp` | `var543` (`asal_nilai=baris_indonesia`) vs `SDG_0852_SEX_AGE_RT` (`rincian=SEX_T\|AGE_YTHADULT_YGE15`, 24 baris); contoh baris `2000` (`6,080%` vs `6,078%`) dan `2023` (`5,320%` vs `3,424%`). Keputusan: `K-030`, `K-031`, `K-032`, `K-035`. |
| **P4** | *(Tidak ada padanan BPS di paket)* | ILOSTAT `SDG_0852_SEX_DSB_RT` *(konteks disabilitas)* | 14 tahun (`2010`?`2023`, 78 baris Silver / 9 baris Gold) | *Tidak dihitung* | *Konteks disparitas* | `SDG_0852_SEX_DSB_RT` (`rincian=SEX_T\|DSB_STATUS_TOTAL`, 9 baris pada `data/gold/tabel_nasional.csv`, contoh `2023` = `3,424%`) serta rincian `DIS`/`NODIS` di `data/silver/silver.parquet`. Kategori: `tanpa pasangan`. Keputusan: `K-031`, `K-032`. |

### 3. Penjelasan Selisih dan Pemetaan Periode Survei (Tertaut ke Baris Gold & Keputusan)
1. **Perbedaan Definisi Operasional (`definisi berbeda` & `metode berbeda` ? `K-004`, `K-030`, `K-031`)**:
   * Pada baris Gold tahun `2000`, `var543` (`periode=2000`, `asal_nilai=baris_indonesia`, berkas `bps/2026-10-17/sdg8_tpt.csv`) tercatat **6,080%**, sementara `SDG_0852_SEX_AGE_RT` (`periode=2000`, `rincian=SEX_T|AGE_YTHADULT_YGE15`, berkas `ilostat/2026-10-20/data/DF_SDG_0852_SEX_AGE_RT.csv`) tercatat **6,078%** dan `SL.UEM.TOTL.NE.ZS` (`periode=2000`, berkas `wdi/2026-10-20/data/kelompok-07-hal-01.json`) tercatat **6,077%** (selisih pembulatan `+0,0020` hingga `+0,0030 pp`).
   * Sebaliknya, pada baris Gold tahun `2023`, `var543` (`periode=2023-08`, `nilai_nasional=5,320%`) lebih tinggi **+1,8960 pp** dibandingkan `SDG_0852_SEX_AGE_RT` (`periode=2023`, `nilai_nasional=3,424%`) dan `SL.UEM.TOTL.NE.ZS` (`periode=2023`, `nilai_nasional=3,424%`). Selisih sistematis ini (median **+1,8625 pp** pada `P3` dan **+1,5830 pp** pada `P1`) terjadi karena definisi TPT nasional Sakernas BPS mencakup penduduk yang tidak aktif mencari kerja karena merasa tidak mungkin mendapat pekerjaan (*discouraged workers*) serta yang sudah diterima bekerja tetapi belum mulai bekerja, sedangkan seri harmonisasi ILO menerapkan kriteria pencarian kerja aktif yang lebih ketat.
2. **Perbandingan Dua Versi WDI (`P1` vs `P2` ? `K-004`)**:
   * Pada `data/gold/tabel_nasional.csv`, seri estimasi nasional `SL.UEM.TOTL.NE.ZS` (`42` baris) dan estimasi model ILO `SL.UEM.TOTL.ZS` (`35` baris) memiliki median selisih **0,0000 pp** di seluruh 32 tahun tumpang tindih (`1991`?`2023`), dengan deviasi absolut maksimum **0,1160 pp** pada baris Gold tahun `2023` (`3,424%` vs `3,308%`). Keduanya konsisten merepresentasikan deret standar ILO, sedangkan perbedaan cakupan tahun (`1976`?`2023` vs `1991`?`2025`) menghasilkan baris `tanpa pasangan` pada `results/124450007/tabel_nasional.csv`.
3. **Konsekuensi Bulan Survei (`P3` ? `K-002`, `K-030`, `K-035`, `K-038`)**:
   * Sesuai keputusan `K-002`, `K-035`, dan `K-038`, periode Februari (`YYYY-02`) dan Agustus (`YYYY-08`) pada `var543` tidak pernah dirata-ratakan menjadi tahunan, baik di `data/gold/panel.parquet` (1.939 baris: 747 Februari, 709 Agustus, 483 Tahunan) maupun di `data/gold/tabel_nasional.csv` (61 baris `var543`: 18 Tahunan `1986`?`2004`, 22 Februari, dan 21 Agustus `2005`?`2026-02`).
   * Uji silang pada baris Gold `2005`?`2023` (19 tahun) menunjukkan selisih median `BPS Agustus - ILOSTAT` sebesar **+1,7640 pp**, sedikit lebih tinggi dibandingkan `BPS Februari - ILOSTAT` (**+1,6900 pp**). Pada tabel rekonsiliasi (`results/124450007/tabel_nasional.csv`), selisih ini dipertahankan tanpa imputasi atau penyesuaian paksa (`K-030`) dan diklasifikasikan ke kategori baku (`definisi berbeda`, `metode berbeda`, `vintage berbeda`, `cakupan berbeda`, atau `tanpa pasangan`).
4. **Konteks Disabilitas (`P4` ? `K-031`, `K-032`)**:
   * Sesuai keputusan `K-031` dan `K-032`, `data/gold/tabel_nasional.csv` memuat **9 baris** `SDG_0852_SEX_DSB_RT` pada agregat `rincian = SEX_T|DSB_STATUS_TOTAL` (misalnya baris Gold tahun `2023`: `nilai_nasional = 3,424%`, identik dengan `SDG_0852_SEX_AGE_RT` tahun `2023`), sedangkan rincian disparitasnya (`78` baris Silver, 9 kombinasi `SEX` ? `DSB_STATUS`) dipertahankan di `data/silver/silver.parquet` tanpa masuk ke panel provinsi. Pada tahun `2023`, TPT penduduk disabilitas (`SEX_T|DSB_STATUS_DIS` = **3,352%**) tercatat sedikit di bawah penduduk non-disabilitas (`SEX_T|DSB_STATUS_NODIS` = **3,424%**), dengan status pasangan `tanpa pasangan` karena `var543` BPS tidak memuat rincian disabilitas.

### 4. Alasan Pemilihan Basis Data (JSON vs SQL)
Pada tahap penyimpanan, kami memilih menyimpan data ke dalam basis data SQL (SQLite untuk lapis Silver, DuckDB untuk lapis Gold) dengan alasan sebagai berikut:
1. **Integritas Data:** SQL memungkinkan penerapan kunci primer (primary key) yang mencegah duplikasi data secara otomatis, dan validasi tipe data (tipe kolom yang jelas).
2. **Performa Analitik:** Untuk keperluan agregasi panel dan rekonsiliasi, DuckDB (yang bersifat kolumnar) mengeksekusi query jauh lebih cepat dibandingkan membaca file Parquet atau JSON secara langsung.
3. **Perbandingan dengan JSON Mentah:** Menyimpan respons JSON mentah di folder `data/raw/` (lapis Bronze) sangat penting untuk arsip agar struktur asli dari sumber (BPS, WDI, ILO) tetap utuh. Namun, JSON mentah sangat tidak efisien untuk analisis karena tidak memiliki skema yang kaku dan query-nya akan sangat lambat. Oleh karena itu, JSON disimpan sebagai arsip, sementara analisis dilakukan pada SQL.

## Validasi dan reproduksibilitas

### 1. Aturan Validasi Otomatis dan Hasil (`src/validasi/__init__.py`)
Validasi otomatis dijalankan terintegrasi di akhir `python pipeline.py` dan menghasilkan **10/10 aturan lolos** (`results/124450012/metrics.json`):
- **Aturan 1–5 (Silver — `data/silver/silver.parquet`, 7.572 baris):** Kelengkapan 11 kolom wajib, rentang nilai `[0, 100]` persen (`min = 0,25%`, `maks = 54,10%`), kesesuaian pola `periode` dengan `jenis_periode` (`tahun`, `bulan`, `triwulan`), keunikan kunci komposit `(sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw)` (`0` duplikat), dan konsistensi satuan `persen` di seluruh 6 seri (**5/5 lolos**).
- **Aturan 6–7 (Gold Panel — `data/gold/panel.parquet`, 1.939 sel × 38 provinsi):** Keunikan kunci `(wilayah_kode, periode)` tanpa baris nasional `9999` serta ketelusuran nilai dan `_sha256_raw` 1:1 terhadap `silver.parquet` (**2/2 lolos**).
- **Aturan 8–9 (Gold Nasional — `data/gold/tabel_nasional.parquet`, 245 baris):** Pencegahan tumpang tindih kelompok umur/disabilitas ILOSTAT (tepat 1 agregat `SEX_T` usia 15+ per periode) serta ketelusuran nilai dan `_sha256_raw` terhadap `silver.parquet` (**2/2 lolos**).
- **Aturan 10 (Rekonsiliasi — `results/124450007/tabel_nasional.csv`, 47 tahun):** Kelengkapan label `kategori` pada seluruh pasangan tahun beririsan `var543` vs `SL.UEM.TOTL.ZS` (**34/34 baris berpasangan lolos**).
- **Pemeriksaan Skema Minimal (`python -m src.common.skema data/silver/silver.parquet`):** Lolos tanpa galat (`7,572 baris, 6 seri, 39 wilayah, 5 berkas sumber`).

### 2. Waktu Eksekusi dan Perintah Reproduksi dari Nol
Uji reproduksi dari klon bersih pada direktori kosong (`/tmp/uji-klon-sprint3`) mencatat total waktu **24,67 detik** dari `git clone` hingga validasi selesai (jauh di bawah batas maksimum 15 menit), dengan rincian eksekusi `python pipeline.py` selama **0,6 detik** (`ekstraksi` 0,2 s, `silver` 0,1 s, `gold` 0,2 s, `validasi` 0,1 s):

```bash
git clone [https://github.com/bryanpaskahtelaumbanua/capstone-dw-kelompok-11.git](https://github.com/bryanpaskahtelaumbanua/capstone-dw-kelompok-11.git) && cd capstone-dw-kelompok-11
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 11
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

### 3. Keterbatasan yang Tersisa
1. **Pemisahan Eksekusi Skala & SQL:** Pemuatan basis data SQLite/DuckDB (`python -m src.skala.muat_ke_db`) dan pembangkitan tabel rekonsiliasi lintas sumber (`python -m src.skala.tabel_nasional`) masih dijalankan sebagai perintah terpisah di luar orkestrator utama `pipeline.py`.
2. **Ketidaksinkronan Bulan Survei:** Perbandingan tahunan antara BPS (`var543`, survei semesteran Februari dan Agustus sejak 2005) dengan seri tahunan WDI dan ILOSTAT masih memetakan titik Agustus ke tahun kalender tanpa penyesuaian musiman karena data mikro bulanan Sakernas tidak tersedia dalam paket kasus.
3. **Keterbatasan Rincian Wilayah Pembanding:** Seluruh 5 seri pembanding WDI dan ILOSTAT hanya tersedia pada tingkat agregat nasional (`wilayah_kode = 9999`), sehingga validasi silang lintas sumber tidak dapat dilakukan pada level 38 provinsi.

## Pembagian kerja
| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| Bryan Paskah Telaumbanua | 124450003 | Ekstraksi dan lineage | Koordinator | Data dan lineage |
| Muhammad Fathiy Zumar Yazid | 124450081 | Profil dan pembersihan | Penjaga Data & Evaluasi | Masalah data dan penanganannya (profil & anomali) |
| Ayake Alfatih Ramadan | 124450108 | Transformasi dan panel | Analis Utama | Masalah data dan penanganannya (transformasi & katalog), Analisis panel |
| Rafli Al Mansyah Tambunan | 124450007 | Integrasi, penyimpanan, dan skala | Integrator | Integrasi dan rekonsiliasi |
| Haikal Seventino Tamba | 124450012 | Validasi dan dokumentasi | Reproduksi & Demo | Validasi dan reproduksibilitas |