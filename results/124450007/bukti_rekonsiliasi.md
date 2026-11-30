\# Bukti Rekonsiliasi Nasioanal (Tahap 6 / Tugas #29)



\*\*Oleh:\*\* Rafli Al Mansyah Tambunan (124450007)



\## Ringkasan Hasil

Tabel rekonsiliasi telah berhasil dibentuk menggunakan skrip `src/skala/tabel\_nasional.py`. Tabel ini membandingkan seri utama BPS (`var543`) dengan pembanding WDI dan ILO.



\- \*\*Total Periode Tabel:\*\* 47 periode

\- \*\*Periode Beririsan (Bisa Dibandingkan):\*\* 34 periode

\- \*\*Median Selisih (BPS - WDI):\*\* 1.5335 poin persen



\## Pasangan Rekonsiliasi \& Kategori

1\. \*\*P1: var543 vs WDI SL.UEM.TOTL.NE.ZS\*\* (Estimasi Nasional)

&#x20;  - Tumpang tindih: 36 tahun.

&#x20;  - Kategori: `definisi berbeda`, `metode berbeda`.

2\. \*\*P2: var543 vs WDI SL.UEM.TOTL.ZS\*\* (Estimasi Model ILO)

&#x20;  - Tumpang tindih: 34 tahun.

&#x20;  - Kategori: `definisi berbeda`, `metode berbeda`, `vintage berbeda`.

3\. \*\*P3: var543 vs ILO SDG\_0852\_SEX\_AGE\_RT\*\*

&#x20;  - Tumpang tindih: 24 tahun.

&#x20;  - Kategori: `definisi berbeda`, `cakupan berbeda` (BPS semesteran vs ILO tahunan).

4\. \*\*P4: ILO Disabilitas (SDG\_0852\_SEX\_DSB\_RT)\*\*

&#x20;  - Tidak ada padanan BPS. Dijadikan konteks saja.



\## Mengapa Dua Versi WDI Berbeda?

WDI `NE.ZS` adalah angka riil yang dilaporkan otoritas negara (BPS). Sedangkan WDI `ZS` adalah hasil pemodelan statistik ILO. Karena sumber estimasinya berbeda (survei vs model), selisihnya wajar dan dikategorikan sebagai perbedaan metode. Selisih ini tidak dihapus.



\## Tautan File Terkait

\- \*\*Tabel Data (CSV):\*\* `results/124450007/tabel\_nasional.csv`

\- \*\*Metrik (JSON):\*\* `results/124450007/metrics.json`

\- \*\*Kode Program:\*\* `src/skala/tabel\_nasional.py`

