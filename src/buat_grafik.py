from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from src.analisis_statistik import (
    DEFAULT_SAMPEL,
    format_id,
    hitung_statistik_lengkap,
)


DEFAULT_OUT_DIR = Path("outputs/grafik")


def atur_gaya_umum() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial"],
            "axes.edgecolor": "#333333",
            "axes.linewidth": 1.1,
            "grid.color": "#e0e0e0",
            "grid.linewidth": 0.8,
        }
    )


def gambar_histogram(hasil: dict[str, Any], jalur_keluaran: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=200)
    panel = [
        (axes[0], hasil["x"], hasil["mean_x"], "Screen Time per Hari (X) (jam)", "#3b82f6"),
        (axes[1], hasil["y"], hasil["mean_y"], "Durasi Tidur per Hari (Y) (jam)", "#10b981"),
    ]
    for ax, data_arr, rata_rata, judul_sub, warna in panel:
        ax.hist(data_arr, bins=10, color=warna, alpha=0.82, edgecolor="#ffffff", linewidth=1.1)
        ax.axvline(
            rata_rata,
            color="#dc2626",
            linestyle="--",
            linewidth=2.0,
            label=f"Rata-rata = {format_id(rata_rata, 2)} jam",
        )
        ax.set_title(judul_sub, fontsize=11.5, fontweight="bold", pad=8)
        ax.set_xlabel("Durasi (jam/hari)", fontsize=10)
        ax.set_ylabel("Frekuensi (Responden)", fontsize=10)
        ax.grid(axis="y", alpha=0.8)
        ax.set_axisbelow(True)
        ax.legend(loc="upper right", frameon=True, framealpha=0.94)

    fig.suptitle(
        f"Distribusi Screen Time dan Durasi Tidur per Hari (n = {hasil['n']})",
        fontsize=13.5,
        fontweight="bold",
        y=1.02,
    )
    fig.tight_layout()
    fig.savefig(jalur_keluaran, dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)


def gambar_kurva_t(hasil: dict[str, Any], tingkat: int, jalur_keluaran: Path) -> None:
    df = hasil["df"]
    my = hasil["mean_y"]
    se_y = hasil["se_y"]
    item = hasil["interval_kepercayaan"][tingkat]
    lo, hi = item["mean_y_bawah"], item["mean_y_atas"]

    x_grid = np.linspace(6.55, 7.35, 500)
    y_dens = stats.t.pdf((x_grid - my) / se_y, df=df) / se_y

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    ax.plot(x_grid, y_dens, color="#1f77b4", linewidth=2.4)
    mask_ci = (x_grid >= lo) & (x_grid <= hi)
    ax.fill_between(
        x_grid[mask_ci],
        0,
        y_dens[mask_ci],
        color="#1f77b4",
        alpha=0.28,
        label=f"Interval Kepercayaan {tingkat}%",
    )
    ax.axvline(my, color="#111111", linestyle="--", linewidth=2.0, label=f"Mean Sampel = {format_id(my)}")
    ax.axvline(lo, color="#dc2626", linestyle="--", linewidth=2.0, label=f"Batas Bawah = {format_id(lo)}")
    ax.axvline(hi, color="#16a34a", linestyle="--", linewidth=2.0, label=f"Batas Atas = {format_id(hi)}")

    ax.set_xlim(6.55, 7.35)
    ax.set_ylim(0, 5.0)
    ax.set_title(
        f"Distribusi T (df = {df}) pada Tingkat Kepercayaan {tingkat}% untuk μY",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Rata-rata Durasi Tidur Populasi μY (jam/hari)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Densitas", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=9.5)

    fig.tight_layout()
    fig.savefig(jalur_keluaran, dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)


def gambar_kurva_chi2(hasil: dict[str, Any], tingkat: int, jalur_keluaran: Path) -> None:
    df = hasil["df"]
    var_y = hasil["var_y"]
    item = hasil["interval_kepercayaan"][tingkat]
    c_lo, c_hi = item["chi2_bawah"], item["chi2_atas"]
    v_lo, v_hi = item["var_y_bawah"], item["var_y_atas"]

    x_grid = np.linspace(55.0, 150.0, 500)
    y_dens = stats.chi2.pdf(x_grid, df=df)

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    ax.plot(x_grid, y_dens, color="#1f77b4", linewidth=2.4)
    mask_ci = (x_grid >= c_lo) & (x_grid <= c_hi)
    ax.fill_between(
        x_grid[mask_ci],
        0,
        y_dens[mask_ci],
        color="#1f77b4",
        alpha=0.28,
        label=f"Area {tingkat}%: σ²Y ∈ [{format_id(v_lo)} ; {format_id(v_hi)}]",
    )
    ax.axvline(df, color="#111111", linestyle="--", linewidth=2.0, label=f"df = {df} (S²Y = {format_id(var_y)})")
    ax.axvline(
        c_lo,
        color="#dc2626",
        linestyle="--",
        linewidth=2.0,
        label=f"χ² bawah = {format_id(c_lo, 2)} (σ² atas = {format_id(v_hi)})",
    )
    ax.axvline(
        c_hi,
        color="#16a34a",
        linestyle="--",
        linewidth=2.0,
        label=f"χ² atas = {format_id(c_hi, 2)} (σ² bawah = {format_id(v_lo)})",
    )

    ax.set_xlim(55.0, 150.0)
    ax.set_ylim(0, 0.034)
    ax.set_title(
        f"Distribusi Chi-Square (df = {df}) Tingkat Kepercayaan {tingkat}% untuk σ²Y",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Nilai Chi-Square (χ²)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Densitas", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=9.2)

    fig.tight_layout()
    fig.savefig(jalur_keluaran, dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)


def gambar_kurva_f(hasil: dict[str, Any], jalur_keluaran: Path) -> None:
    uf = hasil["uji_f"]
    d1, d2 = uf["d1"], uf["d2"]
    f_hit = uf["f_hitung"]
    f_05 = uf["f_kritis"]["0.05_satu_arah"]
    f_01 = uf["f_kritis"]["0.01_satu_arah"]

    x_grid = np.linspace(0.001, 3.0, 500)
    y_dens = stats.f.pdf(x_grid, dfn=d1, dfd=d2)

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=200)
    ax.plot(x_grid, y_dens, color="#1f77b4", linewidth=2.4)

    mask_terima = x_grid <= f_05
    mask_tolak = x_grid >= f_05
    ax.fill_between(x_grid[mask_terima], 0, y_dens[mask_terima], color="#3b82f6", alpha=0.28, label="Area Penerimaan H₀")
    ax.fill_between(x_grid[mask_tolak], 0, y_dens[mask_tolak], color="#ef4444", alpha=0.38, label="Area Penolakan H₀ (α = 5%)")

    ax.axvline(f_hit, color="#111111", linestyle="--", linewidth=2.0, label=f"F hitung = {format_id(f_hit)}")
    ax.axvline(f_05, color="#dc2626", linestyle="--", linewidth=2.0, label=f"f₀,₀₅({d1},{d2}) = {format_id(f_05)}")
    ax.axvline(f_01, color="#16a34a", linestyle="--", linewidth=2.0, label=f"f₀,₀₁({d1},{d2}) = {format_id(f_01)}")

    ax.text(f_hit + 0.03, 1.32, f"F = {format_id(f_hit, 2)}", color="#111111", fontsize=10, fontweight="bold")
    ax.text(f_05 + 0.03, 0.86, f"f₀,₀₅ = {format_id(f_05, 2)}", color="#dc2626", fontsize=10, fontweight="bold")
    ax.text(f_01 + 0.03, 0.52, f"f₀,₀₁ = {format_id(f_01, 2)}", color="#16a34a", fontsize=10, fontweight="bold")

    ax.set_xlim(0.0, 3.0)
    ax.set_ylim(0.0, 1.65)
    ax.set_title(
        f"Distribusi F({d1}, {d2}) — Uji Perbandingan Variansi Durasi Tidur",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("Rasio Variansi (F)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Densitas", fontsize=11, fontweight="bold")
    ax.grid(True, alpha=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=9.5)

    fig.tight_layout()
    fig.savefig(jalur_keluaran, dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)


def gambar_scatter_regresi(hasil: dict[str, Any], jalur_keluaran: Path) -> None:
    df_sampel = hasil["df_sampel"]
    reg = hasil["regresi"]
    a, b = reg["intersep"], reg["slope"]

    laki = df_sampel[df_sampel["gender"] == "Male"]
    perempuan = df_sampel[df_sampel["gender"] == "Female"]

    fig, ax = plt.subplots(figsize=(9.5, 5.5), dpi=200)
    ax.scatter(
        laki["screen_time_hours"],
        laki["sleep_hours"],
        s=52,
        color="#3b82f6",
        alpha=0.85,
        edgecolors="#ffffff",
        linewidths=0.8,
        label=f"Laki-laki (n = {len(laki)})",
    )
    ax.scatter(
        perempuan["screen_time_hours"],
        perempuan["sleep_hours"],
        s=52,
        color="#ec4899",
        alpha=0.85,
        edgecolors="#ffffff",
        linewidths=0.8,
        label=f"Perempuan (n = {len(perempuan)})",
    )

    x_garis = np.array([float(np.min(hasil["x"])), float(np.max(hasil["x"]))])
    y_garis = a + b * x_garis
    tanda_b = "−" if b < 0 else "+"
    persamaan = f"Ŷ = {format_id(a)} {tanda_b} {format_id(abs(b))}X"
    ax.plot(x_garis, y_garis, color="#7c2d12", linewidth=2.6, label=persamaan)

    tanda_r = "−" if reg["r"] < 0 else ""
    tanda_t = "−" if reg["t_hitung"] < 0 else ""
    kotak_info = (
        f"{persamaan}\n"
        f"r = {tanda_r}{format_id(abs(reg['r']))}  |  R² = {format_id(reg['r2'])}\n"
        f"t-hitung = {tanda_t}{format_id(abs(reg['t_hitung']))} (p < 0,05)"
    )
    ax.text(
        0.025,
        0.04,
        kotak_info,
        transform=ax.transAxes,
        fontsize=9.5,
        color="#333333",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#fff7ed", edgecolor="#9a3412", alpha=0.95),
    )

    ax.set_xlim(1.8, 14.8)
    ax.set_ylim(4.2, 9.6)
    ax.set_title(
        "Scatter Plot & Garis Regresi Linier Sederhana\nScreen Time (X) vs Durasi Tidur (Y)",
        fontsize=13,
        fontweight="bold",
        pad=10,
    )
    ax.set_xlabel("Durasi Screen Time per Hari (jam)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Durasi Tidur per Hari (jam)", fontsize=11, fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.7)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", frameon=True, framealpha=0.94, fontsize=9.5)

    fig.tight_layout()
    fig.savefig(jalur_keluaran, dpi=200, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)


def jalankan_buat_grafik(
    jalur_sampel: Path = DEFAULT_SAMPEL,
    direktori_keluaran: Path = DEFAULT_OUT_DIR,
) -> list[Path]:
    atur_gaya_umum()
    hasil = hitung_statistik_lengkap(jalur_sampel)
    direktori_keluaran.mkdir(parents=True, exist_ok=True)

    daftar_tugas = [
        ("chart_21_histogram.png", lambda p: gambar_histogram(hasil, p)),
        ("chart_312_t_90.png", lambda p: gambar_kurva_t(hasil, 90, p)),
        ("chart_312_t_95.png", lambda p: gambar_kurva_t(hasil, 95, p)),
        ("chart_312_chi2_90.png", lambda p: gambar_kurva_chi2(hasil, 90, p)),
        ("chart_312_chi2_95.png", lambda p: gambar_kurva_chi2(hasil, 95, p)),
        ("chart_34_f_dist.png", lambda p: gambar_kurva_f(hasil, p)),
        ("chart_35_scatter.png", lambda p: gambar_scatter_regresi(hasil, p)),
    ]

    daftar_keluaran: list[Path] = []
    for nama_file, fungsi_gambar in daftar_tugas:
        jalur_png = direktori_keluaran / nama_file
        fungsi_gambar(jalur_png)
        daftar_keluaran.append(jalur_png)
        print(f"Grafik dirender: {jalur_png}")
    return daftar_keluaran


def main() -> int:
    parser = argparse.ArgumentParser(description="Render seluruh grafik statistik menjadi PNG dengan matplotlib.")
    parser.add_argument("--input", type=Path, default=DEFAULT_SAMPEL)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    args = parser.parse_args()
    jalankan_buat_grafik(jalur_sampel=args.input, direktori_keluaran=args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
