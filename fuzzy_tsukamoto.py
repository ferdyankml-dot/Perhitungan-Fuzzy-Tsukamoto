"""Implementasi perhitungan matematis Metode Fuzzy Tsukamoto untuk SPK WiFi."""

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

HARGA_MIN = 500_000.0
HARGA_MAX = 2_500_000.0

KECEPATAN_MIN = 50.0
KECEPATAN_MAX = 500.0

KUALITAS_MIN = 20.0
KUALITAS_MAX = 100.0


@dataclass(frozen=True)
class FuzzyResult:
    """Menyimpan seluruh hasil perhitungan Fuzzy Tsukamoto untuk satu alternatif."""

    biaya: float
    kecepatan: float
    mu_murah: float
    mu_mahal: float
    mu_lambat: float
    mu_cepat: float
    rules_df: pd.DataFrame
    total_alpha_z: float
    total_alpha: float
    z_crisp: float


def linear_turun(x: float | np.ndarray, min_val: float, max_val: float) -> float | np.ndarray:
    """Hitung derajat keanggotaan kurva linear turun."""
    mu = (max_val - np.asarray(x, dtype=float)) / (max_val - min_val)
    clipped = np.clip(mu, 0.0, 1.0)
    return float(clipped) if np.isscalar(x) else clipped


def linear_naik(x: float | np.ndarray, min_val: float, max_val: float) -> float | np.ndarray:
    """Hitung derajat keanggotaan kurva linear naik."""
    mu = (np.asarray(x, dtype=float) - min_val) / (max_val - min_val)
    clipped = np.clip(mu, 0.0, 1.0)
    return float(clipped) if np.isscalar(x) else clipped


def invers_buruk(alpha: float, min_val: float = KUALITAS_MIN, max_val: float = KUALITAS_MAX) -> float:
    """Hitung nilai z untuk himpunan Kualitas Buruk (Linear Turun)."""
    return float(max_val - (alpha * (max_val - min_val)))


def invers_baik(alpha: float, min_val: float = KUALITAS_MIN, max_val: float = KUALITAS_MAX) -> float:
    """Hitung nilai z untuk himpunan Kualitas Baik (Linear Naik)."""
    return float(min_val + (alpha * (max_val - min_val)))


def hitung_tsukamoto(
    biaya: float,
    kecepatan: float,
    bulatkan_mu: bool = True,
    desimal_mu: int = 3,
) -> FuzzyResult:
    """Jalankan fuzzifikasi, inferensi 4 aturan, dan defuzzifikasi Tsukamoto."""
    mu_murah = float(linear_turun(biaya, HARGA_MIN, HARGA_MAX))
    mu_mahal = float(linear_naik(biaya, HARGA_MIN, HARGA_MAX))
    mu_lambat = float(linear_turun(kecepatan, KECEPATAN_MIN, KECEPATAN_MAX))
    mu_cepat = float(linear_naik(kecepatan, KECEPATAN_MIN, KECEPATAN_MAX))

    if bulatkan_mu:
        mu_murah = round(mu_murah, desimal_mu)
        mu_mahal = round(mu_mahal, desimal_mu)
        mu_lambat = round(mu_lambat, desimal_mu)
        mu_cepat = round(mu_cepat, desimal_mu)

    aturan_spesifikasi = [
        ("Rule 1", "Mahal", "Lambat", mu_mahal, mu_lambat, "Buruk", invers_buruk),
        ("Rule 2", "Mahal", "Cepat", mu_mahal, mu_cepat, "Buruk", invers_buruk),
        ("Rule 3", "Murah", "Lambat", mu_murah, mu_lambat, "Buruk", invers_buruk),
        ("Rule 4", "Murah", "Cepat", mu_murah, mu_cepat, "Baik", invers_baik),
    ]

    baris_aturan: list[dict[str, Any]] = []
    for nama, label_harga, label_kec, mu_h, mu_k, output_label, fn_invers in aturan_spesifikasi:
        alpha = float(np.minimum(mu_h, mu_k))
        z_val = fn_invers(alpha)
        alpha_z = alpha * z_val
        baris_aturan.append(
            {
                "Aturan": nama,
                "Harga": f"{label_harga} ({mu_h:.3f})",
                "Kecepatan": f"{label_kec} ({mu_k:.3f})",
                "Output Kualitas": output_label,
                "Alpha (MIN)": alpha,
                "Nilai z": z_val,
                "Alpha * z": alpha_z,
            }
        )

    rules_df = pd.DataFrame(baris_aturan)
    total_alpha_z = float(rules_df["Alpha * z"].sum())
    total_alpha = float(rules_df["Alpha (MIN)"].sum())
    z_crisp = float(total_alpha_z / total_alpha) if total_alpha > 0 else 0.0

    return FuzzyResult(
        biaya=float(biaya),
        kecepatan=float(kecepatan),
        mu_murah=mu_murah,
        mu_mahal=mu_mahal,
        mu_lambat=mu_lambat,
        mu_cepat=mu_cepat,
        rules_df=rules_df,
        total_alpha_z=total_alpha_z,
        total_alpha=total_alpha,
        z_crisp=z_crisp,
    )


def evaluasi_provider(df_provider: pd.DataFrame, bulatkan_mu: bool = True) -> pd.DataFrame:
    """Hitung skor kualitas dan peringkat untuk tabel alternatif provider WiFi."""
    hasil_skor: list[float] = []
    kategori_list: list[str] = []

    for _, row in df_provider.iterrows():
        biaya = float(row["Biaya (Rp)"])
        kecepatan = float(row["Kecepatan (Mbps)"])
        res = hitung_tsukamoto(biaya, kecepatan, bulatkan_mu=bulatkan_mu)
        hasil_skor.append(round(res.z_crisp, 3))
        if res.z_crisp >= 75:
            kategori_list.append("Sangat Baik")
        elif res.z_crisp >= 60:
            kategori_list.append("Baik")
        elif res.z_crisp >= 40:
            kategori_list.append("Cukup")
        else:
            kategori_list.append("Kurang")

    df_hasil = df_provider.copy()
    df_hasil["Skor Kualitas (Z)"] = hasil_skor
    df_hasil["Kategori"] = kategori_list
    df_hasil = df_hasil.sort_values(
        by=["Skor Kualitas (Z)", "Kecepatan (Mbps)", "Biaya (Rp)"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    df_hasil.insert(0, "Ranking", np.arange(1, len(df_hasil) + 1))
    return df_hasil
