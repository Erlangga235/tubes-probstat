from __future__ import annotations

import argparse
from pathlib import Path
import random

import pandas as pd


DEFAULT_INPUT = Path("data/raw/ScreenTime vs MentalWellness.csv")
DEFAULT_FILTERED = Path("data/processed/data_usia_18_30.csv")
DEFAULT_SAMPEL = Path("data/processed/sampel_100_usia_18_30.csv")


def muat_dataset_bersih(jalur: Path) -> pd.DataFrame:
    df = pd.read_csv(jalur, dtype=str, keep_default_na=False)
    kolom_valid = [k for k in df.columns if k and not k.startswith("Unnamed:")]
    return df[kolom_valid].copy()


def saring_rentang_umur(df: pd.DataFrame, umur_min: int, umur_maks: int) -> pd.DataFrame:
    usia_numerik = df["age"].astype(float).astype(int)
    masker = (usia_numerik >= umur_min) & (usia_numerik <= umur_maks)
    return df.loc[masker].reset_index(drop=True)


def ambil_sampel_acak(df: pd.DataFrame, jumlah: int, seed: int) -> pd.DataFrame:
    if jumlah > len(df):
        raise ValueError(
            f"Jumlah sampel ({jumlah}) melebihi populasi tersaring ({len(df)})."
        )
    indeks_terpilih = random.Random(seed).sample(range(len(df)), jumlah)
    df_sampel = df.iloc[indeks_terpilih].sort_values("user_id").reset_index(drop=True)
    return df_sampel


def jalankan_filter_dan_sampel(
    jalur_input: Path = DEFAULT_INPUT,
    jalur_filtered: Path = DEFAULT_FILTERED,
    jalur_sampel: Path = DEFAULT_SAMPEL,
    umur_min: int = 18,
    umur_maks: int = 30,
    jumlah_sampel: int = 100,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df_mentah = muat_dataset_bersih(jalur_input)
    df_terfilter = saring_rentang_umur(df_mentah, umur_min, umur_maks)
    df_sampel = ambil_sampel_acak(df_terfilter, jumlah_sampel, seed)

    jalur_filtered.parent.mkdir(parents=True, exist_ok=True)
    jalur_sampel.parent.mkdir(parents=True, exist_ok=True)
    df_terfilter.to_csv(jalur_filtered, index=False, encoding="utf-8")
    df_sampel.to_csv(jalur_sampel, index=False, encoding="utf-8")

    print(f"Total data mentah            : {len(df_mentah)} baris")
    print(f"Lolos filter usia {umur_min}-{umur_maks}       : {len(df_terfilter)} baris -> {jalur_filtered}")
    print(f"Sampel acak (seed={seed}, n={jumlah_sampel}) : {len(df_sampel)} baris -> {jalur_sampel}")
    return df_terfilter, df_sampel


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Saring rentang usia dan ambil sampel acak dari dataset ScreenTime."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-filter", type=Path, default=DEFAULT_FILTERED)
    parser.add_argument("--output-sampel", type=Path, default=DEFAULT_SAMPEL)
    parser.add_argument("--umur-min", type=int, default=18)
    parser.add_argument("--umur-maks", type=int, default=30)
    parser.add_argument("--jumlah-sampel", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    jalankan_filter_dan_sampel(
        jalur_input=args.input,
        jalur_filtered=args.output_filter,
        jalur_sampel=args.output_sampel,
        umur_min=args.umur_min,
        umur_maks=args.umur_maks,
        jumlah_sampel=args.jumlah_sampel,
        seed=args.seed,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
