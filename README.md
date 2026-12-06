# Tingkat Pengangguran Terbuka Indonesia (SDG 8.5.2) — Kasus 11

Repositori proyek **Capstone Data Wrangling** (Program Studi Sains Data, ITERA) oleh **Kelompok 11_DW_RB**. Proyek ini membangun *pipeline* rekayasa data yang dapat direproduksi sepenuhnya (*end-to-end*) untuk memadukan indikator **Tingkat Pengangguran Terbuka (TPT / SDG 8.5.2)** Indonesia dari tiga sumber resmi menjadi tabel analitik siap pakai serta tabel rekonsiliasi lintas sumber.

## Pertanyaan yang Dijawab
1. Bagaimana dinamika tingkat pengangguran terbuka di **38 provinsi Indonesia** (susunan wilayah tahun 2025) sejak tahun 1986 hingga Februari 2026 berdasarkan survei resmi BPS (`var543`)?
2. Seberapa besar dan mengapa terjadi perbedaan angka TPT nasional Indonesia antara sumber domestik **BPS** (`var543`) dengan estimasi internasional **World Bank WDI** (`SL.UEM.TOTL.ZS`, `SL.UEM.TOTL.NE.ZS`) serta **ILOSTAT** (`SDG_0852_SEX_AGE_RT`, `SDG_0852_SEX_DSB_RT`, `UNE_DEAP_SEX_AGE_RT`)?
3. Bagaimana memastikan setiap sel data turunan memiliki ketelusuran (*lineage*) kriptografis ke berkas mentah serta lolos validasi skema otomatis dari lapisan mentah hingga laporan akhir?

## Sumber Data (Lapis Bronze)
Seluruh data mentah diunduh secara deterministik melalui `unduh_data.py --kasus 11` dan diverifikasi sidik SHA-256 terhadap `data/raw/MANIFEST.csv` (**14 berkas**: 9.853 baris pengamatan dan 27.851 baris metadata):
- **Badan Pusat Statistik (BPS — snapshot 17 Okt 2026):** Seri utama `var543` (TPT menurut Provinsi, tahunan `1986`–`2004` dan semesteran Februari/Agustus `2005`–`2026-02`).
- **World Bank WDI (snapshot 20 Okt 2026):** Seri pembanding nasional `SL.UEM.TOTL.ZS` (estimasi model ILO, `1991`–`2025`) dan `SL.UEM.TOTL.NE.ZS` (estimasi nasional, `1976`–`2023`).
- **ILOSTAT (snapshot 20 Okt 2026):** Seri pembanding dan rincian demografis `SDG_0852_SEX_AGE_RT` (`2000`–`2023`), `SDG_0852_SEX_DSB_RT` (disabilitas, `2010`–`2023`), serta `UNE_DEAP_SEX_AGE_RT` (`1976`–`2023-Q3`).

## Alur Pemrosesan Data
`Bronze (data/raw/, 14 berkas SHA-256)` -> `Silver (data/silver/silver.parquet, 7.572 baris)` -> `Gold Panel (data/gold/panel.parquet, 1.939 sel × 38 provinsi)` & `Tabel Nasional (data/gold/tabel_nasional.parquet, 245 baris)` -> `SQL (SQLite & DuckDB)` -> `Rekonsiliasi (results/124450007/tabel_nasional.csv, 47 tahun)` -> `Validasi Otomatis (10/10 aturan lolos)`.

## Temuan Utama
- **Kualitas & Cakupan Data:** Dari 2.000 baris pengamatan BPS `var543`, teridentifikasi **61 baris agregat nasional** (`wilayah_kode = 9999`) dan **1.939 baris provinsi** (38 provinsi susunan 2025). Sebanyak 378 sel kosong merupakan kekosongan struktural sebelum provinsi pemekaran berdiri, sedangkan duplikasi 2.000 baris JSON BPS dieliminasi pada tahap ekstraksi.
- **Rekonsiliasi Lintas Sumber:** Pada **34 tahun beririsan** (`1991`–`2025`) antara BPS `var543` dan WDI `SL.UEM.TOTL.ZS`, angka TPT survei BPS lebih tinggi dengan **selisih median +1,6510 poin persen** (dan **+1,5830 pp** terhadap `SL.UEM.TOTL.NE.ZS` pada 36 tahun beririsan) akibat perbedaan definisi Sakernas BPS (*discouraged workers*) dibandingkan standar pencarian kerja aktif ILO/WDI.
- **Validasi Menyeluruh:** Seluruh keluaran lapisan Silver (`7.572` baris), panel Gold (`1.939` sel), tabel nasional Gold (`245` baris), dan tabel rekonsiliasi (`34` pasangan beririsan) lolos **10/10 aturan validasi otomatis**.

## Cara Menjalankan Ulang
```bash
git clone [https://github.com/bryanpaskahtelaumbanua/capstone-dw-kelompok-11.git](https://github.com/bryanpaskahtelaumbanua/capstone-dw-kelompok-11.git) && cd capstone-dw-kelompok-11
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 11
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

## Struktur Folder
- `pipeline.py` — Orkestrator satu perintah (`ekstraksi -> silver -> gold -> validasi`).
- `unduh_data.py` — Pengunduh paket data Kasus 11 & verifikator SHA-256 `MANIFEST.csv`.
- `requirements.txt` — Daftar dependensi Python dengan versi terkunci.
- `log-keputusan.csv` — Log seluruh keputusan wrangling (`K-001` s.d. `K-038`).
- `AI_LOG.md` — Catatan penggunaan AI dan modifikasi oleh setiap anggota.
- `src/` — Kode sumber modular (`common`, `ekstraksi`, `silver`, `gold`, `skala`, `validasi`).
- `data/silver/` & `data/gold/` — Tabel Silver (`silver.parquet`) serta tabel Gold (`panel.parquet`, `tabel_nasional.parquet`, `tabel_nasional.csv`).
- `docs/data-dictionary.md` — Kamus data lengkap dan bukti penelusuran *lineage*.
- `reports/tim.md` & `reports/individu/<nim>.md` — Laporan akhir kelompok dan laporan perorangan.
- `results/<nim>/metrics.json` — Artefak metrik terukur dan bukti SHA-256 tiap anggota.

## Anggota Tim (Kelompok 11_DW_RB)
| Nama Anggota | NIM | Peran Utama | Tugas Sampingan |
|---|---|---|---|
| Bryan Paskah Telaumbanua | 124450003 | Ekstraksi dan lineage | Koordinator |
| Muhammad Fathiy Zumar Yazid | 124450081 | Profil dan pembersihan | Penjaga Data & Evaluasi |
| Ayake Alfatih Ramadan | 124450108 | Transformasi dan panel | Analis Utama |
| Rafli Al Mansyah Tambunan | 124450007 | Integrasi, penyimpanan, dan skala | Integrator |
| Haikal Seventino Tamba | 124450012 | Validasi dan dokumentasi | Reproduksi & Demo |

## Tautan Dokumentasi & Laporan
- [Laporan Akhir Kelompok (`reports/tim.md`)](reports/tim.md)
- [Kamus Data & Bukti Lineage (`docs/data-dictionary.md`)](docs/data-dictionary.md)
- [Log Keputusan Wrangling (`log-keputusan.csv`)](log-keputusan.csv)
- [Log Penggunaan AI (`AI_LOG.md`)](AI_LOG.md)
- Laporan Individu: [124450003](reports/individu/124450003.md) · [124450007](reports/individu/124450007.md) · [124450012](reports/individu/124450012.md) · [124450081](reports/individu/124450081.md) · [124450108](reports/individu/124450108.md)
