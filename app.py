"""Aplikasi Web SPK Rekomendasi Provider WiFi menggunakan Metode Fuzzy Tsukamoto."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from fuzzy_tsukamoto import (
    HARGA_MAX,
    HARGA_MIN,
    KECEPATAN_MAX,
    KECEPATAN_MIN,
    KUALITAS_MAX,
    KUALITAS_MIN,
    FuzzyResult,
    evaluasi_provider,
    hitung_tsukamoto,
    linear_naik,
    linear_turun,
)

st.set_page_config(
    page_title="SPK Provider WiFi - Fuzzy Tsukamoto",
    # page_icon="📶",
    layout="wide",
)


def buat_kurva_keanggotaan(hasil: FuzzyResult) -> plt.Figure:
    """Buat figure matplotlib berisi 3 kurva fungsi keanggotaan linear."""
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), dpi=120)

    # 1. Variabel Harga / Biaya
    x_harga = np.linspace(300_000, 2_700_000, 300)
    ax = axes[0]
    ax.plot(x_harga / 1_000_000, linear_turun(x_harga, HARGA_MIN, HARGA_MAX), label="Murah (Turun)", color="#1f77b4", linewidth=2.2)
    ax.plot(x_harga / 1_000_000, linear_naik(x_harga, HARGA_MIN, HARGA_MAX), label="Mahal (Naik)", color="#d62728", linewidth=2.2)
    ax.axvline(hasil.biaya / 1_000_000, color="#333333", linestyle="--", linewidth=1.2, alpha=0.7)
    ax.scatter([hasil.biaya / 1_000_000, hasil.biaya / 1_000_000], [hasil.mu_murah, hasil.mu_mahal], color=["#1f77b4", "#d62728"], zorder=5)
    ax.set_title("Variabel Input 1: Harga / Biaya")
    ax.set_xlabel("Biaya (Juta Rp)")
    ax.set_ylabel("Derajat Keanggotaan (μ)")
    ax.set_ylim(-0.05, 1.1)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="center right", fontsize=8.5)

    # 2. Variabel Kecepatan
    x_kec = np.linspace(0, 550, 300)
    ax = axes[1]
    ax.plot(x_kec, linear_turun(x_kec, KECEPATAN_MIN, KECEPATAN_MAX), label="Lambat (Turun)", color="#ff7f0e", linewidth=2.2)
    ax.plot(x_kec, linear_naik(x_kec, KECEPATAN_MIN, KECEPATAN_MAX), label="Cepat (Naik)", color="#2ca02c", linewidth=2.2)
    ax.axvline(hasil.kecepatan, color="#333333", linestyle="--", linewidth=1.2, alpha=0.7)
    ax.scatter([hasil.kecepatan, hasil.kecepatan], [hasil.mu_lambat, hasil.mu_cepat], color=["#ff7f0e", "#2ca02c"], zorder=5)
    ax.set_title("Variabel Input 2: Kecepatan")
    ax.set_xlabel("Kecepatan (Mbps)")
    ax.set_ylabel("Derajat Keanggotaan (μ)")
    ax.set_ylim(-0.05, 1.1)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="center right", fontsize=8.5)

    # 3. Variabel Output Kualitas
    x_kual = np.linspace(0, 110, 300)
    ax = axes[2]
    ax.plot(x_kual, linear_turun(x_kual, KUALITAS_MIN, KUALITAS_MAX), label="Buruk (Turun)", color="#9467bd", linewidth=2.2)
    ax.plot(x_kual, linear_naik(x_kual, KUALITAS_MIN, KUALITAS_MAX), label="Baik (Naik)", color="#17becf", linewidth=2.2)
    ax.axvline(hasil.z_crisp, color="#111111", linestyle="--", linewidth=1.5, label=f"Output Z = {hasil.z_crisp:.3f}")
    ax.set_title("Variabel Output: Kualitas")
    ax.set_xlabel("Skor Kualitas (Z)")
    ax.set_ylabel("Derajat Keanggotaan (α)")
    ax.set_ylim(-0.05, 1.1)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="center right", fontsize=8.5)

    fig.tight_layout()
    return fig


def buat_grafik_perbandingan(df_ranking: pd.DataFrame) -> plt.Figure:
    """Buat grafik batang perbandingan skor kualitas provider WiFi."""
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=120)
    providers = df_ranking["Provider"].astype(str).tolist()
    scores = df_ranking["Skor Kualitas (Z)"].tolist()
    colors = ["#2ca02c" if idx == 0 else "#4c78a8" for idx in range(len(providers))]

    bars = ax.bar(providers, scores, color=colors, width=0.55, edgecolor="#222222", linewidth=0.7)
    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{score:.3f}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    ax.set_title("Perbandingan Skor Kualitas Provider WiFi (Fuzzy Tsukamoto)")
    ax.set_xlabel("Provider WiFi")
    ax.set_ylabel("Skor Kualitas (Z)")
    ax.set_ylim(0, 110)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    return fig


def render_sidebar() -> bool:
    """Render sidebar berisi informasi model dan opsi pembulatan."""
    with st.sidebar:
        st.header("Konfigurasi Model")
        bulatkan_mu = st.checkbox(
            "Pembulatan μ 3 desimal",
            value=True,
            help=(
                "Mengikuti pembulatan 3 angka di belakang koma pada nilai derajat "
                "keanggotaan μ sehingga input Biaya=1.000.000 & Kecepatan=300 "
                "menghasilkan Output Crisp 69.653."
            ),
        )
        st.divider()
        st.subheader("Parameter Batas Linear")
        st.markdown(
            """
            - **Harga / Biaya:** Rp 500.000 – Rp 2.500.000
            - **Kecepatan:** 50 – 500 Mbps
            - **Kualitas (Output):** 20 – 100
            """
        )
        st.subheader("Basis Aturan (MIN)")
        st.markdown(
            """
            1. Harga *Mahal* & Kecepatan *Lambat* → **Buruk**
            2. Harga *Mahal* & Kecepatan *Cepat* → **Buruk**
            3. Harga *Murah* & Kecepatan *Lambat* → **Buruk**
            4. Harga *Murah* & Kecepatan *Cepat* → **Baik**
            """
        )
    return bulatkan_mu


def render_tab_simulasi(bulatkan_mu: bool) -> FuzzyResult:
    """Render Tab 1: Simulasi & Validasi Perhitungan."""
    st.subheader("Simulasi & Validasi Perhitungan Fuzzy Tsukamoto")
    st.write("Masukkan nilai **Biaya** dan **Kecepatan** untuk melihat langkah fuzzifikasi, inferensi Rule 1–4, dan defuzzifikasi.")

    col_input1, col_input2 = st.columns(2)
    with col_input1:
        biaya = st.number_input(
            "Biaya / Harga per Bulan (Rp)",
            min_value=0,
            max_value=10_000_000,
            value=1_000_000,
            step=50_000,
            format="%d",
        )
    with col_input2:
        kecepatan = st.number_input(
            "Kecepatan Internet (Mbps)",
            min_value=0,
            max_value=2_000,
            value=300,
            step=10,
            format="%d",
        )

    hasil = hitung_tsukamoto(biaya, kecepatan, bulatkan_mu=bulatkan_mu)

    st.markdown("### 1. Hasil Fuzzifikasi")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("μ Harga Murah", f"{hasil.mu_murah:.3f}")
    m2.metric("μ Harga Mahal", f"{hasil.mu_mahal:.3f}")
    m3.metric("μ Kecepatan Lambat", f"{hasil.mu_lambat:.3f}")
    m4.metric("μ Kecepatan Cepat", f"{hasil.mu_cepat:.3f}")

    with st.expander("Lihat Rumus & Rincian Perhitungan Fuzzifikasi", expanded=True):
        st.markdown(
            f"""
            - **Harga (x = {hasil.biaya:,.0f})** dengan Min = `500.000`, Max = `2.500.000`:
              - `μ_Murah = (2.500.000 - {hasil.biaya:,.0f}) / 2.000.000 = {hasil.mu_murah:.3f}`
              - `μ_Mahal = ({hasil.biaya:,.0f} - 500.000) / 2.000.000 = {hasil.mu_mahal:.3f}`
            - **Kecepatan (y = {hasil.kecepatan:,.0f} Mbps)** dengan Min = `50`, Max = `500`:
              - `μ_Lambat = (500 - {hasil.kecepatan:,.0f}) / 450 = {hasil.mu_lambat:.3f}`
              - `μ_Cepat = ({hasil.kecepatan:,.0f} - 50) / 450 = {hasil.mu_cepat:.3f}`
            """
        )

    st.markdown("### 2. Evaluasi Basis Aturan (Rule 1–4)")
    st.dataframe(
        hasil.rules_df.style.format(
            {
                "Alpha (MIN)": "{:.3f}",
                "Nilai z": "{:.3f}",
                "Alpha * z": "{:.5f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("### 3. Defuzzifikasi (Weighted Average)")
    d1, d2, d3 = st.columns(3)
    d1.metric("Σ (αᵢ · zᵢ)", f"{hasil.total_alpha_z:.5f}")
    d2.metric("Σ αᵢ", f"{hasil.total_alpha:.3f}")
    d3.metric("Output Crisp (Z)", f"{hasil.z_crisp:.3f}")

    st.latex(
        rf"Z = \frac{{\sum (\alpha_i \cdot z_i)}}{{\sum \alpha_i}} = "
        rf"\frac{{{hasil.total_alpha_z:.5f}}}{{{hasil.total_alpha:.3f}}} = {hasil.z_crisp:.3f}"
    )

    return hasil


def render_tab_perbandingan(bulatkan_mu: bool) -> None:
    """Render Tab 2: Perbandingan 4 Alternatif Provider WiFi."""
    st.subheader("Perbandingan & Pemeringkatan 4 Alternatif Provider WiFi")
    st.write("Edit nilai **Biaya (Rp)** dan **Kecepatan (Mbps)** pada tabel di bawah ini untuk menghitung peringkat secara otomatis.")

    data_default = pd.DataFrame(
        [
            {"Provider": "IndiHome", "Biaya (Rp)": 1_200_000, "Kecepatan (Mbps)": 200},
            {"Provider": "Biznet", "Biaya (Rp)": 950_000, "Kecepatan (Mbps)": 350},
            {"Provider": "MyRepublic", "Biaya (Rp)": 850_000, "Kecepatan (Mbps)": 300},
            {"Provider": "iconnet", "Biaya (Rp)": 1_500_000, "Kecepatan (Mbps)": 250},
        ]
    )

    edited_df = st.data_editor(
        data_default,
        num_rows="fixed",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Provider": st.column_config.TextColumn("Nama Provider", required=True),
            "Biaya (Rp)": st.column_config.NumberColumn(
                "Biaya (Rp)", min_value=0, max_value=10_000_000, step=50_000, format="%d", required=True
            ),
            "Kecepatan (Mbps)": st.column_config.NumberColumn(
                "Kecepatan (Mbps)", min_value=0, max_value=2_000, step=10, format="%d", required=True
            ),
        },
    )

    df_ranking = evaluasi_provider(edited_df, bulatkan_mu=bulatkan_mu)

    terbaik = df_ranking.iloc[0]
    st.success(
        f"Rekomendasi Terbaik (Ranking 1): **{terbaik['Provider']}** "
        f"dengan Skor Kualitas **{terbaik['Skor Kualitas (Z)']:.3f}** "
        f"(Biaya Rp {terbaik['Biaya (Rp)']:,.0f}, Kecepatan {terbaik['Kecepatan (Mbps)']:,.0f} Mbps)."
    )

    st.markdown("### Tabel Peringkat Provider (Ranking 1–4)")
    st.dataframe(
        df_ranking.style.format(
            {
                "Biaya (Rp)": "{:,.0f}",
                "Kecepatan (Mbps)": "{:,.0f}",
                "Skor Kualitas (Z)": "{:.3f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("### Grafik Perbandingan Skor Kualitas")
    fig_bar = buat_grafik_perbandingan(df_ranking)
    st.pyplot(fig_bar)
    plt.close(fig_bar)


def render_tab_kurva(hasil_simulasi: FuzzyResult) -> None:
    """Render Tab 3: Visualisasi Kurva Fungsi Keanggotaan Linear."""
    st.subheader("Visualisasi Kurva Fungsi Keanggotaan Linear")
    st.write(
        f"Grafik menampilkan kurva keanggotaan untuk **Harga**, **Kecepatan**, dan **Kualitas**. "
        f"Garis putus-putus menandai input simulasi aktif "
        f"(Biaya = Rp {hasil_simulasi.biaya:,.0f}, Kecepatan = {hasil_simulasi.kecepatan:,.0f} Mbps, "
        f"Output Z = {hasil_simulasi.z_crisp:.3f})."
    )
    fig_kurva = buat_kurva_keanggotaan(hasil_simulasi)
    st.pyplot(fig_kurva)
    plt.close(fig_kurva)


def main() -> None:
    """Titik masuk utama aplikasi Streamlit."""
    st.title("SPK Rekomendasi Provider WiFi")
    st.caption("Sistem Pendukung Keputusan berbasis Web menggunakan Metode Fuzzy Tsukamoto (NumPy & Pandas)")

    bulatkan_mu = render_sidebar()

    tab1, tab2, tab3 = st.tabs(
        [
            "1. Simulasi & Validasi Perhitungan",
            "2. Perbandingan 4 Provider WiFi",
            "3. Visualisasi Kurva Keanggotaan",
        ]
    )

    with tab1:
        hasil_simulasi = render_tab_simulasi(bulatkan_mu=bulatkan_mu)

    with tab2:
        render_tab_perbandingan(bulatkan_mu=bulatkan_mu)

    with tab3:
        render_tab_kurva(hasil_simulasi)


if __name__ == "__main__":
    main()
