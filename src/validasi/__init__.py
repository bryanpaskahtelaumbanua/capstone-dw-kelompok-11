import os
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SILVER_PATH = ROOT / "data" / "silver" / "silver.parquet"
DEFAULT_PANEL_PATH = ROOT / "data" / "gold" / "panel.parquet"
DEFAULT_NASIONAL_PATH = ROOT / "data" / "gold" / "tabel_nasional.parquet"
DEFAULT_REKON_PATH = ROOT / "results" / "124450007" / "tabel_nasional.csv"


def _muat_dataframe(sumber_data) -> pd.DataFrame | None:
    if sumber_data is None:
        return None
    if isinstance(sumber_data, pd.DataFrame):
        return sumber_data
    if isinstance(sumber_data, (str, Path)) and os.path.exists(sumber_data):
        path_str = str(sumber_data)
        if path_str.endswith(".parquet"):
            return pd.read_parquet(path_str)
        if path_str.endswith(".csv"):
            return pd.read_csv(path_str)
    return None


def validasi_silver(df: pd.DataFrame) -> dict:
    """
    Aturan validasi dasar tabel Silver (Sprint 1 - Kasus 11: Pengangguran Terbuka).
    """
    aturan_total = 0
    aturan_lolos = 0
    error_log = []

    # 1. Kelengkapan 11 kolom wajib Silver
    aturan_total += 1
    kolom_wajib = [
        "sumber", "seri_kode", "wilayah_kode", "nama_wilayah",
        "periode", "jenis_periode", "rincian", "nilai",
        "satuan", "_berkas_raw", "_sha256_raw"
    ]
    kolom_hilang = [k for k in kolom_wajib if k not in df.columns]
    if not kolom_hilang:
        aturan_lolos += 1
    else:
        raise ValueError(f"[ATURAN 1 GAGAL] Kolom wajib Silver hilang: {kolom_hilang}")

    # 2. Rentang nilai 0-100 dan tidak kosong
    aturan_total += 1
    nilai_invalid = df[df["nilai"].isna() | (df["nilai"] < 0) | (df["nilai"] > 100)]
    if nilai_invalid.empty:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 2 GAGAL] {len(nilai_invalid)} baris memiliki nilai di luar rentang 0-100 atau NaN."
        )

    # 3. Kesesuaian jenis_periode dan format periode
    aturan_total += 1
    salah_tahun = df[
        (df["jenis_periode"] == "tahun")
        & (~df["periode"].astype(str).str.match(r"^\d{4}$"))
    ]
    salah_triwulan = df[
        (df["jenis_periode"] == "triwulan")
        & (~df["periode"].astype(str).str.match(r"^\d{4}-Q[1-4]$"))
    ]
    salah_bulan = df[
        (df["jenis_periode"] == "bulan")
        & (~df["periode"].astype(str).str.match(r"^\d{4}-(0[1-9]|1[0-2])$"))
    ]
    salah_semester = df[
        (df["jenis_periode"] == "semester")
        & (~df["periode"].astype(str).str.match(r"^\d{4}-S[1-2]$"))
    ]
    jenis_tak_dikenal = df[
        ~df["jenis_periode"].isin(["tahun", "triwulan", "bulan", "semester"])
    ]

    total_salah_periode = (
        len(salah_tahun)
        + len(salah_triwulan)
        + len(salah_bulan)
        + len(salah_semester)
        + len(jenis_tak_dikenal)
    )
    if total_salah_periode == 0:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 3 GAGAL] {total_salah_periode} baris memiliki format periode tidak sesuai jenis_periode."
        )

    # 4. Keunikan kunci Silver
    aturan_total += 1
    kunci_unik = [
        "sumber", "seri_kode", "wilayah_kode",
        "periode", "jenis_periode", "rincian", "_berkas_raw"
    ]
    duplikat = df[df.duplicated(subset=kunci_unik, keep=False)]
    if duplikat.empty:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 4 GAGAL] {len(duplikat)} baris duplikat pada kunci unik Silver."
        )

    # 5. Konsistensi satuan per seri_kode
    aturan_total += 1
    satuan_per_seri = df.groupby("seri_kode")["satuan"].nunique()
    seri_ganda_satuan = satuan_per_seri[satuan_per_seri > 1]
    satuan_bukan_persen = df[df["satuan"].astype(str).str.lower() != "persen"]

    if seri_ganda_satuan.empty and satuan_bukan_persen.empty:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 5 GAGAL] Satuan tidak konsisten (seri satuan ganda: {list(seri_ganda_satuan.index)}, non-persen: {len(satuan_bukan_persen)} baris)."
        )

    if error_log:
        raise ValueError("Validasi Silver Gagal:\n" + "\n".join(error_log))

    print(f"  [Validasi Silver] LOLOS {aturan_lolos}/{aturan_total} aturan ({len(df):,} baris).")
    return {
        "aturan_validasi": aturan_total,
        "aturan_lolos": aturan_lolos,
        "baris_silver_divalidasi": len(df),
    }


def validasi_gold(df_silver: pd.DataFrame, gold_data=None, rekon_path: Path = DEFAULT_REKON_PATH) -> dict:
    """
    Aturan validasi Gold & Rekonsiliasi (Sprint 2 - Kasus 11: Pengangguran Terbuka).
    Mencakup:
      - Aturan 6: Kunci panel (wilayah_kode, periode) & nasional (seri_kode, periode) unik
      - Aturan 7: Satuan satu per indikator (var543_total & tiap seri nasional = 'persen')
      - Aturan 8: Setiap sel Gold punya pasangan nilai & jejak berkas yang cocok di Silver
      - Aturan 9: Tidak ada rincian kelompok umur ILO tumpang tindih pada tabel nasional
      - Aturan 10: Setiap baris rekonsiliasi berpasangan punya kategori valid
    """
    df_panel = None
    df_nasional = None

    if isinstance(gold_data, dict):
        df_panel = _muat_dataframe(gold_data.get("panel"))
        df_nasional = _muat_dataframe(gold_data.get("nasional"))
    elif isinstance(gold_data, pd.DataFrame):
        df_panel = gold_data

    if df_panel is None:
        df_panel = _muat_dataframe(DEFAULT_PANEL_PATH)
    if df_nasional is None:
        df_nasional = _muat_dataframe(DEFAULT_NASIONAL_PATH)

    if df_panel is None or df_panel.empty:
        raise ValueError("[VALIDASI GOLD GAGAL] Tabel Gold panel (data/gold/panel.parquet) tidak ditemukan atau kosong.")
    if df_nasional is None or df_nasional.empty:
        raise ValueError("[VALIDASI GOLD GAGAL] Tabel Gold nasional (data/gold/tabel_nasional.parquet) tidak ditemukan atau kosong.")

    aturan_total = 0
    aturan_lolos = 0
    error_log = []

    # 6. Kunci panel unik & kunci tabel nasional unik
    aturan_total += 1
    dup_panel = df_panel[df_panel.duplicated(subset=["wilayah_kode", "periode"], keep=False)]
    dup_nas = df_nasional[df_nasional.duplicated(subset=["seri_kode", "periode"], keep=False)]
    if dup_panel.empty and dup_nas.empty:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 6 GAGAL] Kunci Gold tidak unik (panel duplikat: {len(dup_panel)}, nasional duplikat: {len(dup_nas)})."
        )

    # 7. Satuan satu per indikator
    aturan_total += 1
    satuan_var543_silver = df_silver.loc[df_silver["seri_kode"] == "var543", "satuan"].dropna().unique()
    satuan_per_seri_nas = df_nasional.groupby("seri_kode")["satuan"].nunique()
    seri_nas_ganda = satuan_per_seri_nas[satuan_per_seri_nas > 1]
    satuan_nas_invalid = df_nasional[df_nasional["satuan"].astype(str).str.lower() != "persen"]

    if (
        len(satuan_var543_silver) == 1
        and str(satuan_var543_silver[0]).lower() == "persen"
        and seri_nas_ganda.empty
        and satuan_nas_invalid.empty
    ):
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 7 GAGAL] Satuan per indikator tidak tunggal/tidak konsisten "
            f"(var543={list(satuan_var543_silver)}, nasional_ganda={list(seri_nas_ganda.index)})."
        )

    # 8. Setiap sel Gold punya pasangan di Silver (nilai & jejak _berkas_raw + _sha256_raw cocok)
    aturan_total += 1
    s_cmp = df_silver.copy()
    s_cmp["wilayah_kode_str"] = s_cmp["wilayah_kode"].astype(str)
    s_cmp["periode_str"] = s_cmp["periode"].astype(str)

    s_panel_ref = s_cmp[
        (s_cmp["seri_kode"] == "var543") & (s_cmp["rincian"] == "total")
    ][["wilayah_kode_str", "periode_str", "nilai", "_berkas_raw", "_sha256_raw"]].drop_duplicates()

    p_cek = df_panel.copy()
    p_cek["wilayah_kode_str"] = p_cek["wilayah_kode"].astype(str)
    p_cek["periode_str"] = p_cek["periode"].astype(str)
    gabung_panel = p_cek.merge(
        s_panel_ref,
        on=["wilayah_kode_str", "periode_str", "_berkas_raw", "_sha256_raw"],
        how="left",
    )
    panel_tanpa_pasangan = gabung_panel[
        gabung_panel["nilai"].isna()
        | ~np.isclose(gabung_panel["var543_total"], gabung_panel["nilai"], rtol=1e-9, atol=1e-9)
    ]

    seri_di_silver = set(s_cmp["seri_kode"].unique())
    nas_dalam_silver = df_nasional[df_nasional["seri_kode"].isin(seri_di_silver)].copy()
    nas_dalam_silver["wilayah_kode_str"] = nas_dalam_silver["wilayah_kode"].astype(str)
    nas_dalam_silver["periode_str"] = nas_dalam_silver["periode"].astype(str)

    s_nas_ref = s_cmp[
        ["seri_kode", "wilayah_kode_str", "periode_str", "rincian", "nilai", "_berkas_raw", "_sha256_raw"]
    ].drop_duplicates()
    gabung_nas = nas_dalam_silver.merge(
        s_nas_ref,
        on=["seri_kode", "wilayah_kode_str", "periode_str", "rincian", "_berkas_raw", "_sha256_raw"],
        how="left",
    )
    nas_tanpa_pasangan = gabung_nas[
        gabung_nas["nilai"].isna()
        | ~np.isclose(gabung_nas["nilai_nasional"], gabung_nas["nilai"], rtol=1e-9, atol=1e-9)
    ]

    if panel_tanpa_pasangan.empty and nas_tanpa_pasangan.empty:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 8 GAGAL] Sel Gold tanpa pasangan cocok di Silver "
            f"(panel: {len(panel_tanpa_pasangan)} sel, nasional: {len(nas_tanpa_pasangan)} baris)."
        )

    # 9. Pencegahan tumpang tindih kelompok umur ILO pada tabel nasional Gold
    aturan_total += 1
    df_ilo_nas = df_nasional[df_nasional["sumber"].astype(str).str.upper().str.contains("ILO")]
    tumpang_tindih_ilo = 0
    for (seri, wil, per), grup in df_ilo_nas.groupby(["seri_kode", "wilayah_kode", "periode"]):
        if grup["rincian"].nunique() > 1:
            tumpang_tindih_ilo += 1
    if tumpang_tindih_ilo == 0:
        aturan_lolos += 1
    else:
        error_log.append(
            f"[ATURAN 9 GAGAL] Ditemukan {tumpang_tindih_ilo} grup ILO dengan rincian tumpang tindih di tabel nasional."
        )

    # 10. Setiap baris rekonsiliasi berpasangan punya kategori valid
    aturan_total += 1
    df_rekon = _muat_dataframe(rekon_path)
    if df_rekon is None or df_rekon.empty:
        error_log.append(f"[ATURAN 10 GAGAL] Berkas tabel rekonsiliasi tidak ditemukan atau kosong: {rekon_path}")
    elif "kategori" not in df_rekon.columns:
        error_log.append("[ATURAN 10 GAGAL] Kolom 'kategori' tidak ditemukan pada tabel rekonsiliasi.")
    else:
        # Pasangan rekonsiliasi utama: var543 (BPS) berpasangan dengan SL.UEM.TOTL.ZS (WDI)
        ada_utama = df_rekon["var543"].notna() if "var543" in df_rekon.columns else pd.Series(False, index=df_rekon.index)
        ada_pembanding = df_rekon["SL.UEM.TOTL.ZS"].notna() if "SL.UEM.TOTL.ZS" in df_rekon.columns else pd.Series(False, index=df_rekon.index)
        baris_berpasangan = df_rekon[ada_utama & ada_pembanding]

        kat_kosong = baris_berpasangan[
            baris_berpasangan["kategori"].isna()
            | (baris_berpasangan["kategori"].astype(str).str.strip() == "")
            | (baris_berpasangan["kategori"].astype(str).str.strip().str.lower() == "tanpa pasangan")
        ]
        if not baris_berpasangan.empty and kat_kosong.empty:
            aturan_lolos += 1
        else:
            error_log.append(
                f"[ATURAN 10 GAGAL] {len(kat_kosong)} dari {len(baris_berpasangan)} baris rekonsiliasi berpasangan tidak memiliki kategori valid."
            )

    if error_log:
        raise ValueError("Validasi Gold & Rekonsiliasi Gagal:\n" + "\n".join(error_log))

    print(
        f"  [Validasi Gold] LOLOS {aturan_lolos}/{aturan_total} aturan "
        f"(panel: {len(df_panel):,} sel, nasional: {len(df_nasional):,} baris, "
        f"rekonsiliasi berpasangan: {len(baris_berpasangan)}/{len(df_rekon)} baris berkategori)."
    )
    return {
        "aturan_validasi": aturan_total,
        "aturan_lolos": aturan_lolos,
        "sel_panel_divalidasi": len(df_panel),
        "baris_nasional_divalidasi": len(df_nasional),
        "baris_rekonsiliasi_berpasangan": len(baris_berpasangan),
    }


def jalankan(silver_data=None, gold_data=None) -> dict:
    """
    Entrypoint resmi yang dipanggil oleh pipeline.py:
    validasi.jalankan(h["silver"], h["gold"])
    """
    ringkasan = {
        "aturan_validasi": 0,
        "aturan_lolos": 0,
    }

    df_silver = _muat_dataframe(silver_data)
    if df_silver is None:
        df_silver = _muat_dataframe(DEFAULT_SILVER_PATH)

    if df_silver is None or df_silver.empty:
        raise ValueError("Tabel Silver tidak tersedia untuk divalidasi.")

    res_silver = validasi_silver(df_silver)
    ringkasan["aturan_validasi"] += res_silver["aturan_validasi"]
    ringkasan["aturan_lolos"] += res_silver["aturan_lolos"]

    res_gold = validasi_gold(df_silver, gold_data)
    ringkasan["aturan_validasi"] += res_gold["aturan_validasi"]
    ringkasan["aturan_lolos"] += res_gold["aturan_lolos"]

    return ringkasan
