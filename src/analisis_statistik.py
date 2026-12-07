from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


DEFAULT_SAMPEL = Path("data/processed/sampel_100_usia_18_30.csv")
DEFAULT_LAPORAN = Path("outputs/ringkasan_statistik.txt")


def format_id(nilai: float, desimal: int = 4) -> str:
    return f"{nilai:.{desimal}f}".replace(".", ",")


def hitung_statistik_lengkap(jalur_sampel: Path = DEFAULT_SAMPEL) -> dict[str, Any]:
    df = pd.read_csv(jalur_sampel)
    n = len(df)
    usia = df["age"].to_numpy(dtype=float)
    x = df["screen_time_hours"].to_numpy(dtype=float)
    y = df["sleep_hours"].to_numpy(dtype=float)
    komposisi_gender = df["gender"].value_counts().to_dict()

    sum_x = float(np.sum(x))
    sum_y = float(np.sum(y))
    sum_x2 = float(np.sum(x ** 2))
    sum_y2 = float(np.sum(y ** 2))
    sum_xy = float(np.sum(x * y))
    mean_x = float(np.mean(x))
    mean_y = float(np.mean(y))
    sxx = float(np.sum((x - mean_x) ** 2))
    syy = float(np.sum((y - mean_y) ** 2))
    sxy = float(np.sum((x - mean_x) * (y - mean_y)))

    var_x = float(np.var(x, ddof=1))
    var_y = float(np.var(y, ddof=1))
    sd_x = float(np.std(x, ddof=1))
    sd_y = float(np.std(y, ddof=1))
    se_y = sd_y / float(np.sqrt(n))
    med_x = float(np.median(x))
    med_y = float(np.median(y))

    df_t = n - 1
    interval_kepercayaan = {}
    for tingkat, alpha in [(90, 0.10), (95, 0.05)]:
        t_c = float(stats.t.ppf(1.0 - alpha / 2.0, df_t))
        galat_y = t_c * se_y
        chi_bawah = float(stats.chi2.ppf(alpha / 2.0, df_t))
        chi_atas = float(stats.chi2.ppf(1.0 - alpha / 2.0, df_t))
        interval_kepercayaan[tingkat] = {
            "alpha": alpha,
            "t_kritis": t_c,
            "galat_mean_y": galat_y,
            "mean_y_bawah": mean_y - galat_y,
            "mean_y_atas": mean_y + galat_y,
            "chi2_bawah": chi_bawah,
            "chi2_atas": chi_atas,
            "var_y_bawah": df_t * var_y / chi_atas,
            "var_y_atas": df_t * var_y / chi_bawah,
        }

    uji_hipotesis_y = {}
    for mu0 in [6.5, 6.8, 7.0, 7.5]:
        t_stat, p_val = stats.ttest_1samp(y, popmean=mu0)
        uji_hipotesis_y[mu0] = {
            "t_hitung": float(t_stat),
            "p_dua_arah": float(p_val),
        }

    t_kritis_satu_arah = {
        tingkat: float(stats.t.ppf(1.0 - alpha, df_t))
        for tingkat, alpha in [(90, 0.10), (95, 0.05), (99, 0.01)]
    }

    kel_rendah = y[x <= med_x]
    kel_tinggi = y[x > med_x]
    var_k1 = float(np.var(kel_rendah, ddof=1))
    var_k2 = float(np.var(kel_tinggi, ddof=1))
    d1 = len(kel_rendah) - 1
    d2 = len(kel_tinggi) - 1
    f_hitung = max(var_k1, var_k2) / min(var_k1, var_k2)
    f_kritis = {
        "0.05_satu_arah": float(stats.f.ppf(0.95, d1, d2)),
        "0.01_satu_arah": float(stats.f.ppf(0.99, d1, d2)),
        "0.025_dua_arah_a05": float(stats.f.ppf(0.975, d1, d2)),
        "0.005_dua_arah_a01": float(stats.f.ppf(0.995, d1, d2)),
    }

    hasil_reg = stats.linregress(x, y)
    slope = float(hasil_reg.slope)
    intersep = float(hasil_reg.intercept)
    r = float(hasil_reg.rvalue)
    r2 = r ** 2
    sse = float(np.sum((y - (intersep + slope * x)) ** 2))
    se_reg = float(np.sqrt(sse / (n - 2)))
    sb_reg = float(hasil_reg.stderr)
    t_reg = slope / sb_reg
    t_kritis_reg = float(stats.t.ppf(0.975, n - 2))

    return {
        "df_sampel": df,
        "n": n,
        "usia": usia,
        "gender": komposisi_gender,
        "x": x,
        "y": y,
        "sum_x": sum_x,
        "sum_y": sum_y,
        "sum_x2": sum_x2,
        "sum_y2": sum_y2,
        "sum_xy": sum_xy,
        "sxx": sxx,
        "syy": syy,
        "sxy": sxy,
        "mean_x": mean_x,
        "med_x": med_x,
        "var_x": var_x,
        "sd_x": sd_x,
        "min_x": float(np.min(x)),
        "max_x": float(np.max(x)),
        "mean_y": mean_y,
        "med_y": med_y,
        "var_y": var_y,
        "sd_y": sd_y,
        "se_y": se_y,
        "min_y": float(np.min(y)),
        "max_y": float(np.max(y)),
        "df": df_t,
        "interval_kepercayaan": interval_kepercayaan,
        "uji_hipotesis_y": uji_hipotesis_y,
        "t_kritis_satu_arah": t_kritis_satu_arah,
        "uji_f": {
            "median_split": med_x,
            "n1": int(len(kel_rendah)),
            "n2": int(len(kel_tinggi)),
            "d1": d1,
            "d2": d2,
            "mean1": float(np.mean(kel_rendah)),
            "mean2": float(np.mean(kel_tinggi)),
            "var1": var_k1,
            "var2": var_k2,
            "sd1": float(np.sqrt(var_k1)),
            "sd2": float(np.sqrt(var_k2)),
            "f_hitung": f_hitung,
            "f_kritis": f_kritis,
        },
        "regresi": {
            "intersep": intersep,
            "slope": slope,
            "r": r,
            "r2": r2,
            "p_value": float(hasil_reg.pvalue),
            "sse": sse,
            "se": se_reg,
            "sb": sb_reg,
            "t_hitung": t_reg,
            "t_kritis": t_kritis_reg,
            "prediksi_10": intersep + slope * 10.0,
            "prediksi_16": intersep + slope * 16.0,
            "prediksi_18": intersep + slope * 18.0,
        },
    }


def susun_teks_laporan(hasil: dict[str, Any]) -> str:
    reg = hasil["regresi"]
    uf = hasil["uji_f"]
    ik = hasil["interval_kepercayaan"]
    baris = [
        "======================================================================",
        "RINGKASAN ANALISIS STATISTIK (TUBES PROBABILITAS & STATISTIKA)",
        "======================================================================",
        f"Jumlah Sampel (n)         : {hasil['n']}",
        f"Rentang Usia              : {int(np.min(hasil['usia']))} - {int(np.max(hasil['usia']))} tahun "
        f"(rata-rata = {format_id(float(np.mean(hasil['usia'])), 2)})",
        f"Komposisi Gender          : Laki-laki = {hasil['gender'].get('Male', 0)}, "
        f"Perempuan = {hasil['gender'].get('Female', 0)}",
        "",
        "--- 1. Statistik Deskriptif & Jumlah Kuadrat ---",
        f"Sum X  = {format_id(hasil['sum_x'], 2)} | Sum Y  = {format_id(hasil['sum_y'], 2)}",
        f"Sum X2 = {format_id(hasil['sum_x2'], 4)} | Sum Y2 = {format_id(hasil['sum_y2'], 4)} | Sum XY = {format_id(hasil['sum_xy'], 4)}",
        f"Sxx    = {format_id(hasil['sxx'], 4)} | Syy    = {format_id(hasil['syy'], 4)} | Sxy    = {format_id(hasil['sxy'], 4)}",
        f"Screen Time (X) : mean={format_id(hasil['mean_x'])}, med={format_id(hasil['med_x'])}, "
        f"var={format_id(hasil['var_x'])}, sd={format_id(hasil['sd_x'])}, "
        f"min={format_id(hasil['min_x'], 2)}, max={format_id(hasil['max_x'], 2)}",
        f"Durasi Tidur (Y): mean={format_id(hasil['mean_y'])}, med={format_id(hasil['med_y'])}, "
        f"var={format_id(hasil['var_y'])}, sd={format_id(hasil['sd_y'])}, "
        f"se={format_id(hasil['se_y'])}, min={format_id(hasil['min_y'], 2)}, max={format_id(hasil['max_y'], 2)}",
        "",
        "--- 2. Interval Kepercayaan Durasi Tidur (Y) ---",
    ]
    for tingkat in (90, 95):
        item = ik[tingkat]
        baris.append(
            f"CI {tingkat}% Mean (t_kritis={format_id(item['t_kritis'])}, galat={format_id(item['galat_mean_y'])}): "
            f"[{format_id(item['mean_y_bawah'])} ; {format_id(item['mean_y_atas'])}]"
        )
        baris.append(
            f"CI {tingkat}% Variansi (chi2=[{format_id(item['chi2_bawah'])} ; {format_id(item['chi2_atas'])}]): "
            f"[{format_id(item['var_y_bawah'])} ; {format_id(item['var_y_atas'])}]"
        )

    baris.append("")
    baris.append(f"--- 3. Uji Hipotesis Rata-rata Durasi Tidur (df = {hasil['df']}) ---")
    for tingkat, t_k in hasil["t_kritis_satu_arah"].items():
        baris.append(f"t_kritis 1-arah ({tingkat}%): {format_id(t_k)}")
    for mu0, info in hasil["uji_hipotesis_y"].items():
        baris.append(
            f"H0: mu_Y = {format_id(mu0, 1)} -> t_hitung = {format_id(info['t_hitung'])}, "
            f"p_value (2-arah) = {format_id(info['p_dua_arah'], 6)}"
        )

    baris.extend(
        [
            "",
            f"--- 4. Uji F Variansi Durasi Tidur (Split Median X = {format_id(uf['median_split'])}) ---",
            f"Kelompok Screen Time <= Median (n1={uf['n1']}): mean={format_id(uf['mean1'])}, var={format_id(uf['var1'])}, sd={format_id(uf['sd1'])}",
            f"Kelompok Screen Time >  Median (n2={uf['n2']}): mean={format_id(uf['mean2'])}, var={format_id(uf['var2'])}, sd={format_id(uf['sd2'])}",
            f"F_hitung = {format_id(uf['f_hitung'])}",
            f"F_kritis({uf['d1']}, {uf['d2']}) alpha=0,05 (1-arah) = {format_id(uf['f_kritis']['0.05_satu_arah'])}, "
            f"alpha=0,01 (1-arah) = {format_id(uf['f_kritis']['0.01_satu_arah'])}",
            "",
            "--- 5. Korelasi dan Regresi Linier Sederhana (X -> Y) ---",
            f"Persamaan Regresi : Y_hat = {format_id(reg['intersep'])} + ({format_id(reg['slope'])})X",
            f"Korelasi (r)      : {format_id(reg['r'])}",
            f"Determinasi (R^2) : {format_id(reg['r2'])} ({format_id(reg['r2'] * 100, 2)}%)",
            f"SSE = {format_id(reg['sse'])}, Se = {format_id(reg['se'])}, Sb = {format_id(reg['sb'])}",
            f"t_hitung regresi  : {format_id(reg['t_hitung'])} (t_kritis 2-arah alpha=0,05 = {format_id(reg['t_kritis'])})",
            f"Prediksi X=10 jam : {format_id(reg['prediksi_10'])} jam",
            f"Prediksi X=16 jam : {format_id(reg['prediksi_16'])} jam",
            f"Prediksi X=18 jam : {format_id(reg['prediksi_18'])} jam",
        ]
    )
    return "\n".join(baris) + "\n"


def jalankan_analisis_statistik(
    jalur_sampel: Path = DEFAULT_SAMPEL,
    jalur_laporan: Path = DEFAULT_LAPORAN,
) -> dict[str, Any]:
    hasil = hitung_statistik_lengkap(jalur_sampel)
    teks = susun_teks_laporan(hasil)
    jalur_laporan.parent.mkdir(parents=True, exist_ok=True)
    jalur_laporan.write_text(teks, encoding="utf-8")
    print(teks)
    print(f"Ringkasan statistik disimpan ke {jalur_laporan}")
    return hasil


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hitung statistik deskriptif, interval kepercayaan, uji hipotesis, uji F, dan regresi."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_SAMPEL)
    parser.add_argument("--output", type=Path, default=DEFAULT_LAPORAN)
    args = parser.parse_args()
    jalankan_analisis_statistik(jalur_sampel=args.input, jalur_laporan=args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
