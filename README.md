# Prakiraan Humidex — Bandara Ngurah Rai, Bali

Proyek PKL untuk memantau dan menampilkan prakiraan kenyamanan termal berbasis **Humidex** (3 hari ke depan) di area Bandara Internasional I Gusti Ngurah Rai (`-8.7482, 115.1672`).

## Sumber Data & Metode
- **API:** Open-Meteo Ensemble (`ecmwf_ifs025_ensemble_mean`, zona waktu `Asia/Makassar`)
- **Variabel:** `temperature_2m_mean` (°C) dan `relative_humidity_2m_mean` (%)
- **Perhitungan:** Dew Point (Magnus) → Tekanan Uap → Humidex (skala rujukan Environment Canada)

## Cara Menjalankan Lokal
```bash
python backend/fetch_humidex.py