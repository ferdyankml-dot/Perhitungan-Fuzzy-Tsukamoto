# SPK Rekomendasi Provider WiFi (Fuzzy Tsukamoto)

Aplikasi Sistem Pendukung Keputusan (SPK) berbasis web menggunakan Python dan Streamlit dengan **Metode Fuzzy Tsukamoto** (perhitungan matematis murni menggunakan `numpy` dan `pandas`).

## Struktur File
- `fuzzy_tsukamoto.py` — Implementasi fungsi keanggotaan linear, basis aturan (4 aturan dengan operator `MIN`), defuzzifikasi *Weighted Average*, dan pemeringkatan alternatif.
- `app.py` — Antarmuka web Streamlit (Tab Simulasi & Validasi, Tab Perbandingan 4 Provider WiFi, dan Tab Visualisasi Kurva Keanggotaan).
- `requirements.txt` — Daftar dependensi Python.

## Cara Menjalankan di Terminal

1. Masuk ke direktori proyek:
   ```powershell
   cd "D:\Perkuliahan\smt 3\SPK\spk"
   ```

2. (Opsional) Buat dan aktifkan virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instal dependensi:
   ```powershell
   pip install -r requirements.txt
   ```

4. Jalankan aplikasi Streamlit:
   ```powershell
   python -m streamlit run app.py
   ```
   *(Jika `python` tidak dikenali, gunakan path lengkap Python Anda, misalnya:*
   `& "C:\Users\ASUS\AppData\Local\Python\pythoncore-3.15-64\python.exe" -m streamlit run app.py`*)*
