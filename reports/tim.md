# Laporan akhir tim — Kelompok 11, Kasus 11: Pengangguran Terbuka

> **Draf.** Setiap `<ISI ...>` harus diganti dari keluaran perintah yang tertera di sampingnya, bukan ditebak.
> Angka lain berasal dari `log-keputusan.csv` (id K-001 sampai K-039) dan keluaran pipeline yang sudah dijalankan.
> Cara menarik ulang semua angka ada di Lampiran.

## 1. Ringkasan

**Kasus.** Kasus 11, pengangguran terbuka di Indonesia. Seri utama `var543` (BPS, tingkat pengangguran terbuka)
untuk 38 provinsi dan Indonesia. Seri pembanding nasional: `SDG_0852_SEX_AGE_RT`, `SDG_0852_SEX_DSB_RT`,
`UNE_DEAP_SEX_AGE_RT` (ILOSTAT), `SL.UEM.TOTL.ZS`, dan `SL.UEM.TOTL.NE.ZS` (World Bank WDI).

**Temuan utama tentang kualitas data.** Deret TPT BPS bersih dan konsisten antarformat (CSV dan JSON identik pada
2.000 dari 2.000 nilai, 0 kunci kembar, hanya 1 sel yang benar-benar hilang), tetapi perbandingannya dengan ILO dan WDI
tidak dapat dilakukan langsung karena periodenya berbeda (BPS Februari/Agustus, ILO triwulan Q1/Q3 dan tahunan, WDI tahunan)
dan 75 dari 77 calon anomali adalah outlier asli yang tidak boleh diperbaiki.

## 2. Data dan lineage

| Sumber | Berkas | Format mentah | Snapshot | Baris pengamatan | Baris metadata |
|---|---:|---|---|---:|---:|
| BPS | 3 | CSV datar dan JSON WebAPI (`datacontent`), `manifest_asal.json` | 2026-10-17 | 4.000 (2.000 + 2.000) | 845 |
| WDI | 4 | JSON larik dua unsur (1 berkas data, 3 metadata) | 2026-10-20 | 132 dari 2.112 rekaman (77 bernilai) | 4 |
| ILOSTAT | 7 | SDMX-CSV (3), DSD SDMX-JSON (3), `dataflow.json` | 2026-10-20 | 5.721 (216 + 81 + 5.424) | 27.002 |
| **Total** | **14** | | | **9.853** | **27.851** |

**Lineage.** `_berkas_raw` adalah jalur relatif terhadap `data/raw/`; `_sha256_raw` diambil dari `src.common.manifest`
(sumber: `MANIFEST.csv`), tidak ditulis tangan. Tahap ekstraksi memeriksa untuk setiap berkas bahwa `_berkas_raw` sama dengan
jalurnya dan `_sha256_raw` sama dengan MANIFEST, serta berhenti dengan galat bila ada berkas manifest yang tidak terbaca
(14 dari 14 terbaca; K-014). Tabel nasional Gold memeriksa hal yang sama sebelum disimpan. Pembaca tidak membersihkan apa pun
(K-002 sampai K-014); pemilihan dan penyeragaman dilakukan di Silver dan Gold.

## 3. Masalah data dan penanganannya

| Jenis | Masalah dan baris terdampak | Keputusan | Alternatif ditolak | Log |
|---|---|---|---|---|
| Format | Kunci `datacontent` JSON BPS gabungan kode dengan panjang tidak seragam (2.000 baris JSON) | Diurai dengan mencocokkan kombinasi kode dari daftar kodenya; kunci tak cocok menghentikan proses | Memecah posisi tetap; melewati kunci | K-004 |
| Format | Periode BPS berlabel Februari, Agustus, Tahunan (kode 189, 190, 191) | Dipetakan lewat label; di Silver menjadi YYYY, YYYY-02, YYYY-08 tanpa agregasi | Merata-ratakan ke tahunan | K-003, K-021 |
| Format | ILO `UNE_DEAP_SEX_AGE_RT`: 2.661 baris triwulanan (`FREQ=Q`), hanya Q1 dan Q3 (2008-Q1 sampai 2023-Q3) | Dipetakan ke `YYYY-Qn`, `TIME_PERIOD` asli dipertahankan | Membiarkan; merata-ratakan | K-010 |
| Format | Rincian ILO berupa kode `SEX\|AGE` dan `SEX\|DSB`: 94 kombinasi | Dienkode; tabel nasional memakai rincian keseluruhan | Mengabaikan dimensi | K-022, K-031 |
| Satuan | `Persen` (BPS), `PT` (ILO), kosong (WDI) | Seluruh seri `persen` | Membiarkan berbeda | K-020 |
| Wilayah | Susunan provinsi berubah; baris Indonesia bercampur provinsi | 38 provinsi 2025 menurut kode; 61 baris Indonesia (9999) dipisah dari grid provinsi dan panel; ILO `IDN` menjadi 9999 | Menggabung provinsi baru ke induk; menaruh nasional di panel | K-001, K-013, K-015, K-033 |
| Missing | Grid 38 provinsi: 378 sel kosong struktural (provinsi belum ada) dan 1 missing aktual (Maluku, Tahunan 2000) | Hanya missing aktual dihitung missing; dibiarkan kosong, tidak diimputasi | Menghitung semua kosong sebagai missing; interpolasi | K-016, K-025 |
| Missing | ILO: 0 sel celah serentak, 0 sel celah khusus rincian | Tidak ada imputasi | Interpolasi | K-017 |
| Missing | Baris tanpa nilai tidak disimpan di Silver: 281 baris dibuang (9.853 pengamatan − 2.000 baris JSON BPS yang tidak dimuat − 7.572 baris Silver), di antaranya 55 baris WDI tanpa nilai (132 − 77); sisanya 226 baris ILO (5.721 − 5.495) `<ISI: konfirmasi semuanya bernilai kosong di data mentah>` | Dibuang di Silver (bukan di pembaca) | Membuang di pembaca | K-022 |
| Outlier | 77 calon anomali var543 (dikoreksi dari 79): 75 outlier asli; 17 ditinjau (4 dicurigai) | Ditandai (`status_anomali`), nilai tidak diubah | Menghapus atau mengubah nilai | K-024, K-026, K-036, K-039 |
| Outlier | ILO: 0 calon anomali | Tidak ada | | K-019 |
| Patahan | 2 tahun-periode ditandai (Tahunan 1994 dan 2001), hanya dugaan; Februari 2021 diperlakukan sebagai guncangan, bukan patahan | Ditandai, nilai tidak diubah | Menyetarakan nilai | K-027 |
| Duplikat | CSV dan JSON BPS identik (2.000 dari 2.000 nilai, 0 selisih) | CSV menjadi sumber utama di Silver; 2.000 baris JSON tidak dimuat | Memuat keduanya | K-006, K-021 |
| Duplikat | 0 kunci kembar (BPS dan ILO); aturan pemilihan snapshot belum terpicu karena hanya satu snapshot per sumber | Aturan tertulis, diuji dengan Silver tiruan | Menghentikan pipeline | K-018, K-028, K-037 |
| Galat input | Tidak ada nilai di luar 0 sampai 100, tidak ada dugaan salah desimal | 0 perbaikan | Menghapus baris yang dicurigai | K-029 |

## 4. Integrasi dan rekonsiliasi

**Tabel nasional** (`data/gold/tabel_nasional.parquet`, dibuat `python pipeline.py`): 245 baris, satu baris per seri dan periode.
Kolom `asal_nilai` menyatakan asal angka: `baris_indonesia` (61 baris `var543`, baris Indonesia yang diterbitkan BPS)
atau `pembanding` (184 baris: ILO dan WDI). Agregat provinsi tidak dipakai karena BPS menerbitkan baris Indonesia untuk
61 dari 61 periode; aturan bila baris itu hilang: bobot yang benar adalah angkatan kerja provinsi, yang tidak ada di paket,
sehingga periode itu dinyatakan tanpa padanan nasional (K-030). Pembanding ILO memakai rincian keseluruhan usia 15+ (K-031). Panel Gold provinsi (`data/gold/panel.parquet`)
berisi 1.939 baris untuk 38 provinsi, hanya `var543`; 5.572 baris pembanding (ILO dan WDI) dan 61 baris nasional tidak masuk panel
(K-023, K-032 sampai K-038).

| Seri | Peran | Baris | Periode | Berkas sumber |
|---|---|---:|---|---|
| `var543` | utama | 61 | 1986 sampai 2026-02 | `bps/2026-10-17/sdg8_tpt.csv` |
| `SDG_0852_SEX_AGE_RT` | pembanding | 24 | 2000 sampai 2023 | `ilostat/2026-10-20/data/DF_SDG_0852_SEX_AGE_RT.csv` |
| `SDG_0852_SEX_DSB_RT` | pembanding | 9 | 2010 sampai 2023 | `ilostat/2026-10-20/data/DF_SDG_0852_SEX_DSB_RT.csv` |
| `UNE_DEAP_SEX_AGE_RT` | pembanding | 74 | 1976 sampai 2023-Q3 | `ilostat/2026-10-20/data/DF_UNE_DEAP_SEX_AGE_RT.csv` |
| `SL.UEM.TOTL.ZS` | pembanding | 35 | 1991 sampai 2025 | `wdi/2026-10-20/data/kelompok-07-hal-01.json` |
| `SL.UEM.TOTL.NE.ZS` | pembanding | 42 | 1976 sampai 2023 | `wdi/2026-10-20/data/kelompok-07-hal-01.json` |

**Rekonsiliasi seri utama vs pembanding.** Validasi Gold pada pipeline melaporkan rekonsiliasi berpasangan 47 baris, 34 di antaranya
berkategori. `<ISI oleh pemilik Integrasi: berkas tabel rekonsiliasi di data/gold/, ringkasan selisih per pembanding, dan penjelasan 13 baris yang belum berkategori>`.
Kategori yang dipakai: definisi berbeda, metode berbeda, vintage berbeda, cakupan berbeda, belum terjelaskan. Angka dasar dapat dihitung dari
tabel nasional dengan perintah di Lampiran (butir 4). Catatan yang harus dijaga jujur: kunci periode BPS (`YYYY-02`, `YYYY-08` sejak 2005)
tidak sama dengan ILO (`YYYY`, `YYYY-Q1`, `YYYY-Q3`) dan WDI (`YYYY`), sehingga pencocokan langsung hanya terjadi pada tahun yang BPS terbitkan sebagai
`YYYY`. Dugaan Februari dengan Q1 dan Agustus dengan Q3 belum diverifikasi dari metadata dan tidak boleh ditulis sebagai fakta sebelum dicek.
Bila tabel rekonsiliasi belum dibuat, tulis itu di bagian keterbatasan, jangan dikarang.

## 5. Validasi dan reproduksibilitas

**Aturan validasi dan hasilnya.** Validasi Silver: LOLOS 5/5 aturan (7.572 baris); validasi Gold: LOLOS 5/5 aturan (panel 1.939 sel, nasional 245 baris, rekonsiliasi
berpasangan 34/47 baris berkategori), keduanya dari keluaran `python pipeline.py` pada `main`; `<ISI daftar kelima aturan dari src/validasi>`;
pemeriksa skema: `python -m src.common.skema data/silver/silver.parquet` → `<ISI keluaran>`. Tabel nasional: 6 seri ada, kunci
`(seri_kode, periode)` unik, setiap `_berkas_raw` dan `_sha256_raw` sama dengan MANIFEST (galat menghentikan pipeline).

**Waktu `python pipeline.py` dari nol:** tahap ekstraksi 0,2 s, silver 0,4 s, gold 0,5 s, validasi 0,1 s (jumlah 1,2 s, tidak termasuk
`unduh_data.py` dan pembuatan venv); `<ISI waktu total pada klon bersih>`.

**Perintah reproduksi** (harus sama dengan README):

```bash
git clone <url-repo-tim> && cd <nama-repo>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 11
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

**Keterbatasan yang tersisa.**
- Kode dimensi ILO (SEX, AGE, DSB) belum dipetakan ke label dari daftar kode; DSD hanya merujuk daftar kodenya lewat URN (K-011).
- Triwulan ILO hanya Q1 dan Q3; penyebabnya belum diverifikasi dari metadata (K-010).
- Februari 2021 diperlakukan sebagai guncangan, dan Tahunan 1994 dan 2001 hanya dugaan patahan (K-027).
- Aturan pemilihan snapshot (K-037) belum pernah terpicu pada data asli karena hanya satu snapshot per sumber.
- Pembandingan hasil reproduksi dilakukan lewat CSV Gold; berkas parquet bisa berbeda byte antarlingkungan padahal isinya sama.
- Tidak ada folder uji terpisah; uji sintetis ada di modul pembaca dan modul tabel nasional.
- `<ISI: analisis arsip WDI dan pandas vs DuckDB dikerjakan atau tidak; bila tidak, tulis "tidak sempat dikerjakan">`.
- `<ISI: keterbatasan lain dari anggota Integrasi, Penyimpanan, dan Validasi>`.

## 6. Pembagian kerja

| Anggota | NIM | Komponen | Tugas sampingan | Bagian laporan yang ditulis |
|---|---|---|---|---|
| Bryan Paskah Telaumbanua | 124450003 | Ekstraksi dan lineage; tabel nasional Gold | `<ISI>` | Bagian 2; bagian 4 (tabel nasional) |
| Muhammad Fathiy Zumar Yazid | 124450081 | `<ISI; dari log: pembersihan K-015 sampai K-019 dan K-024 sampai K-029, aturan Gold K-032 sampai K-039>` | Penjaga data (verifikasi hash) | `<ISI>` |
| `<ISI nama>` | 124450108 | `<ISI; dari log: transformasi K-020 sampai K-023>` | `<ISI>` | `<ISI>` |
| `<ISI nama>` | 124450007 | `<ISI>` | `<ISI>` | `<ISI>` |
| `<ISI nama>` | 124450012 | `<ISI>` | `<ISI>` | `<ISI>` |

Laporan perorangan: `reports/individu/<nim>.md`. Log pemakaian AI: `AI_LOG.md`.

## Lampiran. Menarik ulang angka

```bash
# 1. Baris Silver per seri dan berkas (bagian 2, 3)
python -c "import pandas as pd; s=pd.read_parquet('data/silver/silver.parquet'); print(len(s)); print(s.groupby(['seri_kode','_berkas_raw']).size())"
# 2. Tabel nasional per seri dan asal (bagian 4)
python -c "import pandas as pd; t=pd.read_parquet('data/gold/tabel_nasional.parquet'); print(t.groupby(['seri_kode','asal_nilai']).size())"
# 3. Log keputusan (bagian 3)
python -c "import pandas as pd; d=pd.read_csv('log-keputusan.csv'); print(d.shape, d['id'].is_unique); print(d.groupby('tahap').size())"
# 4. Selisih dasar seri utama vs pembanding pada periode yang kuncinya sama (bagian 4)
python -c "
import pandas as pd
t = pd.read_parquet('data/gold/tabel_nasional.parquet')
u = t[t.seri_kode=='var543'].set_index('periode').nilai_nasional
for s in t.seri_kode.unique():
    if s == 'var543': continue
    p = t[t.seri_kode==s].set_index('periode').nilai_nasional
    k = u.index.intersection(p.index)
    print(s, 'periode sama:', len(k), '| median selisih mutlak:', round((p[k]-u[k]).abs().median(), 3) if len(k) else '-')
"
# 5. Ringkasan tabel nasional dengan lineage
python -m src.gold.nasional --laporan
```